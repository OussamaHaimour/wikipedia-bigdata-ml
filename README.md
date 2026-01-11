# Wikipedia Big Data + ML Project

Ce projet implémente une **Architecture Lambda** complète pour analyser et prédire les tendances Wikipedia en temps réel.

## 🎯 Objectif
Ingérer les modifications Wikipedia en temps réel, stocker l'historique, et utiliser le Machine Learning pour prédire les sujets tendances de la semaine prochaine.

## 🏗️ Architecture
- **Ingestion**: Wikipedia SSE -> Kafka
- **Batch Layer**: Spark Structured Streaming -> HDFS (Parquet)
- **Speed Layer**: Spark Structured Streaming -> Console (Aggregations)
- **Serving Layer**: Spark MLlib (Training & Prediction)

## 🚀 Démarrage Rapide

### 1. Lancer l'infrastructure
```bash
docker-compose up -d
```

### 2. Initialiser HDFS
```bash
./scripts/init_hdfs.sh
```

### 3. Lancer le Streaming (Ingestion + Processing)
```bash
./scripts/start_streaming.sh
```

### 4. Entraîner le Modèle (Hebdomadaire)
```bash
./scripts/weekly_training.sh
```

### 5. Prédire les Tendances
```bash
./scripts/run_prediction.sh
```

## 📂 Structure
- `ingestion/`: Code du Producer Kafka
- `spark-jobs/`: Jobs Spark (Streaming, Training, Prediction)
- `scripts/`: Scripts utilitaires pour l'exécution
- `config/`: Configuration Hadoop/Spark
- `docs/`: Documentation détaillée

## 📊 Monitoring
- **Spark Master**: http://localhost:8080
- **HDFS Namenode**: http://localhost:9870
- **Grafana**: http://localhost:3000 (admin/admin)

Pour plus de détails, voir [docs/COMMANDS.md](docs/COMMANDS.md).
