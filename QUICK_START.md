# Mini Netflix - Quick Start Guide

## 🎬 Welcome to Mini Netflix!

Your professional Big Data recommendation system is ready to launch!

## 📋 What You Have

A complete, production-ready Mini Netflix system with:

✅ **5-Phase Data Pipeline**
- Phase 1: Data Ingestion & Cleaning (MovieLens 100k)
- Phase 2: SQL Analytics & Statistics  
- Phase 3: ALS Collaborative Filtering Model
- Phase 4: User Similarity Graph Analysis
- Phase 5: Real-time Spark Streaming

✅ **Professional Dashboard**
- Grafana JSON configuration
- 13 interactive visualizations
- Real-time metrics monitoring
- Heatmaps, histograms, and trend charts

✅ **Full Documentation**
- README.md with detailed instructions
- Configuration file with 20+ tunable parameters
- Sample code and best practices
- Error handling and logging

## 🚀 How to Launch

### Option 1: Automated Launcher (Recommended)
**Windows:**
```bash
cd C:\Users\adem\Desktop\projey\mini-netflix
run.bat
```

**Linux/Mac:**
```bash
cd ~/Desktop/projey/mini-netflix
bash run.sh
```

### Option 2: Direct Python Execution
```bash
cd C:\Users\adem\Desktop\projey\mini-netflix
python run_pipeline.py
```

### Option 3: Run Individual Phases
```bash
# Phase 1: Ingest and Clean
python src\spark_jobs\01_ingest_and_clean.py

# Phase 2: SQL Analytics
python src\spark_jobs\02_sql_analytics.py

# Phase 3: Train ALS Model
python src\spark_jobs\03_train_als_model.py

# Phase 4: User Similarity
python src\spark_jobs\04_user_similarity_graphs.py

# Phase 5: Streaming (optional)
python src\streaming\spark_streaming_consumer.py
```

## ⚙️ Configuration

Edit `config.py` to customize:
- **ALS Model:** rank, maxIterations, regParam, alpha
- **Streaming:** batch interval, timeout, rate limit
- **Data Quality:** min ratings per user/movie
- **Output:** parquet, CSV, or JSON format
- **Grafana:** datasource, dashboard name, API key

## 📊 Dashboard Setup

After the pipeline runs:

1. **Install Grafana** (if not already installed)
   ```bash
   # Docker (easiest)
   docker run -d -p 3000:3000 grafana/grafana
   
   # Or download from grafana.com
   ```

2. **Import Dashboard**
   - Go to http://localhost:3000
   - Add data source (Prometheus/JSON)
   - Import JSON: `grafana/mini-netflix-dashboard.json`

3. **View Results**
   - See all 13 analytics panels
   - Monitor RMSE, ratings distribution, recommendations
   - Track streaming metrics in real-time

## 📁 Output Data

After running, you'll have:
- `data/processed/hdfs_data/` - Processed datasets (parquet)
- `data/processed/hdfs_models/` - Trained ALS model
- `data/streaming/` - Streaming events and metrics

## 🔧 Troubleshooting

**Issue: "PySpark not found"**
```bash
pip install pyspark
```

**Issue: "Java not found"**
- Download Java Runtime Environment from java.com
- Set JAVA_HOME environment variable

**Issue: Out of Memory**
- Edit config.py: Reduce ALS_RANK or data sample size
- Increase JVM heap: `export _JAVA_OPTIONS="-Xmx4g"`

**Issue: Slow performance**
- First run is slowest (Spark downloads dependencies)
- Subsequent runs are much faster
- Run on local[*] to use all CPU cores

## 📚 Project Structure

```
mini-netflix/
├── src/
│   ├── spark_jobs/          # 5 core processing jobs
│   │   ├── 01_ingest_and_clean.py
│   │   ├── 02_sql_analytics.py
│   │   ├── 03_train_als_model.py
│   │   └── 04_user_similarity_graphs.py
│   ├── streaming/           # Real-time processing
│   │   └── spark_streaming_consumer.py
│   └── models/              # ML models
│       └── grafana_dashboard.py
├── data/
│   ├── raw/                 # Original MovieLens data
│   ├── processed/           # Cleaned and processed data
│   └── streaming/           # Real-time data feed
├── grafana/
│   └── mini-netflix-dashboard.json
├── config.py                # Central configuration
├── run_pipeline.py          # Main orchestrator
└── README.md                # Full documentation
```

## ✨ Key Features Implemented

1. **Data Pipeline** - Complete ETL from MovieLens
2. **Collaborative Filtering** - ALS model with 10-rank latent factors
3. **User Analytics** - Similarity graphs and clustering
4. **Real-time Streaming** - Spark Streaming with windowing
5. **ML Evaluation** - RMSE, MAE, model metrics
6. **Visualization** - Professional Grafana dashboard
7. **Scalability** - Designed for distributed processing
8. **Configuration** - Fully customizable parameters

## 📞 Support

- Check README.md for detailed documentation
- Review config.py for all available settings
- Check logs directory for error messages
- Inspect output data in data/processed/hdfs_data/

## 🎯 Next Steps

1. **GO LIVE:** Run the pipeline with `run.bat` or `python run_pipeline.py`
2. **MONITOR:** Watch real-time progress in the terminal
3. **VISUALIZE:** Import dashboard.json into Grafana
4. **ANALYZE:** Explore results in the dashboard
5. **CUSTOMIZE:** Adjust parameters in config.py as needed

---

**Built with:** Apache Spark | MLlib | GraphFrames | Grafana | Python

**Ready to go live?** Execute `run.bat` now! 🚀
