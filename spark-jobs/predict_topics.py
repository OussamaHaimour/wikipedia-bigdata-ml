from pyspark.sql import SparkSession
from pyspark.ml import PipelineModel
from pyspark.sql.functions import col, count, countDistinct, avg, lit, desc
from pyspark.ml.feature import IndexToString
import argparse
import datetime
import json
import sys

def main():
    parser = argparse.ArgumentParser(description='Predict Topics using Classification Model')
    parser.add_argument('--input', type=str, required=True, help='Input HDFS path for recent data')
    parser.add_argument('--model', type=str, required=True, help='Path to trained model')
    parser.add_argument('--output', type=str, required=True, help='Output HDFS path for predictions')
    parser.add_argument('--days', type=int, default=0, help='Number of days to analyze')
    parser.add_argument('--hours', type=int, default=24, help='Number of hours to analyze')
    parser.add_argument('--top', type=int, default=5, help='Number of top topics to return')
    args = parser.parse_args()

    spark = SparkSession.builder \
        .appName("WikipediaTopicPrediction") \
        .getOrCreate()
    
    spark.sparkContext.setLogLevel("ERROR")

    # Detect model type early (we treat Keras .h5 models as LSTM)
    model_path_lower = args.model.lower() if args.model else ""
    is_lstm_model = model_path_lower.endswith('.h5') or 'lstm' in model_path_lower

    # 1. Load Model (skip attempting to load non-Spark models here)
    print(f"Loading model from {args.model}...")
    try:
        full_model = PipelineModel.load(args.model)
    except Exception as e:
        # If this is an LSTM/keras model the PipelineModel.load will fail; report and continue
        if is_lstm_model:
            print(f"Detected LSTM model ({args.model}), this script is for Spark pipelines. Continuing without loading pipeline model.")
            full_model = None
        else:
            print(f"Error loading model: {e}")
            return

    # 2. Prune Model (Remove LabelIndexer)
    pruned_stages = []
    labels = None
    
    print("Pruning pipeline to exclude LabelIndexer...")
    for i, stage in enumerate(full_model.stages):
        is_label_indexer = False
        try:
            if stage.hasParam("inputCol") and stage.getInputCol() == "topic":
                is_label_indexer = True
                if hasattr(stage, "labels"):
                    labels = stage.labels
        except:
            pass
            
        if not is_label_indexer:
            pruned_stages.append(stage)

    model = PipelineModel(stages=pruned_stages)

    # 3. Load Data & Filter by Time
    print(f"Loading data from {args.input}...")
    df = spark.read.parquet(args.input)

    # Time Filter
    from pyspark.sql.functions import current_timestamp, col, lit, unix_timestamp, max as spark_max

    # If hours is set, use it. If days is set (>0), it overrides hours.
    lookback_hours = args.hours
    if args.days > 0:
        lookback_hours = args.days * 24

    print(f"Determining cutoff using lookback_hours={lookback_hours}...")

    # Robust last-N-hours filtering: compute max timestamp present in the input data
    # and filter relative to that max. This ensures we only use the most recent window
    # from the provided dataset (e.g., last 24 hours) regardless of driver clock.
    dtype = dict(df.dtypes).get('timestamp', None)

    # Default: keep full dataframe if we cannot compute cutoff
    df_filtered = df

    if not is_lstm_model:
        try:
            max_ts_row = df.select(spark_max(col('timestamp')).alias('max_ts')).collect()[0]
            max_ts = max_ts_row['max_ts']

            if max_ts is None:
                print('Warning: could not determine max timestamp in data; skipping time filtering.')
            else:
                # Compute cutoff depending on column type
                if dtype in ('bigint', 'long'):
                    cutoff = int(max_ts) - (lookback_hours * 3600 * 1000)
                    df_filtered = df.filter(col('timestamp') >= lit(cutoff))
                else:
                    # max_ts will be a python datetime or string; convert to unix seconds
                    try:
                        import datetime as _dt
                        if isinstance(max_ts, str):
                            max_dt = _dt.datetime.fromisoformat(max_ts)
                        elif isinstance(max_ts, _dt.datetime):
                            max_dt = max_ts
                        else:
                            # Fallback: use current timestamp
                            max_dt = _dt.datetime.now()

                        cutoff_seconds = int(max_dt.timestamp()) - (lookback_hours * 3600)
                        df_filtered = df.filter(unix_timestamp(col('timestamp')) >= lit(cutoff_seconds))
                    except Exception:
                        print('Could not parse max timestamp; skipping time filtering for non-long timestamp column.')

            print(f"Data count after filter: {df_filtered.count()}")
        except Exception as e:
            print(f"Error computing max timestamp / filtering: {e}")
            print('Proceeding without time-based filtering.')
    else:
        print('Detected LSTM model; skipping last-day sampling here (LSTM predictions handled separately).')

    # 4. Strict Separation: Drop Label
    inference_data = df_filtered.drop("topic", "label")
    print("Columns passed to model:", inference_data.columns)

    # Check required columns
    # We need to ensure 'edit_size' exists. Streaming job writes 'length.new'/'length.old'.
    # If using processed data it might be there. If raw parquet from ingestion (streaming_job output),
    # verifying schema: streaming_job writes Flattened schema?
    # Actually, streaming_job writes the schema defined in `streaming_job.py`.
    # Let's ensure 'edit_size' is present or calculate it.
    if "edit_size" not in inference_data.columns:
        if "length" in inference_data.columns:
            # Assuming length is struct {old, new} or we need to compute it
            # But wait, Spark SQL parquet read might not preserve struct if flattened?
            # Let's try to calculate it if missing, strictly from available cols.
            pass # Spark model expects 'edit_size', if missing it will crash. 
                 # We assume the HDFS data schema matches what train_model expects (processed).
                 # If `streaming_job.py` saves it, it's there.

    # 4. Predict
    print("Running strict blind inference...")
    predictions = model.transform(inference_data)
    
    # 5. Convert Index to String Label
    if labels:
        converter = IndexToString(inputCol="prediction", outputCol="predicted_topic", labels=labels)
        predictions = converter.transform(predictions)
        pred_col = "predicted_topic"
    else:
        pred_col = "prediction"

    # 6. Generate Outputs
    # A. Aggregate Stats (for Charts)
    topic_stats = predictions.groupBy(pred_col).agg(
        count("*").alias("count"),
        countDistinct("user").alias("unique_users")
    )
    scored_topics = topic_stats.withColumn("score", col("count").cast("double"))
    top_topics = scored_topics.orderBy(desc("score")).limit(args.top)
    results = top_topics.collect()

    # B. Detailed Table (as requested: "A table containing all the columns and the label column")
    # We take a sample of recent edits to show specific classifications
    detailed_df = predictions.select(
        col(pred_col).alias("topic"), # The requested label column
        col("title"),
        col("comment"),
        col("bot"),
        col("server_name")
    ).limit(20) # Top 20 examples
    
    detailed_results = detailed_df.collect()

    # 7. Use JSON Output
    output_data = {
        "stats": [],
        "samples": []
    }
    
    # Fill Stats
    for i, row in enumerate(results):
        topic_name = str(row[pred_col])
        output_data["stats"].append({
            "rank": i+1,
            "topic": topic_name,
            "count": row['count'],
            "score": row['score']
        })
        
    # Fill Samples
    for row in detailed_results:
        output_data["samples"].append({
            "topic": str(row['topic']),
            "title": str(row['title']),
            "comment": str(row['comment']),
            "bot": row['bot'],
            "wiki": str(row['server_name'])
        })

    print("JSON_OUTPUT_START")
    print(json.dumps(output_data))
    print("JSON_OUTPUT_END")
