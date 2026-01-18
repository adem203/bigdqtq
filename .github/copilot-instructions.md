<!-- Copilot customization for Mini Netflix project -->

## Mini Netflix Project Guide

This project is a comprehensive Big Data recommendation system using Apache Spark.

### Project Structure
- `src/spark_jobs/` - Core Spark processing jobs (5 phases)
- `src/streaming/` - Real-time streaming consumer
- `data/` - Raw, processed, and streaming data directories
- `grafana/` - Dashboard configuration for visualization
- `config.py` - Centralized configuration file

### Key Features
1. **Data Ingestion & Cleaning** - Load and preprocess MovieLens dataset
2. **SQL Analytics** - Compute statistics and trends
3. **ALS Model Training** - Collaborative filtering with MLlib
4. **User Similarity Graphs** - GraphFrames analysis
5. **Streaming** - Real-time rating ingestion

### Running the Project
**Windows:** `run.bat` or `python run_pipeline.py`
**Linux/Mac:** `bash run.sh` or `python3 run_pipeline.py`

### Requirements
- Python 3.8+
- PySpark 3.5.0
- 4GB+ RAM
- Java Runtime (for Spark)

### Configuration
Edit `config.py` to adjust:
- ALS model parameters (rank, iterations, regularization)
- Streaming batch intervals
- Data quality thresholds
- Output format (parquet/csv)

### Troubleshooting
- **PySpark not found**: Run `pip install pyspark`
- **Java not found**: Install Java Runtime Environment
- **Out of memory**: Reduce dataset size or increase JVM heap
- **Data files not found**: Download MovieLens 100k dataset

### Dashboard Integration
1. Import `grafana/mini-netflix-dashboard.json` into Grafana
2. Configure data sources (Prometheus or JSON API)
3. Access dashboard at `http://localhost:3000`

### Output Data
- `data/processed/hdfs_data/` - Parquet files with analytics
- `data/processed/hdfs_models/` - Trained ALS model
- `data/streaming/` - Real-time streaming events

