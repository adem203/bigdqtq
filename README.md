# Mini Netflix - Système de Recommandation avec Spark

## 📊 Objectifs du Projet
- Maîtriser MLlib (ALS) pour les recommandations collaboratives
- Construire un graphe de similarité entre utilisateurs (GraphX)
- Traiter des données massives avec Spark SQL
- Ingérer des données en temps réel avec Spark Streaming
- Visualiser les résultats dans Grafana

## 🏗️ Architecture

```
MovieLens Dataset 
    ↓
[Data Cleaning & Ingestion (HDFS Simulation)]
    ↓
[Spark SQL Analytics]
    ↓
[MLlib ALS Model Training]
    ↓
[GraphFrames User Similarity]
    ↓
[Spark Streaming (Real-time Ratings)]
    ↓
[Grafana Dashboard]
```

## 📁 Structure du Projet

```
mini-netflix/
├── data/
│   ├── raw/              # Données brutes MovieLens
│   ├── processed/        # Données nettoyées
│   └── streaming/        # Données temps réel
├── src/
│   ├── spark_jobs/       # Jobs Spark (ingestion, traitement)
│   ├── streaming/        # Consumer streaming
│   └── models/           # Modèles ML
├── grafana/              # Configuration Grafana JSON
├── requirements.txt      # Dépendances Python
└── config.py            # Configuration centralisée
```

## 🚀 Installation

### 1. Installer les dépendances
```bash
pip install -r requirements.txt
```

### 2. Télécharger le dataset MovieLens 100k
```bash
wget https://grouplens.org/datasets/movielens/100k/ml-100k.zip
unzip ml-100k.zip -d data/raw/
```

### 3. Configurer les variables d'environnement
```bash
cp .env.example .env
```

## ▶️ Lancer le Projet

### Phase 1: Data Ingestion & Cleaning
```bash
python src/spark_jobs/01_ingest_and_clean.py
```

### Phase 2: SQL Analytics
```bash
python src/spark_jobs/02_sql_analytics.py
```

### Phase 3: Train ALS Model
```bash
python src/spark_jobs/03_train_als_model.py
```

### Phase 4: User Similarity Graphs
```bash
python src/spark_jobs/04_user_similarity_graphs.py
```

### Phase 5: Real-time Streaming
```bash
python src/streaming/spark_streaming_consumer.py
```

### Afficher le Dashboard Grafana
- Importer `grafana/mini-netflix-dashboard.json` dans Grafana
- Accéder à http://localhost:3000

## 📊 Fonctionnalités

✅ **Recommandations Personnalisées** - Modèle ALS MLlib
✅ **Analyse des Ratings** - Spark SQL avec distributions
✅ **Graphe d'Utilisateurs** - Similarité basée sur GraphFrames
✅ **Streaming Temps Réel** - Ingestion continue de nouveaux ratings
✅ **Dashboard Professionnel** - Grafana avec métriques en temps réel

## 📈 Métriques Suivies

- Distribution des ratings
- Top films par note moyenne
- RMSE du modèle ALS
- Nombre de nouveaux ratings/minute
- Heatmap des similarités utilisateurs
- Courbe d'évolution des recommandations

## 🔧 Configuration

Voir `config.py` pour les paramètres:
- Chemin HDFS
- Paramètres ALS (rank, maxIter, regParam)
- Seuils de similarité
- Configuration streaming

## 📝 Notes Importantes

- Le projet utilise PySpark pour la manipulation Big Data
- Les graphes sont construits avec GraphFrames
- Le streaming simule une ingestion temps réel
- Grafana est utilisé pour la visualisation professionnelle

## ✨ Auteur
Mini Netflix Project - 2026
