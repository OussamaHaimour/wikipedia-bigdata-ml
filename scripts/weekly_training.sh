#!/bin/bash
echo "Starting Weekly Model Training..."
docker exec spark-master spark-submit \
  --master spark://spark-master:7077 \
  --driver-memory 2g \
  --executor-memory 2g \
  /opt/spark-jobs/train_model.py \
  --input hdfs://namenode:8020/data/wikipedia/raw \
  --output hdfs://namenode:8020/models/wikipedia \
  --weeks 4
