"""
Wikipedia ML Dashboard - Utility Functions
Optimized for Large Scale HDFS Analysis (90k+ files)
"""

import requests
import json
from datetime import datetime, timedelta
import pandas as pd
import numpy as np
import os
import streamlit as st
import pyarrow.parquet as pq
from io import BytesIO
import time
from pyspark.sql import SparkSession
from pyspark.sql.functions import col, count, window, date_format, hour

# Configuration
HDFS_NAMENODE = os.getenv('HDFS_NAMENODE', 'namenode')
HDFS_PORT = os.getenv('HDFS_PORT', '9870')
WEBHDFS_URL = f"http://{HDFS_NAMENODE}:{HDFS_PORT}/webhdfs/v1"

def get_spark_session():
    """Get or create SparkSession with robust error recovery"""
    try:
        # Check if we have a living session
        spark = SparkSession.getActiveSession()
        if spark:
            try:
                # Test if it's alive
                spark.sql("SELECT 1").collect()
                return spark
            except Exception:
                # If test fails, it might be the LiveListenerBus stopped error
                try:
                    spark.stop()
                except:
                    pass
        
        # Create a new session with optimizations for small files
        # We don't use st.cache_resource here to avoid caching a broken state
        return SparkSession.builder \
            .appName("StreamlitAnalytics") \
            .master("spark://spark-master:7077") \
            .config("spark.driver.memory", "2g") \
            .config("spark.executor.memory", "2g") \
            .config("spark.sql.files.maxPartitionBytes", "134217728") \
            .config("spark.sql.files.openCostInBytes", "1024") \
            .config("spark.sql.shuffle.partitions", "10") \
            .config("spark.default.parallelism", "10") \
            .config("spark.hadoop.fs.defaultFS", f"hdfs://{HDFS_NAMENODE}:8020") \
            .config("spark.ui.enabled", "false") \
            .getOrCreate()
            
    except Exception as e:
        # Fallback to local if master is unreachable
        try:
            return SparkSession.builder \
                .appName("StreamlitAnalytics") \
                .master("local[*]") \
                .config("spark.driver.memory", "2g") \
                .config("spark.ui.enabled", "false") \
                .getOrCreate()
        except:
            return None

def get_hdfs_analytics(mode="quick"):
    """
    Perform batch analytics on HDFS data.
    mode: 'quick' (uses PyArrow sampling) or 'full' (uses Spark for all data)
    """
    if mode == "quick":
        # Increased max_files for better representation (User complained about only 21 edits)
        return get_hdfs_analytics_pyarrow(max_files=100)
    else:
        return get_hdfs_analytics_spark_full()

def get_hdfs_analytics_pyarrow(max_files=100):
    """Fast sampling using PyArrow"""
    status_container = st.empty()
    progress_bar = st.progress(0)
    
    try:
        status_container.info("🔍 Mode Rapide: Scan des dossiers HDFS...")
        # Get more files to avoid the "21 edits" issue
        parquet_files = list_parquet_files_recursive(max_files=max_files)
        
        if not parquet_files:
            progress_bar.empty()
            status_container.empty()
            return {"error": "no_files", "message": "Aucun fichier Parquet trouvé dans /data/wikipedia/raw."}
            
        dfs = []
        valid_count = 0
        status_container.info(f"📖 Lecture de {len(parquet_files)} fichiers échantillonnés...")
        
        for i, f in enumerate(parquet_files):
            try:
                df = read_parquet_from_hdfs(f)
                if df is not None and not df.empty:
                    dfs.append(df)
                    valid_count += 1
            except Exception:
                continue # Skip bad files without failing the whole batch
            
            # Progress update every 10 files
            if i % 10 == 0 or i == len(parquet_files) - 1:
                progress_bar.progress(int((i + 1) / len(parquet_files) * 80))
            
        if not dfs:
            progress_bar.empty()
            status_container.empty()
            return {"error": "no_data", "message": "Fichiers trouvés mais impossibles à lire."}

        status_container.info("🔄 Agrégation des données...")
        full_df = pd.concat(dfs, ignore_index=True)
        total = len(full_df)
        
        # Basic processing
        res = process_pandas_df(full_df)
        res['total_records'] = total
        
        progress_bar.progress(100)
        status_container.success(f"✅ Aperçu chargé ({total:,} records depuis {valid_count} fichiers)")
        time.sleep(1)
        status_container.empty()
        progress_bar.empty()
        return res
    except Exception as e:
        progress_bar.empty()
        status_container.empty()
        return {"error": "pyarrow_error", "message": str(e)}

def get_hdfs_analytics_spark_full():
    """Full analysis of ALL data using optimized Spark"""
    # Force new session check
    spark = get_spark_session()
    if not spark: 
        return {"error": "no_spark", "message": "Impossible de démarrer Spark."}
    
    status = st.empty()
    progress = st.progress(0)
    
    try:
        status.info("🚀 Analyse COMPLÈTE: Connexion au Cluster Spark...")
        progress.progress(10)
        
        hdfs_path = f"hdfs://{HDFS_NAMENODE}:8020/data/wikipedia/raw"
        # OPTIMIZATION: Disable mergeSchema for speed. We assume schema is consistent mostly.
        # mergeSchema=true forces checking ALL files -> 100% Disk Usage on 90k files.
        df = spark.read.option("mergeSchema", "false").parquet(hdfs_path)
        
        status.info("⚙️ Calcul des agrégations sur 90,000+ fichiers (Mode optimisé)...")
        progress.progress(40)
        
        # Force a trigger with count
        count_total = df.count()
        progress.progress(60)
        
        status.info(f"📊 Agrégation de {count_total:,} enregistrements...")
        
        # Main analytics
        df_clean = df.filter(~col("topic").isin(["meta", "wikidata", "other"]))
        topic_pd = df_clean.groupBy("topic").count().orderBy(col("count").desc()).toPandas()
        
        # Volume
        df_ts = df.withColumn("event_time", (col("timestamp") / 1000).cast("timestamp"))
        volume_pd = df_ts.groupBy(window(col("event_time"), "1 hour")).count().orderBy("window").toPandas()
        if not volume_pd.empty:
            volume_pd['time'] = volume_pd['window'].apply(lambda x: x['start'].strftime("%Y-%m-%d %H:%M"))

        # Language stats
        lang_pd = df.groupBy("server_name").count().orderBy(col("count").desc()).limit(15).toPandas()
        
        # Bot stats
        bot_pd = df_clean.groupBy("topic", "bot").count().orderBy("topic").toPandas()

        # Topic Evolution (Time Series)
        evolution_pd = df_clean.withColumn("hour", window((col("timestamp") / 1000).cast("timestamp"), "1 hour")) \
                               .groupBy("hour", "topic").count().orderBy("hour") \
                               .select(col("hour.start").alias("time"), "topic", "count").toPandas()
        if not evolution_pd.empty:
            evolution_pd['time'] = pd.to_datetime(evolution_pd['time']).dt.strftime('%Y-%m-%d %H:%M')

        # Subtype Analysis (New Logic)
        sport_pd = pd.DataFrame()
        tech_pd = pd.DataFrame()
        sport_evol_pd = pd.DataFrame()

        if "subtype" in df.columns:
            # Sport Subtypes
            sport_pd = df.filter(col("topic") == "sport") \
                         .groupBy("subtype").count().orderBy(col("count").desc()).toPandas()
            
            # Tech Subtypes
            tech_pd = df.filter(col("topic") == "tech") \
                        .groupBy("subtype").count().orderBy(col("count").desc()).toPandas()
            
            # Sport Evolution
            sport_evol_pd = df.filter(col("topic") == "sport") \
                              .withColumn("hour", window((col("timestamp") / 1000).cast("timestamp"), "1 hour")) \
                              .groupBy("hour", "subtype").count().orderBy("hour") \
                              .select(col("hour.start").alias("time"), "subtype", "count").toPandas()
            
            if not sport_evol_pd.empty:
                sport_evol_pd['time'] = pd.to_datetime(sport_evol_pd['time']).dt.strftime('%Y-%m-%d %H:%M')

        status.success(f"✅ Analyse complète terminée: {count_total:,} records!")
        progress.progress(100)
        time.sleep(1)
        status.empty()
        progress.empty()
        
        return {
            "topics": topic_pd,
            "total_records": count_total,
            "volume": volume_pd,
            "languages": lang_pd,
            "bot_stats": bot_pd,
            "topic_evolution": evolution_pd,
            "sport_evolution": sport_evol_pd,
            "sport_subtypes": sport_pd,
            "tech_subtypes": tech_pd
        }
    except Exception as e:
        status.error(f"❌ Erreur Spark: {str(e)}")
        progress.empty()
        # If it's the listener bus error, try to stop the session for next time
        if "LiveListenerBus" in str(e):
            try: spark.stop()
            except: pass
        return {"error": "spark_error", "message": str(e)}

def list_hdfs_files(path="/data/wikipedia/raw", max_files=100):
    """List files in HDFS directory via WebHDFS"""
    try:
        url = f"{WEBHDFS_URL}{path}?op=LISTSTATUS&user.name=root"
        response = requests.get(url, timeout=10)
        if response.status_code == 200:
            data = response.json()
            # Handle both single dict and list cases just in case
            files_data = data.get('FileStatuses', {}).get('FileStatus', [])
            if isinstance(files_data, dict): files_data = [files_data]
            # Sort by modificationTime descending to get newest files first
            files_data.sort(key=lambda x: x.get('modificationTime', 0), reverse=True)
            return files_data[:max_files] if max_files else files_data
        else:
            print(f"WebHDFS Error: {response.status_code} - {response.text}")
            return []
    except Exception as e:
        print(f"WebHDFS Exception: {str(e)}")
        return []

def list_parquet_files_recursive(path="/data/wikipedia/raw", max_files=100):
    """Recursively find parquet files in HDFS spanning multiple partitions"""
    parquet_files = []
    try:
        # Get server_name directories
        dirs = list_hdfs_files(path, max_files=50) # top 50 wikis
        
        # To get a good sample, take 2 files from each directory
        for d in dirs:
            if d['type'] == 'DIRECTORY':
                sub_path = f"{path}/{d['pathSuffix']}"
                files = list_hdfs_files(sub_path, max_files=5)
                for f in files:
                    if f['pathSuffix'].endswith('.parquet'):
                        parquet_files.append(f"{sub_path}/{f['pathSuffix']}")
                        if len(parquet_files) >= max_files:
                            return parquet_files
    except Exception as e:
        st.warning(f"Error scanning HDFS: {str(e)}")
    
    return parquet_files

def read_parquet_from_hdfs(file_path):
    """Read a single parquet file from HDFS via WebHDFS"""
    try:
        url = f"{WEBHDFS_URL}{file_path}?op=OPEN&user.name=root"
        response = requests.get(url, timeout=20, allow_redirects=True)
        if response.status_code == 200:
            buffer = BytesIO(response.content)
            table = pq.read_table(buffer)
            return table.to_pandas()
        return None
    except:
        return None

def process_pandas_df(df):
    """Helper to process pandas results into dashboard format"""
    res = {
        "topics": pd.DataFrame(), 
        "volume": pd.DataFrame(), 
        "bot_stats": pd.DataFrame(), 
        "languages": pd.DataFrame(), 
        "topic_evolution": pd.DataFrame(),
        "sport_evolution": pd.DataFrame(),
        "sport_subtypes": pd.DataFrame(),
        "tech_subtypes": pd.DataFrame()
    }
    if df.empty: return res
    
    # 1. Process Time (Start here so df_clean inherits 'hour')
    if 'timestamp' in df.columns:
        if df['timestamp'].notna().any():
            df['event_time'] = pd.to_datetime(df['timestamp'] / 1000, unit='s')
            df['hour'] = df['event_time'].dt.floor('h')
            # Volume stats
            res['volume'] = df.groupby('hour').size().reset_index()
            res['volume'].columns = ['time', 'count']
            res['volume']['time'] = res['volume']['time'].dt.strftime("%Y-%m-%d %H:%M")

    # 2. Process Topics & Evolution
    if 'topic' in df.columns:
        # Create df_clean correctly
        df_clean = df[~df['topic'].isin(['meta', 'wikidata', 'other'])]
        
        # Topic stats
        res['topics'] = df_clean['topic'].value_counts().reset_index()
        res['topics'].columns = ['topic', 'count']
        
        # Bot stats
        if 'bot' in df_clean.columns:
            res['bot_stats'] = df_clean.groupby(['topic', 'bot']).size().reset_index()
            res['bot_stats'].columns = ['topic', 'bot', 'count']
            
        # Evolution (only if hour exists)
        if 'hour' in df_clean.columns:
             evol = df_clean.groupby(['hour', 'topic']).size().reset_index()
             evol.columns = ['time', 'topic', 'count']
             evol['time'] = evol['time'].dt.strftime("%Y-%m-%d %H:%M")
             res['topic_evolution'] = evol
             
        # 3. Process Subtypes (New Logic)
        if 'subtype' in df_clean.columns:
            # Sport Analysis
            sport_df = df_clean[df_clean['topic'] == 'sport']
            if not sport_df.empty:
                res['sport_subtypes'] = sport_df['subtype'].value_counts().reset_index()
                res['sport_subtypes'].columns = ['subtype', 'count']
                
                if 'hour' in sport_df.columns:
                    sport_evol = sport_df.groupby(['hour', 'subtype']).size().reset_index()
                    sport_evol.columns = ['time', 'subtype', 'count']
                    sport_evol['time'] = sport_evol['time'].dt.strftime("%Y-%m-%d %H:%M")
                    res['sport_evolution'] = sport_evol

            # Tech Analysis
            tech_df = df_clean[df_clean['topic'] == 'tech']
            if not tech_df.empty:
                res['tech_subtypes'] = tech_df['subtype'].value_counts().reset_index()
                res['tech_subtypes'].columns = ['subtype', 'count']

    if 'server_name' in df.columns:
        res['languages'] = df['server_name'].value_counts().head(15).reset_index()
        res['languages'].columns = ['server_name', 'count']
        
    return res

def get_topic_stats():
    """Get list of available topics from HDFS data for training filters"""
    try:
        # Use quick mode to get topics list
        analytics = get_hdfs_analytics(mode="quick")
        if "error" in analytics:
            # Fallback to hardcoded list from taxonomy
            return [
                {'topic': 'biography'}, {'topic': 'politics'}, {'topic': 'sport'},
                {'topic': 'science'}, {'topic': 'geography'}, {'topic': 'history'},
                {'topic': 'entertainment'}, {'topic': 'arts_culture'}
            ]
        
        topics_df = analytics.get('topics', None)
        if topics_df is not None and not topics_df.empty:
            return topics_df.to_dict('records')
        
        # Fallback
        return [
            {'topic': 'biography'}, {'topic': 'politics'}, {'topic': 'sport'},
            {'topic': 'science'}, {'topic': 'geography'}, {'topic': 'history'},
            {'topic': 'entertainment'}, {'topic': 'arts_culture'}
        ]
    except:
        return [
            {'topic': 'biography'}, {'topic': 'politics'}, {'topic': 'sport'},
            {'topic': 'science'}, {'topic': 'geography'}, {'topic': 'history'},
            {'topic': 'entertainment'}, {'topic': 'arts_culture'}
        ]

def list_saved_models():
    """List saved models in HDFS with metadata."""
    try:
        # Use simple requests to avoid HDFS client overhead/errors
        url = f"http://{HDFS_NAMENODE}:9870/webhdfs/v1/models/wikipedia?op=LISTSTATUS&user.name=root"
        r = requests.get(url, timeout=2)
        
        models = []
        if r.status_code == 200:
            files = r.json().get('FileStatuses', {}).get('FileStatus', [])
            
            for f in files:
                name = f.get('pathSuffix', '')
                timestamp = f.get('modificationTime', 0)
                date = datetime.fromtimestamp(timestamp / 1000)
                
                # Directory = Spark Model (RF)
                if f.get('type') == 'DIRECTORY' and name != 'latest':
                    models.append({'name': name, 'date': date, 'algo': 'RandomForest'})
                    
                # File .h5 = Keras Model (LSTM)
                elif f.get('type') == 'FILE' and name.endswith('.h5'):
                    models.append({'name': name, 'date': date, 'algo': 'TrendingPredictor'})
        
        # Sort by date desc
        models.sort(key=lambda x: x['date'], reverse=True)
        return models
    except Exception as e:
        print(f"Error listing models: {e}")
        return []

def estimate_edits_for_duration(hours=1):
    """Estimate number of edits for given duration"""
    return int(hours * 6000)

def run_spark_training(algo, model_name, data_mode="all_hdfs_data"):
    """Run the Spark training job via spark-submit on the spark-master container."""
    import subprocess
    
    # We are in the ml-dashboard container, which doesn't have Spark.
    # We need to execute the command on the spark-master container.
    # Since we can't easily docker exec from inside a container without socket mounting (which is security risk),
    # we will rely on the fact that spark-master is reachable via network.
    # BUT, actually, the previous implementation tried to run /opt/spark/bin/spark-submit locally.
    # The clean solution if we don't have Spark client is to use the REST API or copy binaries.
    # However, given the environment, we likely mounted the docker socket or have ssh. 
    # Let's check if we can use 'ssh' or if we should just assume the user runs this from host.
    # WAIT, the user is running this from Streamlit inside 'ml-dashboard'.
    # A common pattern in these docker-compose setups is that 'spark-master' has the binaries.
    # The 'ml-dashboard' container seems to be missing them.
    
    # WORKAROUND: We will use a remote submission or assume we can trigger it differently.
    # Given the previous errors, the best way is to instruct the user to run it manually OR 
    # if we have the docker socket mounted (which we don't seem to have by default), we could use `docker`.
    
    # looking at docker-compose.yml:
    # ml-dashboard does NOT have docker socket mounted. 
    # It DOES depend on namenode and influxdb.
    
    # CRITICAL FIX: The `ml-dashboard` container needs Spark binaries to submit jobs.
    # OR we need to use a library like `livy` or `spark-submit` via Python if available.
    # BUT `pyspark` IS installed in the dashboard (requirements.txt likely has it).
    # If pyspark is installed, we can use `SparkSession` directly in Python! 
    # We don't need `spark-submit` CLI if we run the code as a Python script connecting to remote master.
    
    # However, `train_model.py` is designed as a script. 
    # Let's try to run it using the python interpreter and PySpark connect.
    
    # Re-reading task: "run_spark_training" called from app.py.
    # The previous attempt spawned a subprocess calling `/opt/spark/bin/spark-submit`.
    # This failed because `/opt/spark` doesn't exist in `ml-dashboard`.
    
    # SOLUTION: We will change this to execute the training logic LOCALLY in the dashboard container 
    # but connecting to the remote Spark Master. 
    # We need to make sure `train_model.py` is accessible.
    # The `ml-dashboard` container mounts `./dashboard:/app`. 
    # `train_model.py` is in `spark-jobs/`. Is that mounted?
    # docker-compose says: volumes: ./dashboard:/app
    # It does NOT mount spark-jobs. 
    
    # FIX 1: We need to point to the file. It's not there.
    # We should probably copy the content of `train_model.py` to a temporary file in `/app` or import it if we could.
    # Or better, we should update docker-compose to mount `spark-jobs` into `ml-dashboard`.
    
    # Since I cannot restart docker-compose from within the dashboard easily (user has to do it),
    # I will modify `run_spark_training` to:
    # 1. Write the training script content to a temp file in the container.
    # 2. Run it using `python` with `pyspark` connected to `spark://spark-master:7077`.
    
    # Checking if `pyspark` is available (it is imported in app.py).
    
    try:
        # Define the training script content dynamically or read it if we can access the file context (I can't read it from here easily as a tool).
        # Wait, I have the content of `train_model.py` in my context from previous turns.
        # I will write it to `current_training_job.py` and run it.
        
        script_content = r'''
from pyspark.sql import SparkSession
from pyspark.ml.feature import HashingTF, IDF, Tokenizer, StringIndexer, VectorAssembler, IndexToString
from pyspark.ml.classification import RandomForestClassifier
from pyspark.ml import Pipeline
from pyspark.ml.evaluation import MulticlassClassificationEvaluator
from pyspark.sql.functions import col, when, window, unix_timestamp
import argparse
import datetime
import os
import subprocess
import numpy as np
import pandas as pd

def train_rf_model(spark, args):
    """Train Random Forest Classifier on ALL available data with 80/20 split"""
    print(f"Loading ALL data from {args.input}...")
    try:
        # Load all parquet files
        df = spark.read.option("mergeSchema", "false").parquet(args.input)
    except Exception as e:
        print(f"Error loading data: {e}")
        return

    # Filter valid topics
    data = df.filter(col("topic") != "other").filter(col("topic").isNotNull())
    
    # Feature Engineering
    # Simple, robust handling of nulls
    data = data.fillna({"comment": "", "bot": False, "title": ""})
    
    # 1. Text Features
    tokenizer_title = Tokenizer(inputCol="title", outputCol="title_words")
    hashingTF_title = HashingTF(inputCol="title_words", outputCol="title_raw", numFeatures=500)
    idf_title = IDF(inputCol="title_raw", outputCol="title_vec")
    
    tokenizer_comment = Tokenizer(inputCol="comment", outputCol="comment_words")
    hashingTF_comment = HashingTF(inputCol="comment_words", outputCol="comment_raw", numFeatures=500)
    idf_comment = IDF(inputCol="comment_raw", outputCol="comment_vec")
    
    # 2. Categorical
    indexer_lang = StringIndexer(inputCol="server_name", outputCol="lang_index", handleInvalid="keep")
    indexer_topic = StringIndexer(inputCol="topic", outputCol="label").fit(data)
    
    # 3. Numerical
    data = data.withColumn("bot_num", col("bot").cast("double"))
    
    assembler = VectorAssembler(
        inputCols=["title_vec", "comment_vec", "bot_num", "lang_index"],
        outputCol="features"
    )

    rf = RandomForestClassifier(labelCol="label", featuresCol="features", numTrees=50, maxDepth=12)
    
    # Convert back key for inference
    converter = IndexToString(inputCol="prediction", outputCol="predicted_topic", labels=indexer_topic.labels)

    pipeline = Pipeline(stages=[
        tokenizer_title, hashingTF_title, idf_title, 
        tokenizer_comment, hashingTF_comment, idf_comment,
        indexer_lang, indexer_topic, assembler, rf, converter
    ])

    # Time-based split is better, but random is fine for topic classification stability
    (trainingData, testData) = data.randomSplit([0.8, 0.2], seed=42)
    
    print(f"Training RF Model on {trainingData.count()} records...")
    model = pipeline.fit(trainingData)

    print("Evaluating...")
    predictions = model.transform(testData)
    evaluator = MulticlassClassificationEvaluator(labelCol="label", predictionCol="prediction", metricName="accuracy")
    accuracy = evaluator.evaluate(predictions)
    print(f"✅ Model Accuracy: {accuracy*100:.2f}%")

    # Save
    model_path = f"{args.output}/{args.model_name}"
    print(f"Saving model to {model_path}...")
    model.write().overwrite().save(model_path)
    print("Model saved successfully.")

def train_lstm_model(spark, args):
    """Train LSTM on ALL data, handling time gaps correctly"""
    try:
        from tensorflow.keras.models import Sequential
        from tensorflow.keras.layers import LSTM, Dense, Dropout
        from sklearn.preprocessing import MinMaxScaler
    except ImportError:
        print("TensorFlow not found.")
        return

    print("Loading ALL data for LSTM...")
    try:
        df = spark.read.parquet(args.input)
    except: return

    # Filter junk
    data = df.filter(~col("topic").isin(["meta", "wikidata", "other"]))
    data = data.withColumn("event_time", (col("timestamp") / 1000).cast("timestamp"))
    
    # Aggregation
    timeseries = data.groupBy(window(col("event_time"), "1 hour")).count().orderBy("window")
    pd_df = timeseries.select(col("window.start").alias("time"), "count").toPandas()
    
    if pd_df.empty:
        print("No data.")
        return
        
    # --- ROBUST PREPROCESSING ---
    # 1. Reindex to fill missing hours with 0
    pd_df = pd_df.set_index('time').sort_index()
    full_range = pd.date_range(start=pd_df.index.min(), end=pd_df.index.max(), freq='H')
    pd_df = pd_df.reindex(full_range, fill_value=0)
    
    print(f"Time Series Range: {pd_df.index.min()} to {pd_df.index.max()} ({len(pd_df)} hours)")
    
    # 2. Scale
    values = pd_df['count'].values.reshape(-1, 1).astype('float32')
    scaler = MinMaxScaler(feature_range=(0, 1))
    scaled_values = scaler.fit_transform(values)

    # 3. Create Sequences
    SEQ_LENGTH = 12
    if len(scaled_values) <= SEQ_LENGTH + 5:
        print("Not enough data.")
        return

    def create_sequences(data, seq_len):
        xs, ys = [], []
        for i in range(len(data) - seq_len):
            xs.append(data[i:(i + seq_len)])
            ys.append(data[i + seq_len])
        return np.array(xs), np.array(ys)

    X, y = create_sequences(scaled_values, SEQ_LENGTH)
    
    # Train/Val Split (Last 24h as validation invisibly, but we train on most)
    split_idx = int(len(X) * 0.9)
    X_train, y_train = X[:split_idx], y[:split_idx]
    X_val, y_val = X[split_idx:], y[split_idx:]
    
    print("Building LSTM...")
    model = Sequential([
        LSTM(64, activation='relu', input_shape=(SEQ_LENGTH, 1), return_sequences=True),
        Dropout(0.2),
        LSTM(32, activation='relu'),
        Dropout(0.2),
        Dense(1)
    ])
    model.compile(optimizer='adam', loss='mse')
    model.fit(X_train, y_train, validation_data=(X_val, y_val), epochs=30, batch_size=16, verbose=1)

    # Save
    local_path = f"/tmp/{args.model_name}.h5"
    model.save(local_path)
    
    hdfs_dest = f"{args.output}/{args.model_name}.h5"
    print(f"Uploading {local_path} to {hdfs_dest}...")
    subprocess.run(["hdfs", "dfs", "-put", "-f", local_path, hdfs_dest])
    
    if os.path.exists(local_path):
        os.remove(local_path)

if __name__ == "__main__":
    parser = argparse.ArgumentParser()
    parser.add_argument('--input', required=True)
    parser.add_argument('--output', required=True)
    parser.add_argument('--model_name', required=True)
    parser.add_argument('--algorithm', default='rf')
    parser.add_argument('--exclude_topics')
    parser.add_argument('--include_topics')
    args = parser.parse_args()
    
    spark = SparkSession.builder \
        .appName(f"DashboardTraining_{args.algorithm}") \
        .master("spark://spark-master:7077") \
        .config("spark.driver.memory", "2g") \
        .getOrCreate()
    spark.sparkContext.setLogLevel("WARN")
        
    if args.algorithm == 'lstm':
        train_lstm_model(spark, args)
    else:
        train_rf_model(spark, args)
    
    spark.stop()
'''
        with open("current_training_job.py", "w", encoding="utf-8") as f:
            f.write(script_content)

        # Set Python environment to avoid version mismatch
        import os
        env = os.environ.copy()
        env['PYSPARK_PYTHON'] = 'python3'
        env['PYSPARK_DRIVER_PYTHON'] = 'python3'

        cmd = [
            "python", "current_training_job.py",
            "--input", "hdfs://namenode:8020/data/wikipedia/raw",
            "--output", "hdfs://namenode:8020/models/wikipedia",
            "--model_name", model_name
        ]

        result = subprocess.run(cmd, capture_output=True, text=True, timeout=1200, env=env)
        return {"success": result.returncode == 0, "stdout": result.stdout, "stderr": result.stderr}
    except Exception as e:
        return {"success": False, "error": str(e)}

def run_spark_inference(model_name, hours=24):
    """Run the Spark inference job via python script on spark-master."""
    import subprocess
    import sys
    
    # --- OPTIMIZATION: Pre-select specific recent files via WebHDFS ---
    # Scanning 90k files in Spark to find max(timestamp) causes timeouts.
    # We essentially want "the latest data". We can find it faster via file metadata.
    try:
        print("Smart Selection: finding latest files via WebHDFS...")
        # 1. Get Top Active Wikis (dirs modified recently)
        raw_path = "/data/wikipedia/raw"
        wikis = list_hdfs_files(raw_path, max_files=1000) # List all server dirs
        # Sort directories by modification time (newest first)
        wikis = [w for w in wikis if w['type'] == 'DIRECTORY']
        wikis.sort(key=lambda x: x.get('modificationTime', 0), reverse=True)
        top_wikis = wikis[:10] # Look at top 10 active wikis
        
        target_files = []
        for w in top_wikis:
            w_path = f"{raw_path}/{w['pathSuffix']}"
            # Get files in this wiki dir
            files = list_hdfs_files(w_path, max_files=20)
            # Filter for parquet
            parquet_files = [f for f in files if f['pathSuffix'].endswith('.parquet')]
            # Sort by time
            parquet_files.sort(key=lambda x: x.get('modificationTime', 0), reverse=True)
            # Take top recent files (e.g. last 2 chunks)
            for pf in parquet_files[:2]:
                full_uri = f"hdfs://namenode:8020{w_path}/{pf['pathSuffix']}"
                target_files.append(full_uri)
                
        if not target_files:
            return {"error": "No recent data found", "details": "WebHDFS could not find any parquet files."}
            
        # Join into a comma-separated string for Spark input
        # usage: spark.read.parquet("file1", "file2", ...) or passing a list
        # We will modify the script to split this string.
        input_paths_arg = ",".join(target_files)
        print(f"Selected {len(target_files)} recent files for inference.")
        
    except Exception as e:
        return {"error": "Pre-check failed", "details": str(e)}

    # We define the inference script content dynamically
    script_content = r'''
from pyspark.sql import SparkSession
from pyspark.ml import PipelineModel
from pyspark.sql.functions import col, count, countDistinct, desc, current_timestamp, unix_timestamp, lit, max as spark_max, input_file_name, regexp_extract
from pyspark.ml.feature import IndexToString
import argparse
import json
import sys

def main():
    parser = argparse.ArgumentParser()
    parser.add_argument('--input', required=True)
    parser.add_argument('--model', required=True)
    parser.add_argument('--hours', type=int, default=24)
    args = parser.parse_args()

    spark = SparkSession.builder \
        .appName("DashboardInference") \
        .master("local[*]") \
        .config("spark.driver.memory", "2g") \
        .config("spark.executor.memory", "2g") \
        .getOrCreate()

        
    spark.sparkContext.setLogLevel("ERROR")

    # 1. Load Model
    try:
        model = PipelineModel.load(args.model)
    except Exception as e:
        print(json.dumps({"error": f"Model load error: {e}"}))
        return

    # 2. Load Data (Optimized)
    try:
        # Split comma-separated paths
        paths = args.input.split(',')
        # spark.read.parquet accepts varargs
        df = spark.read.option("mergeSchema", "false").parquet(*paths)
    except Exception as e:
        print(json.dumps({"error": f"Data load error: {e}"}))
        return

    # 3. Time Filter (Secondary Check)
    # Even though we selected recent files, we still apply the time filter 
    # to ensure we don't include old data that happened to be in the file.
    # CRITICAL UPDATE: Strictly limit to last sample/day.
    try:
        max_ts_row = df.select(spark_max(col('timestamp')).alias('max_ts')).collect()[0]
        max_ts = max_ts_row['max_ts']
        
        if max_ts is not None:
             try:
                # numeric type (millis)
                cutoff = int(max_ts) - (args.hours * 3600 * 1000)
                # Just filter, no need to print to stderr significantly
                data = df.filter(col('timestamp') >= lit(cutoff))
             except Exception:
                # non-numeric
                cutoff_seconds = int(unix_timestamp(lit(max_ts))) - (args.hours * 3600)
                data = df.filter(unix_timestamp(col('timestamp')) >= lit(cutoff_seconds))
        else:
             print(json.dumps({"stats": [], "samples": [], "message": "No data found"}))
             return
             
    except Exception as e:
        print(json.dumps({"error": f"Time filtering failed: {e}"}))
        return
    
    # Check if empty
    if data.count() == 0:
        print(json.dumps({"stats": [], "samples": [], "message": "No recent data found"}))
        return

    # Pre-process: Handle Nulls (Critical for Pipeline)
    data = data.fillna({"comment": "", "bot": False})
    
    # Feature Engineering: Match Training Logic
    # 1. bot_num
    data = data.withColumn("bot_num", col("bot").cast("double"))
    
    # 2. Extract server_name if missing (because we read leaf files directly)
    if "server_name" not in data.columns:
        # Extract from path: .../server_name=en.wikipedia.org/...
        data = data.withColumn("server_name", regexp_extract(input_file_name(), "server_name=([^/]+)", 1))

    # 4. Predict
    predictions = model.transform(data)
    
    # 5. Aggregate
    # Check if 'predicted_topic' already exists (some pipelines include IndexToString)
    if "predicted_topic" in predictions.columns:
        pred_col = "predicted_topic"
    else:
        labels = None
        pred_col = "prediction"
        
        for stage in model.stages:
            if "StringIndexer" in str(stage) and stage.getOutputCol() == "label":
                labels = stage.labels
                break
                
        if labels:
            from pyspark.ml.feature import IndexToString
            converter = IndexToString(inputCol="prediction", outputCol="predicted_topic", labels=labels)
            predictions = converter.transform(predictions)
            pred_col = "predicted_topic"
        
    # Stats
    stats = predictions.groupBy(pred_col).agg(count("*").alias("count")).orderBy(desc("count")).limit(10).collect()
    
    # Samples
    # User requested ALL columns for the table
    # We select more fields to be informative
    samples = predictions.select("timestamp", "server_name", "title", "comment", "bot", pred_col).limit(10).collect()
    
    # Format Output
    output = {
        "stats": [{"rank": i+1, "topic": str(r[pred_col]), "count": r["count"], "score": r["count"]} for i, r in enumerate(stats)],
        "samples": [{
            "time": r["timestamp"],
            "wiki": r["server_name"],
            "title": r["title"],
            "comment": r["comment"],
            "bot": r["bot"],
            "topic": str(r[pred_col])
        } for r in samples]
    }
    
    print("JSON_OUTPUT_START")
    print(json.dumps(output))
    print("JSON_OUTPUT_END")
    spark.stop()

def main_wrapper():
    main()

if __name__ == "__main__":
    main_wrapper()
'''
    
    try:
        with open("current_inference_job.py", "w", encoding="utf-8") as f:
            f.write(script_content)
        
        # Set Python environment to avoid version mismatch
        import os
        env = os.environ.copy()
        env['PYSPARK_PYTHON'] = 'python3'
        env['PYSPARK_DRIVER_PYTHON'] = 'python3'
            
        cmd = [
            "python", "current_inference_job.py",
            "--input", input_paths_arg, # Using the optimized list
            "--model", f"hdfs://namenode:8020/models/wikipedia/{model_name}",
            "--hours", str(hours)
        ]
        
        # Stream subprocess output to a progress log so callers can inspect progress.
        import time, os

        progress_path = os.path.join(os.getcwd(), "inference_progress.log")
        try:
            if os.path.exists(progress_path):
                os.remove(progress_path)
        except Exception:
            pass

        proc = subprocess.Popen(cmd, stdout=subprocess.PIPE, stderr=subprocess.STDOUT, text=True, env=env)
        start_time = time.time()
        # Reduced timeout since we are now very fast
        timeout = 600 
        
        output = ""
        try:
            while True:
                line = proc.stdout.readline()
                if line:
                    output += line
                    try:
                        with open(progress_path, 'a', encoding='utf-8') as pf:
                            pf.write(line)
                    except Exception:
                        pass
                elif proc.poll() is not None:
                    break

                if time.time() - start_time > timeout:
                    proc.kill()
                    return {"error": "Spark Job Timed Out", "details": f"Timed out after {timeout} seconds."}

            remaining = proc.stdout.read()
            if remaining:
                output += remaining
                try:
                    with open(progress_path, 'a', encoding='utf-8') as pf:
                        pf.write(remaining)
                except Exception:
                    pass

            if "JSON_OUTPUT_START" in output:
                json_str = output.split("JSON_OUTPUT_START")[1].split("JSON_OUTPUT_END")[0].strip()
                return {"success": True, "data": json.loads(json_str)}
            elif "error" in output.lower():
                return {"error": "Script Error", "details": output}
            else:
                return {"error": "Spark Job Failed", "details": output}

        except Exception as e:
            try: proc.kill()
            except: pass
            return {"error": "Execution Error", "details": str(e)}
            
    except Exception as e:
        return {"error": "Execution Error", "details": str(e)}


def run_lstm_prediction(model_name=None, horizon_hours=24):
    """Run LSTM prediction for trending topics using HDFS model."""
    try:
        # Load locally inside the function to avoid importing tf if not needed
        from tensorflow.keras.models import load_model
        from sklearn.preprocessing import MinMaxScaler
        import subprocess
        
        # 1. Download Model from HDFS
        # If no model name, use latest logic (or fail)
        if not model_name: 
            return {"error": "No model selected"}
            
        local_model_path = f"/tmp/{model_name}"
        hdfs_model_path = f"/models/wikipedia/{model_name}"
        
        # Check if already downloaded to cache? No, force refresh or check existence.
        # Simple download via Requests (WebHDFS)
        url = f"http://namenode:9870/webhdfs/v1{hdfs_model_path}?op=OPEN&user.name=root"
        r = requests.get(url, stream=True)
        if r.status_code == 200:
            with open(local_model_path, 'wb') as f:
                for chunk in r.iter_content(chunk_size=4096):
                    f.write(chunk)
        else:
             return {"error": f"Failed to download model from HDFS: {r.status_code}"}
        
        model = load_model(local_model_path)
        
        # Get recent data (using quick mode for history)
        hdfs_data = get_hdfs_analytics(mode="quick")
        vol_df = hdfs_data.get('volume', pd.DataFrame())
        
        # Robust History Prep
        if not vol_df.empty and 'time' in vol_df.columns:
            # Ensure datetime index
            vol_df['time'] = pd.to_datetime(vol_df['time'])
            vol_df = vol_df.set_index('time').sort_index()
            # Resample to hourly to ensure continuity
            vol_df = vol_df.resample('H').sum().fillna(0)
            historical = vol_df['count'].tail(12).tolist()
        else:
            historical = []

        # Pad if not enough
        if len(historical) < 12: 
            historical = [0]*(12-len(historical)) + historical
        
        # Scale
        scaler = MinMaxScaler(feature_range=(0, 1))
        hist_array = np.array(historical).reshape(-1, 1).astype('float32')
        scaled_hist = scaler.fit_transform(hist_array)
        input_seq = scaled_hist.reshape(1, 12, 1) # Force 1, 12, 1
        
        predictions = []
        current_seq = input_seq.copy()
        
        # Forecast Loop
        last_time = datetime.now()
        if not vol_df.empty: last_time = vol_df.index[-1]
            
        for i in range(horizon_hours):
            pred_scaled = model.predict(current_seq, verbose=0)
            pred_val = int(max(0, scaler.inverse_transform(pred_scaled)[0][0]))
            
            next_time = last_time + timedelta(hours=i+1)
            predictions.append({"time": next_time.strftime("%H:%M"), "predicted_count": pred_val})
            
            # Update sequence
            new_scaled = scaler.transform([[pred_val]])
            current_seq = np.roll(current_seq, -1, axis=1)
            current_seq[0, -1, 0] = new_scaled[0, 0]
            
        return {"success": True, "historical": historical, "forecast": predictions}
    except Exception as e:
        return {"error": str(e)}




