from pyspark.sql import SparkSession
from pyspark.sql.functions import from_json, col, window, current_timestamp, udf, lower, when
from pyspark.sql.types import StructType, StringType, BooleanType, IntegerType, LongType

# Schema for Wikipedia changes
schema = StructType() \
    .add("title", StringType()) \
    .add("server_name", StringType()) \
    .add("user", StringType()) \
    .add("timestamp", LongType()) \
    .add("bot", BooleanType()) \
    .add("namespace", IntegerType()) \
    .add("type", StringType()) \
    .add("comment", StringType()) \
    .add("length", StructType().add("new", IntegerType()).add("old", IntegerType())) \
    .add("ingestion_timestamp", StringType())

import sys
import os

# Add /opt/spark-jobs to path to find taxonomy.py
sys.path.append('/opt/spark-jobs')

try:
    from taxonomy import extract_topic as extract_topic_logic
except ImportError:
    # Fallback/Mock for local testing if file not present
    def extract_topic_logic(title, comment):
        return ("other", None)

def extract_topic_wrapper(title, comment):
    try:
        if not title:
            return ("other", None)
        return extract_topic_logic(title, comment)
    except Exception:
        return ("other", None)

# Output schema for UDF
topic_schema = StructType() \
    .add("topic", StringType(), False) \
    .add("subtype", StringType(), True)

# Register UDF
extract_topic_udf = udf(extract_topic_wrapper, topic_schema)

def main():
    spark = SparkSession.builder \
        .appName("WikipediaLambdaArchitecture") \
        .config("spark.sql.streaming.checkpointLocation", "hdfs://namenode:8020/checkpoints/streaming") \
        .getOrCreate()

    spark.sparkContext.setLogLevel("WARN")

    # Read from Kafka
    df = spark.readStream \
        .format("kafka") \
        .option("kafka.bootstrap.servers", "kafka:29092") \
        .option("subscribe", "wikipedia_edits") \
        .option("startingOffsets", "latest") \
        .load()

    # Parse JSON
    parsed_df = df.select(from_json(col("value").cast("string"), schema).alias("data")).select("data.*")

    # Enrich with Topic
    # We use a temporary struct column to hold the UDF result
    enriched_df = parsed_df \
        .withColumn("temp_topic_struct", extract_topic_udf(col("title"), col("comment"))) \
        .withColumn("topic", 
                    when((col("namespace").isNotNull()) & (col("namespace") != 0), "meta")
                    .otherwise(col("temp_topic_struct.topic"))) \
        .withColumn("subtype", 
                    when((col("namespace").isNotNull()) & (col("namespace") != 0), None)
                    .otherwise(col("temp_topic_struct.subtype"))) \
        .drop("temp_topic_struct") \
        .withColumn("edit_size", col("length.new") - col("length.old")) \
        .withColumn("event_time", current_timestamp())

    # ---------------------------
    # BATCH LAYER (Write to HDFS)
    # ---------------------------
    # Partition by date and server_name for efficient querying
    batch_query = enriched_df.writeStream \
        .format("parquet") \
        .option("path", "hdfs://namenode:8020/data/wikipedia/raw") \
        .option("checkpointLocation", "hdfs://namenode:8020/checkpoints/batch") \
        .partitionBy("server_name") \
        .outputMode("append") \
        .start()

    # ---------------------------
    # SPEED LAYER (Aggregations)
    # ---------------------------
    # Windowed aggregations (10 seconds)
    speed_df = enriched_df \
        .withWatermark("event_time", "1 minute") \
        .groupBy(window(col("event_time"), "10 seconds"), "topic", "subtype") \
        .count() \
        .orderBy("window")

    # Output to Console (for monitoring)
    speed_query = speed_df.writeStream \
        .outputMode("complete") \
        .format("console") \
        .option("truncate", "false") \
        .start()

    spark.streams.awaitAnyTermination()

if __name__ == "__main__":
    main()
