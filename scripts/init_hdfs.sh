#!/bin/bash
echo "Initializing HDFS directories..."
docker exec namenode hdfs dfs -mkdir -p /data/wikipedia/raw
docker exec namenode hdfs dfs -mkdir -p /models/wikipedia
docker exec namenode hdfs dfs -mkdir -p /predictions
docker exec namenode hdfs dfs -mkdir -p /checkpoints/streaming
docker exec namenode hdfs dfs -mkdir -p /checkpoints/batch
docker exec namenode hdfs dfs -chmod -R 777 /data
docker exec namenode hdfs dfs -chmod -R 777 /models
docker exec namenode hdfs dfs -chmod -R 777 /predictions
docker exec namenode hdfs dfs -chmod -R 777 /checkpoints
echo "✅ HDFS initialized!"
