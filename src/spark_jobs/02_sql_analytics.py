"""
PHASE 2: SQL Analytics
- Compute top-rated movies
- Analyze rating distributions
- Generate rating statistics
"""

from pyspark.sql import SparkSession
from pyspark.sql.functions import col, count, avg, stddev, min, max, percentile_approx
from pyspark.sql.window import Window
import sys
from pathlib import Path

sys.path.insert(0, str(Path(__file__).parent.parent.parent))
from config import *

def create_spark_session():
    """Initialize Spark Session"""
    spark = SparkSession.builder \
        .master(SPARK_MASTER) \
        .appName(SPARK_APP_NAME) \
        .config("spark.sql.shuffle.partitions", "4") \
        .getOrCreate()
    spark.sparkContext.setLogLevel(SPARK_LOG_LEVEL)
    return spark

def load_processed_data(spark):
    """Load cleaned data from HDFS"""
    print("📖 Loading processed data...")
    
    ratings_df = spark.read.parquet(f"{HDFS_DATA_PATH}/ratings_clean")
    movies_df = spark.read.parquet(f"{HDFS_DATA_PATH}/movies_clean")
    
    print(f"✅ Loaded {ratings_df.count():,} ratings")
    
    return ratings_df, movies_df

def compute_movie_statistics(ratings_df, movies_df):
    """Compute aggregate statistics per movie"""
    print("📊 Computing movie statistics...")
    
    # Join ratings with movies
    movie_stats = ratings_df \
        .join(movies_df, "movieId", "left") \
        .groupBy("movieId", "title") \
        .agg(
            count("rating").alias("rating_count"),
            avg("rating").alias("avg_rating"),
            stddev("rating").alias("stddev_rating"),
            min("rating").alias("min_rating"),
            max("rating").alias("max_rating")
        ) \
        .filter(col("rating_count") >= MIN_RATINGS_PER_MOVIE) \
        .orderBy(col("avg_rating").desc())
    
    return movie_stats

def compute_user_statistics(ratings_df):
    """Compute aggregate statistics per user"""
    print("👥 Computing user statistics...")
    
    user_stats = ratings_df \
        .groupBy("userId") \
        .agg(
            count("rating").alias("rating_count"),
            avg("rating").alias("avg_rating_given"),
            stddev("rating").alias("stddev_rating_given"),
            min("rating").alias("min_rating_given"),
            max("rating").alias("max_rating_given")
        ) \
        .orderBy(col("rating_count").desc())
    
    return user_stats

def compute_rating_distribution(ratings_df):
    """Compute rating distribution statistics"""
    print("📈 Computing rating distribution...")
    
    distribution = ratings_df \
        .groupBy("rating") \
        .agg(count("*").alias("count")) \
        .orderBy("rating")
    
    return distribution

def compute_temporal_trends(ratings_df):
    """Compute ratings over time"""
    print("⏳ Computing temporal trends...")
    
    from pyspark.sql.functions import from_unixtime, year, month, day, hour
    
    temporal = ratings_df \
        .withColumn("timestamp_date", from_unixtime("timestamp", "yyyy-MM-dd")) \
        .groupBy("timestamp_date") \
        .agg(
            count("*").alias("ratings_per_day"),
            avg("rating").alias("avg_rating_per_day")
        ) \
        .orderBy("timestamp_date")
    
    return temporal

def save_analytics(movie_stats, user_stats, distribution, temporal):
    """Save analytics results"""
    print("💾 Saving analytics results...")
    
    Path(HDFS_DATA_PATH).mkdir(parents=True, exist_ok=True)
    
    movie_stats.coalesce(1).write \
        .mode("overwrite") \
        .parquet(f"{HDFS_DATA_PATH}/movie_statistics")
    
    user_stats.coalesce(1).write \
        .mode("overwrite") \
        .parquet(f"{HDFS_DATA_PATH}/user_statistics")
    
    distribution.coalesce(1).write \
        .mode("overwrite") \
        .parquet(f"{HDFS_DATA_PATH}/rating_distribution")
    
    temporal.coalesce(1).write \
        .mode("overwrite") \
        .parquet(f"{HDFS_DATA_PATH}/temporal_trends")
    
    print("✅ Analytics saved")

def print_analytics_summary(movie_stats, user_stats, distribution):
    """Print analytics summary"""
    print("\n" + "="*60)
    print("📊 ANALYTICS SUMMARY")
    print("="*60)
    
    print("\n🎬 TOP 10 HIGHEST RATED MOVIES:")
    movie_stats.limit(10).show(truncate=False)
    
    print("\n👥 TOP 10 MOST ACTIVE USERS:")
    user_stats.limit(10).show()
    
    print("\n⭐ RATING DISTRIBUTION:")
    distribution.show()
    
    print("\n" + "="*60 + "\n")

def main():
    """Main execution"""
    spark = create_spark_session()
    
    try:
        # Load data
        ratings_df, movies_df = load_processed_data(spark)
        
        # Compute analytics
        movie_stats = compute_movie_statistics(ratings_df, movies_df)
        user_stats = compute_user_statistics(ratings_df)
        distribution = compute_rating_distribution(ratings_df)
        temporal = compute_temporal_trends(ratings_df)
        
        # Print and save results
        print_analytics_summary(movie_stats, user_stats, distribution)
        save_analytics(movie_stats, user_stats, distribution, temporal)
        
        print("✨ Phase 2 Complete: SQL Analytics")
        
    except Exception as e:
        print(f"❌ Error: {e}")
        raise
    finally:
        spark.stop()

if __name__ == "__main__":
    main()
