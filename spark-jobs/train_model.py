from pyspark.sql import SparkSession
from pyspark.ml.feature import HashingTF, IDF, Tokenizer, StringIndexer, VectorAssembler
from pyspark.ml.classification import RandomForestClassifier
from pyspark.ml import Pipeline
from pyspark.ml.evaluation import MulticlassClassificationEvaluator
from pyspark.sql.functions import col, when
import argparse
import datetime

def train_rf_model(spark, args):
    """Train Random Forest Classifier"""
    
    # Calculate date range
    # In a real scenario, we would filter by date partition. 
    # For simplicity, we load all and assume the input path points to the right place or we filter.
    print(f"Loading data from {args.input}...")
    
    try:
        df = spark.read.parquet(args.input)
    except Exception as e:
        print(f"Error loading data: {e}")
        return

    # Filter valid topics
    data = df.filter(col("topic") != "other").filter(col("topic").isNotNull())

    # Apply topic filtering
    if args.include_topics:
        include_list = [t.strip() for t in args.include_topics.split(',')]
        data = data.filter(col("topic").isin(include_list))
    
    if args.exclude_topics:
        exclude_list = [t.strip() for t in args.exclude_topics.split(',')]
        data = data.filter(~col("topic").isin(exclude_list))
    
    # Check if we have enough data
    if data.count() == 0:
        print("No data found for training!")
        return

    print("Data loaded. Distribution:")
    data.groupBy("topic").count().show()

    # ---------------------------
    # FEATURE ENGINEERING
    # ---------------------------
    # 1. Title Processing
    title_tokenizer = Tokenizer(inputCol="title", outputCol="title_words")
    title_hashing = HashingTF(inputCol="title_words", outputCol="title_raw", numFeatures=500)
    title_idf = IDF(inputCol="title_raw", outputCol="title_vec")

    # 2. Comment Processing (New)
    # Fill NAs in comment to avoid errors
    data = data.fillna({"comment": ""})
    comment_tokenizer = Tokenizer(inputCol="comment", outputCol="comment_words")
    comment_hashing = HashingTF(inputCol="comment_words", outputCol="comment_raw", numFeatures=500)
    comment_idf = IDF(inputCol="comment_raw", outputCol="comment_vec")

    # 3. Categorical & Numerical Features
    # Convert 'bot' to double
    data = data.withColumn("bot_num", col("bot").cast("double"))
    
    # Index 'server_name' (Language/Wiki)
    lang_indexer = StringIndexer(inputCol="server_name", outputCol="lang_index", handleInvalid="keep")
    
    # Convert topic to label index
    labelIndexer = StringIndexer(inputCol="topic", outputCol="label")
    
    # Assemble all features: Title + Comment + Size + Bot + Lang
    assembler = VectorAssembler(
        inputCols=["title_vec", "comment_vec", "edit_size", "bot_num", "lang_index"],
        outputCol="features"
    )

    # ---------------------------
    # MODEL TRAINING
    # ---------------------------
    rf = RandomForestClassifier(labelCol="label", featuresCol="features", numTrees=32, maxDepth=10)

    # Pipeline with all stages
    pipeline = Pipeline(stages=[
        title_tokenizer, title_hashing, title_idf, 
        comment_tokenizer, comment_hashing, comment_idf,
        lang_indexer, labelIndexer, assembler, rf
    ])

    # Split data
    (trainingData, testData) = data.randomSplit([0.8, 0.2], seed=42)

    print("Training Enhanced Model...")
    model = pipeline.fit(trainingData)

    # ---------------------------
    # EVALUATION
    # ---------------------------
    predictions = model.transform(testData)
    
    evaluator = MulticlassClassificationEvaluator(
        labelCol="label", predictionCol="prediction", metricName="accuracy")
    accuracy = evaluator.evaluate(predictions)
    
    f1_evaluator = MulticlassClassificationEvaluator(
        labelCol="label", predictionCol="prediction", metricName="f1")
    f1 = f1_evaluator.evaluate(predictions)

    print(f"Model Accuracy: {accuracy}")
    print(f"Model F1 Score: {f1}")

    # ---------------------------
    # SAVE MODEL
    # ---------------------------
    # ---------------------------
    # SAVE MODEL
    # ---------------------------
    model_path = f"{args.output}/{args.model_name}"
    print(f"Saving model to {model_path}...")
    model.write().overwrite().save(model_path)
    
    # Save as latest
    latest_path = f"{args.output}/latest"
    model.write().overwrite().save(latest_path)
    print(f"Model saved as latest at {latest_path}")

def train_lstm_model(spark, args):
    """Train LSTM model for trending topics using Keras on the driver"""
    from pyspark.sql.functions import window, col
    import numpy as np
    import os
    
    # TensorFlow imports
    try:
        import tensorflow as tf
        from tensorflow.keras.models import Sequential
        from tensorflow.keras.layers import LSTM, Dense, Dropout
        from sklearn.preprocessing import MinMaxScaler
    except ImportError:
        print("Error: TensorFlow or Scikit-Learn not found. Cannot train LSTM.")
        return

    print(f"Loading data for LSTM from {args.input}...")
    try:
        df = spark.read.parquet(args.input)
    except Exception as e:
        print(f"Error loading data: {e}")
        return

    # 1. Processing
    data = df.filter(~col("topic").isin(["meta", "wikidata", "other"]))
    data = data.withColumn("event_time", (col("timestamp") / 1000).cast("timestamp"))

    # Aggregate by hour (Time Series)
    timeseries = data.groupBy(window(col("event_time"), "1 hour")).count().orderBy("window")
    
    # Collect to Pandas (Driver)
    pd_df = timeseries.select(col("window.start").alias("time"), "count").toPandas()
    
    if pd_df.empty:
        print("No data found for trending analysis!")
        return

    # 2. Prepare Sequences
    print("Preparing sequences for LSTM...")
    values = pd_df['count'].values.reshape(-1, 1).astype('float32')
    scaler = MinMaxScaler(feature_range=(0, 1))
    scaled_values = scaler.fit_transform(values)

    SEQ_LENGTH = 12 
    if len(scaled_values) <= SEQ_LENGTH:
        print(f"Not enough data ({len(scaled_values)}) for sequence length {SEQ_LENGTH}")
        return

    def create_sequences(data, seq_len):
        xs, ys = [], []
        for i in range(len(data) - seq_len):
            xs.append(data[i:(i + seq_len)])
            ys.append(data[i + seq_len])
        return np.array(xs), np.array(ys)

    X, y = create_sequences(scaled_values, SEQ_LENGTH)

    # 3. Build & Train
    print("Building LSTM model...")
    model = Sequential([
        LSTM(64, activation='relu', input_shape=(SEQ_LENGTH, 1), return_sequences=True),
        Dropout(0.2),
        LSTM(32, activation='relu'),
        Dropout(0.2),
        Dense(1)
    ])
    model.compile(optimizer='adam', loss='mse')

    print("Starting LSTM training...")
    model.fit(X, y, epochs=50, batch_size=16, verbose=1)

    # 4. Save
    # Keras saves locally. We need to save to HDFS for persistence and sharing.
    local_path = f"/tmp/{args.model_name}.h5"
    model.save(local_path)
    print(f"LSTM Model saved locally at {local_path}")
    
    # Upload to HDFS
    # HDFS output path usually format: hdfs://namenode:8020/models/wikipedia
    # We want: hdfs://namenode:8020/models/wikipedia/{model_name}.h5
    
    # We need to extract the directory from args.output or assume it's the dir
    hdfs_dest = f"{args.output}/{args.model_name}.h5"
    
    print(f"Uploading to HDFS: {hdfs_dest}...")
    import subprocess
    # Use hdfs cli
    ret = subprocess.run(["hdfs", "dfs", "-put", "-f", local_path, hdfs_dest], capture_output=True)
    
    if ret.returncode == 0:
        print("Upload successful.")
    else:
        print(f"Upload failed: {ret.stderr.decode()}")
        # Fallback try without full URI if Env configured
        # But args.output has full URI usually. 
        
    # Cleanup
    if os.path.exists(local_path):
        os.remove(local_path)

def main():
    parser = argparse.ArgumentParser(description='Train Wikipedia Models')
    parser.add_argument('--input', type=str, required=True, help='Input HDFS path')
    parser.add_argument('--output', type=str, required=True, help='Output HDFS path')
    parser.add_argument('--algorithm', type=str, default='rf', choices=['rf', 'lstm'], help='Algorithm to use')
    parser.add_argument('--model_name', type=str, default='topic_model', help='Name of the model')
    parser.add_argument('--weeks', type=int, default=4, help='Number of weeks of data to use')
    parser.add_argument('--include_topics', type=str, help='Comma-separated topics to include')
    parser.add_argument('--exclude_topics', type=str, help='Comma-separated topics to exclude')
    args = parser.parse_args()

    spark = SparkSession.builder \
        .appName(f"WikipediaTraining_{args.algorithm.upper()}") \
        .getOrCreate()
    spark.sparkContext.setLogLevel("WARN")

    if args.algorithm == 'lstm':
        train_lstm_model(spark, args)
    else:
        train_rf_model(spark, args)

if __name__ == '__main__':
    main()
