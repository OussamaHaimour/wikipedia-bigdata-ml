# 🔄 Guide Complet - Rebuild du Projet Wikipedia Big Data ML

## 📋 Prérequis
- Docker Desktop installé et démarré
- PowerShell (Windows)

---

## 🗑️ ÉTAPE 0 : Nettoyage Complet (Reset)

```powershell
# Arrêter tous les conteneurs
docker-compose down -v

# Supprimer les volumes (données)
docker volume prune -f
```

📸 **Screenshot** : Terminal montrant les conteneurs arrêtés

---

## 🚀 ÉTAPE 1 : Démarrage du Cluster

```powershell
# Démarrer tous les services
docker-compose up -d --build
```

**Attendez 30 secondes** puis vérifiez :

```powershell
# Vérifier que tous les conteneurs sont UP
docker ps
```

📸 **Screenshot** : `docker ps` montrant tous les conteneurs running :
- zookeeper, kafka
- namenode, datanode1, datanode2, datanode3
- spark-master, spark-worker
- influxdb, grafana
- producer, speed-layer

**URLs à capturer** :
- Spark UI : http://localhost:8080
- HDFS UI : http://localhost:9870
- Grafana : http://localhost:3000

---

## 📁 ÉTAPE 2 : Initialisation HDFS

```powershell
# Créer les répertoires HDFS
docker exec namenode hdfs dfs -mkdir -p /data/wikipedia/raw
docker exec namenode hdfs dfs -mkdir -p /models/wikipedia
docker exec namenode hdfs dfs -mkdir -p /predictions
docker exec namenode hdfs dfs -mkdir -p /checkpoints/streaming
docker exec namenode hdfs dfs -chmod -R 777 /data
docker exec namenode hdfs dfs -chmod -R 777 /models
docker exec namenode hdfs dfs -chmod -R 777 /predictions
docker exec namenode hdfs dfs -chmod -R 777 /checkpoints
```

Vérifier :
```powershell
docker exec namenode hdfs dfs -ls /
```

📸 **Screenshot** : Liste des répertoires HDFS créés

---

## 📡 ÉTAPE 3 : Vérifier l'Ingestion Wikipedia → Kafka

```powershell
# Voir les logs du producer
docker logs -f producer
```

📸 **Screenshot** : Logs montrant `✅ 100 messages sent | Last: '...'`

**Appuyez Ctrl+C pour arrêter les logs**

---

## 📊 ÉTAPE 4 : Données Temps Réel → Grafana (Speed Layer)

```powershell
# Voir les logs du speed-layer
docker logs -f speed-layer
```

📸 **Screenshot** : Logs montrant les messages traités et écrits dans InfluxDB

**Vérifier les données dans InfluxDB** :
```powershell
docker exec -it influxdb influx -database wikipedia_metrics -execute "SELECT count(*) FROM edits GROUP BY topic"
```

📸 **Screenshot** : Résultat montrant les comptages par topic

**Ouvrir Grafana** : http://localhost:3000 (admin/admin)

📸 **Screenshots Grafana** :
1. Page de login
2. Configuration Data Source (InfluxDB)
3. Dashboard avec graphique par topic

---

## 💾 ÉTAPE 5 : Streaming vers HDFS (Batch Layer)

```powershell
# Préparer le cache Ivy pour Spark
docker exec -u root spark-master mkdir -p /home/spark/.ivy2/cache /home/spark/.ivy2/jars
docker exec -u root spark-master chown -R 1001:1001 /home/spark/.ivy2

# Lancer le job Spark Streaming
docker exec spark-master /opt/spark/bin/spark-submit --master spark://spark-master:7077 --packages org.apache.spark:spark-sql-kafka-0-10_2.12:3.5.0 /opt/spark-jobs/streaming_job.py
```

📸 **Screenshot** : Output Spark montrant les micro-batches traités

**Laissez tourner 5-10 minutes**, puis vérifiez les données HDFS :
```powershell
docker exec namenode hdfs dfs -ls -R /data/wikipedia/raw
```

📸 **Screenshot** : Fichiers Parquet dans HDFS

---

## 🤖 ÉTAPE 6 : Entraînement du Modèle ML

**Prérequis** : Avoir des données dans HDFS (étape 5 terminée)

```powershell
docker exec spark-master /opt/spark/bin/spark-submit --master spark://spark-master:7077 /opt/spark-jobs/train_model.py --input hdfs://namenode:8020/data/wikipedia/raw --output hdfs://namenode:8020/models/wikipedia --weeks 4
```

📸 **Screenshots** :
1. Logs d'entraînement (feature extraction, model training)
2. Métriques du modèle (accuracy, etc.)

Vérifier le modèle sauvegardé :
```powershell
docker exec namenode hdfs dfs -ls /models/wikipedia/
```

📸 **Screenshot** : Modèle sauvegardé dans HDFS

---

## 🔮 ÉTAPE 7 : Prédiction Hebdomadaire

```powershell
docker exec spark-master /opt/spark/bin/spark-submit --master spark://spark-master:7077 /opt/spark-jobs/predict_topics.py --input hdfs://namenode:8020/data/wikipedia/raw --model hdfs://namenode:8020/models/wikipedia/latest --output hdfs://namenode:8020/predictions --days 7 --top 5
```

📸 **Screenshots** :
1. Logs de prédiction
2. Top 5 topics prédits avec scores

Vérifier les prédictions :
```powershell
docker exec namenode hdfs dfs -ls /predictions/
docker exec namenode hdfs dfs -cat /predictions/predictions_*.json
```

📸 **Screenshot** : Fichier JSON avec les prédictions

---

## 📊 Résumé de l'Architecture

| Étape | Source | Destination | Service |
|-------|--------|-------------|---------|
| 1 | Wikipedia SSE | Kafka | Producer |
| 2 | Kafka | InfluxDB | Speed-Layer |
| 3 | InfluxDB | Dashboard | Grafana |
| 4 | Kafka | HDFS | Spark Streaming |
| 5 | HDFS | Model | Spark ML Training |
| 6 | HDFS + Model | Predictions | Spark Predict |

---

## 🛑 Arrêter le Projet

```powershell
docker-compose down
```

Pour supprimer aussi les données :
```powershell
docker-compose down -v
```
