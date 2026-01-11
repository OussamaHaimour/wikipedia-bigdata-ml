#!/bin/bash
echo "Starting Spark Streaming Job..."
docker exec spark-master spark-submit \
  --master spark://spark-master:7077 \
  --packages org.apache.spark:spark-sql-kafka-0-10_2.12:3.5.0 \
  --conf spark.sql.streaming.checkpointLocation=hdfs://namenode:8020/checkpoints/streaming \
  /opt/spark-jobs/streaming_job.py
