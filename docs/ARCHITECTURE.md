# Architecture du Projet

Ce projet suit le modèle **Lambda Architecture** pour combiner le traitement temps réel et l'analyse historique.

## 1. Ingestion Layer
- **Source**: Wikipedia SSE Stream (Server-Sent Events)
- **Producer**: Script Python (`ingestion/producer.py`)
- **Broker**: Kafka (Topic: `wikipedia_edits`)
- **Format**: JSON enrichi avec timestamp d'ingestion

## 2. Batch Layer (Master Dataset)
- **Objectif**: Stocker toutes les données brutes pour l'entraînement ML.
- **Technologie**: Spark Structured Streaming
- **Stockage**: HDFS (Hadoop Distributed File System)
- **Format**: Parquet (Columnar Storage)
- **Partitioning**: Partitionné par `server_name` (domaine) et `date`.
- **Chemin**: `/data/wikipedia/raw/`

## 3. Speed Layer (Real-time Views)
- **Objectif**: Fournir des métriques en temps réel (latence < 10s).
- **Technologie**: Spark Structured Streaming
- **Traitement**: Windowed Aggregations (fenêtres glissantes de 10s).
- **Métriques**:
  - Count par topic
  - Détection de bots
  - Taille moyenne des édits
- **Output**: Console (pour démo) et potentiellement InfluxDB.

## 4. Serving Layer (ML & Predictions)
- **Objectif**: Prédire les tendances futures basées sur l'historique.
- **Technologie**: Spark MLlib
- **Modèle**: RandomForestClassifier
- **Features**:
  - TF-IDF sur le titre
  - Features temporelles
  - Features comportementales (taille édit, bot/humain)
- **Workflow**:
  1. **Training**: Job hebdomadaire sur 4 semaines d'historique.
  2. **Prediction**: Job quotidien sur les 7 derniers jours + Modèle entraîné.
  3. **Output**: Top 5 topics sauvegardés dans HDFS `/predictions/`.

## 5. Infrastructure
- **Docker Compose**: Orchestration de tous les services.
- **Réseau**: `bigdata-net` (Bridge network).
- **Volumes**: Persistance des données HDFS, InfluxDB, Grafana.
