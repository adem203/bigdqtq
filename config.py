"""
Configuration centralisée pour le projet Mini Netflix
"""
import os
from pathlib import Path

# Paths
PROJECT_ROOT = Path(__file__).parent
DATA_RAW = PROJECT_ROOT / "data" / "raw"
DATA_PROCESSED = PROJECT_ROOT / "data" / "processed"
DATA_STREAMING = PROJECT_ROOT / "data" / "streaming"

# HDFS Simulation (Local paths)
HDFS_DATA_PATH = str(DATA_PROCESSED / "hdfs_data")
HDFS_MODELS_PATH = str(DATA_PROCESSED / "hdfs_models")

# Spark Configuration
SPARK_MASTER = "local[*]"
SPARK_APP_NAME = "MiniNetflixRecommendationSystem"
SPARK_LOG_LEVEL = "WARN"

# ALS Model Parameters
ALS_RANK = 10                    # Number of latent factors
ALS_MAX_ITERATIONS = 20          # Training iterations
ALS_REG_PARAM = 0.1             # Regularization parameter
ALS_ALPHA = 40.0                # Confidence level for implicit feedback
ALS_COLD_START_STRATEGY = "drop" # Handle cold start users

# GraphFrames Parameters
SIMILARITY_THRESHOLD = 0.5       # Minimum similarity for user-user connections
TOP_SIMILAR_USERS = 10          # Number of similar users to show

# Streaming Parameters
STREAMING_BATCH_INTERVAL = 5     # Batch interval in seconds
STREAMING_TIMEOUT = 300          # Timeout in seconds
STREAMING_RATE_LIMIT = 100      # Max records per batch

# Data Quality Parameters
MIN_RATINGS_PER_USER = 5        # Minimum ratings for user inclusion
MIN_RATINGS_PER_MOVIE = 5       # Minimum ratings for movie inclusion
RATING_SCALE = (0.5, 5.0)       # Valid rating range

# Visualization Parameters
TOP_N_MOVIES = 20               # Top N movies to display
TOP_N_RECOMMENDATIONS = 5       # Recommendations per user
HISTOGRAM_BINS = 20             # Histogram bins for ratings distribution

# Grafana Parameters
GRAFANA_URL = "http://localhost:3000"
GRAFANA_API_KEY = os.getenv("GRAFANA_API_KEY", "")
GRAFANA_DASHBOARD_NAME = "Mini Netflix"
GRAFANA_DATASOURCE = "Prometheus"

# MovieLens Dataset Info
MOVIELENS_DATASET_SIZE = "100k"
MOVIELENS_URL = "https://grouplens.org/datasets/movielens/100k/"

# Output Configuration
OUTPUT_FORMAT = "parquet"       # parquet, csv, json
REPARTITION_FACTOR = 4         # Number of partitions for large data

# Model Evaluation Metrics
RMSE_THRESHOLD = 1.0           # RMSE target
MAE_THRESHOLD = 0.8            # MAE target

# Feature Engineering
USE_IMPLICIT_FEEDBACK = True    # Use implicit feedback in ALS
FEATURE_SCALING = True          # Normalize features

print("✅ Configuration loaded successfully")
