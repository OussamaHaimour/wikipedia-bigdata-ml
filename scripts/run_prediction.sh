#!/bin/bash
echo "Running Prediction Job..."
docker exec spark-master spark-submit \
  --master spark://spark-master:7077 \
  --driver-memory 2g \
  /opt/spark-jobs/predict_topics.py \
  --input hdfs://namenode:8020/data/wikipedia/raw \
  --model hdfs://namenode:8020/models/wikipedia/latest \
  --output hdfs://namenode:8020/predictions \
  --days 7 \
  --top 5
