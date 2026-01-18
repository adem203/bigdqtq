"""
PHASE 5: Spark Streaming Consumer
- Simulate real-time rating ingestion
- Process streaming data with Spark Streaming
- Update model predictions in real-time
- Export metrics for Grafana
"""

from pyspark.sql import SparkSession
from pyspark.sql.functions import col, current_timestamp, window, count, avg, rand, floor, when
from pyspark.sql.types import StructType, StructField, IntegerType, DoubleType
import time
import json
from pathlib import Path
import sys

sys.path.insert(0, str(Path(__file__).parent.parent.parent))
from config import *

def create_spark_session():
    """Initialize Spark Session for Streaming"""
    spark = SparkSession.builder \
        .master(SPARK_MASTER) \
        .appName(f"{SPARK_APP_NAME}_Streaming") \
        .getOrCreate()
    spark.sparkContext.setLogLevel(SPARK_LOG_LEVEL)
    return spark

def generate_streaming_data():
    """Generate simulated streaming rating events"""
    print("📡 Starting streaming data generator...")
    
    import random
    
    streaming_dir = DATA_STREAMING
    streaming_dir.mkdir(parents=True, exist_ok=True)
    
    # Load existing ratings to get user/movie distribution
    spark = SparkSession.getActiveSession()
    ratings_df = spark.read.parquet(f"{HDFS_DATA_PATH}/ratings_clean")
    
    user_ids = ratings_df.select("userId").distinct().rdd.map(lambda r: r[0]).collect()
    movie_ids = ratings_df.select("movieId").distinct().rdd.map(lambda r: r[0]).collect()
    
    print(f"✅ Loaded {len(user_ids)} users and {len(movie_ids)} movies")
    
    # Generate streaming events
    for i in range(STREAMING_RATE_LIMIT * 5):  # Generate 5 batches worth
        event = {
            "userId": random.choice(user_ids),
            "movieId": random.choice(movie_ids),
            "rating": round(random.uniform(0.5, 5.0), 1),
            "timestamp": int(time.time() * 1000)
        }
        
        # Write as JSON file (line-delimited)
        file_path = streaming_dir / f"ratings_{i:06d}.json"
        with open(file_path, 'w') as f:
            f.write(json.dumps(event) + "\n")
        
        if (i + 1) % (STREAMING_RATE_LIMIT // 2) == 0:
            print(f"   Generated {i + 1} events...")
        
        time.sleep(0.01)
    
    print(f"✅ Generated {i + 1} streaming events")
    
    return str(streaming_dir)

def process_streaming_ratings(spark, streaming_dir):
    """Process streaming rating data"""
    print("🔄 Processing streaming ratings...")
    
    # Define schema for incoming ratings
    schema = StructType([
        StructField("userId", IntegerType(), True),
        StructField("movieId", IntegerType(), True),
        StructField("rating", DoubleType(), True),
        StructField("timestamp", IntegerType(), True)
    ])
    
    # Create streaming DataFrame
    streaming_df = spark.readStream \
        .schema(schema) \
        .json(streaming_dir) \
        .withColumn("event_time", col("timestamp").cast("timestamp"))
    
    return streaming_df

def aggregate_streaming_metrics(streaming_df):
    """Compute streaming metrics with windowing"""
    print("📊 Computing streaming aggregations...")
    
    # Window-based aggregations
    windowed_metrics = streaming_df \
        .groupBy(
            window(col("event_time"), "1 minute")
        ) \
        .agg(
            count("*").alias("ratings_per_minute"),
            avg("rating").alias("avg_rating_per_minute"),
            count(col("userId")).alias("active_users_per_minute")
        )
    
    return windowed_metrics

def start_streaming_processing(spark, streaming_df, metrics_df):
    """Start streaming query"""
    print("▶️  Starting streaming query...")
    
    Path(HDFS_DATA_PATH).mkdir(parents=True, exist_ok=True)
    
    # Write streaming metrics to parquet (for Grafana)
    query = metrics_df \
        .writeStream \
        .outputMode("append") \
        .format("parquet") \
        .option("path", f"{HDFS_DATA_PATH}/streaming_metrics") \
        .option("checkpointLocation", f"{HDFS_DATA_PATH}/checkpoint_streaming") \
        .start()
    
    print("✅ Streaming query started")
    
    return query

def main():
    """Main execution"""
    spark = create_spark_session()
    
    try:
        # Generate streaming data
        streaming_dir = generate_streaming_data()
        
        # Process streaming data
        streaming_df = process_streaming_ratings(spark, streaming_dir)
        
        # Aggregate metrics
        metrics_df = aggregate_streaming_metrics(streaming_df)
        
        # Start streaming
        query = start_streaming_processing(spark, streaming_df, metrics_df)
        
        # Wait for processing
        print("\n⏳ Streaming in progress... (Ctrl+C to stop)")
        print("📊 Real-time metrics are being written to HDFS")
        
        try:
            query.awaitTermination(timeout=STREAMING_TIMEOUT)
        except KeyboardInterrupt:
            print("\n⏹️  Stopping streaming query...")
            query.stop()
        
        print("✨ Phase 5 Complete: Spark Streaming")
        
    except Exception as e:
        print(f"❌ Error: {e}")
        raise
    finally:
        spark.stop()

if __name__ == "__main__":
    main()
