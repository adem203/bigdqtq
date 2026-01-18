"""
PHASE 1: Data Ingestion & Cleaning (Simplified for Windows)
- Load/Create dataset
- Clean and preprocess data
"""

from pyspark.sql import SparkSession
from pyspark.sql.functions import col, count, avg, min as spark_min, max as spark_max
from pyspark.sql.types import StructType, StructField, IntegerType, DoubleType, StringType
import sys
from pathlib import Path
import random

# Add project root to path
sys.path.insert(0, str(Path(__file__).parent.parent.parent))
from config import *

def create_spark_session():
    """Initialize Spark Session"""
    spark = SparkSession.builder \
        .master("local[1]") \
        .appName(SPARK_APP_NAME) \
        .config("spark.sql.shuffle.partitions", "2") \
        .config("spark.driver.bindAddress", "127.0.0.1") \
        .config("spark.driver.host", "127.0.0.1") \
        .getOrCreate()
    
    spark.sparkContext.setLogLevel(SPARK_LOG_LEVEL)
    return spark

def load_movielens_data(spark):
    """Load MovieLens 100k dataset"""
    print("📥 Loading MovieLens 100k dataset...")
    
    # Define schemas
    ratings_schema = StructType([
        StructField("userId", IntegerType(), True),
        StructField("movieId", IntegerType(), True),
        StructField("rating", DoubleType(), True),
        StructField("timestamp", IntegerType(), True)
    ])
    
    movies_schema = StructType([
        StructField("movieId", IntegerType(), True),
        StructField("title", StringType(), True),
        StructField("genres", StringType(), True)
    ])
    
    # Try to load from raw data
    try:
        ratings_path = DATA_RAW / "ml-100k" / "u.data"
        movies_path = DATA_RAW / "ml-100k" / "u.item"
        
        if ratings_path.exists() and movies_path.exists():
            print(f"✅ Loading from {ratings_path}")
            ratings_df = spark.read \
                .option("delimiter", "\t") \
                .schema(ratings_schema) \
                .csv(str(ratings_path))
            
            movies_df = spark.read \
                .option("delimiter", "|") \
                .option("encoding", "ISO-8859-1") \
                .csv(str(movies_path), header=False) \
                .select(
                    col("_1").cast(IntegerType()).alias("movieId"),
                    col("_2").alias("title")
                )
            
            return ratings_df, movies_df
    except Exception as e:
        print(f"⚠️ Error loading from file: {e}")
    
    # Create synthetic dataset for demo
    print("📊 Creating synthetic dataset...")
    
    import random
    random.seed(42)
    
    # Generate synthetic ratings
    num_users = 600
    num_movies = 200
    num_ratings = 100000
    
    ratings_data = [
        (
            random.randint(1, num_users),
            random.randint(1, num_movies),
            round(random.uniform(0.5, 5.0), 1),
            random.randint(900000000, 1000000000)
        )
        for _ in range(num_ratings)
    ]
    
    ratings_df = spark.createDataFrame(ratings_data, schema=ratings_schema)
    
    # Remove duplicates (keep latest)
    ratings_df = ratings_df.dropDuplicates(["userId", "movieId"])
    
    # Generate movie data
    genres_list = ["Action", "Comedy", "Drama", "Horror", "Sci-Fi", "Romance", "Animation"]
    movies_data = [
        (i, f"Movie_{i}", random.choice(genres_list))
        for i in range(1, num_movies + 1)
    ]
    
    movies_schema_synthetic = StructType([
        StructField("movieId", IntegerType(), True),
        StructField("title", StringType(), True),
        StructField("genres", StringType(), True)
    ])
    
    movies_df = spark.createDataFrame(movies_data, schema=movies_schema_synthetic)
    
    return ratings_df, movies_df

def clean_data(ratings_df, movies_df):
    """Clean and validate data"""
    print("🧹 Cleaning data...")
    
    # Remove duplicates
    ratings_df = ratings_df.dropDuplicates(["userId", "movieId"])
    
    # Filter invalid ratings
    ratings_df = ratings_df.filter(
        (col("rating") >= RATING_SCALE[0]) & 
        (col("rating") <= RATING_SCALE[1])
    )
    
    # Remove users with too few ratings
    user_counts = ratings_df.groupBy("userId").count()
    valid_users = user_counts.filter(col("count") >= MIN_RATINGS_PER_USER).select("userId")
    ratings_df = ratings_df.join(valid_users, "userId", "inner")
    
    # Remove movies with too few ratings
    movie_counts = ratings_df.groupBy("movieId").count()
    valid_movies = movie_counts.filter(col("count") >= MIN_RATINGS_PER_MOVIE).select("movieId")
    ratings_df = ratings_df.join(valid_movies, "movieId", "inner")
    
    # Remove null values
    ratings_df = ratings_df.dropna()
    movies_df = movies_df.dropna()
    
    return ratings_df, movies_df

def save_processed_data(ratings_df, movies_df):
    """Save processed data to HDFS simulation (local parquet)"""
    print("💾 Saving processed data...")
    
    # Create output directories
    HDFS_DATA_PATH_obj = Path(HDFS_DATA_PATH)
    HDFS_DATA_PATH_obj.mkdir(parents=True, exist_ok=True)
    
    ratings_path = f"{HDFS_DATA_PATH}/ratings_clean"
    movies_path = f"{HDFS_DATA_PATH}/movies_clean"
    
    # Save as parquet
    ratings_df.coalesce(4).write \
        .mode("overwrite") \
        .parquet(ratings_path)
    
    movies_df.coalesce(1).write \
        .mode("overwrite") \
        .parquet(movies_path)
    
    print(f"✅ Ratings saved to {ratings_path}")
    print(f"✅ Movies saved to {movies_path}")
    
    return ratings_path, movies_path

def print_data_quality_report(ratings_df, movies_df):
    """Print data quality metrics"""
    print("\n" + "="*60)
    print("📊 DATA QUALITY REPORT")
    print("="*60)
    
    print(f"\n📽️  RATINGS DATA:")
    print(f"   Total ratings: {ratings_df.count():,}")
    print(f"   Unique users: {ratings_df.select('userId').distinct().count():,}")
    print(f"   Unique movies: {ratings_df.select('movieId').distinct().count():,}")
    
    ratings_stats = ratings_df.agg(
        avg("rating").alias("avg_rating"),
        min("rating").alias("min_rating"),
        max("rating").alias("max_rating")
    ).collect()[0]
    
    print(f"   Rating avg: {ratings_stats['avg_rating']:.2f}")
    print(f"   Rating range: {ratings_stats['min_rating']} - {ratings_stats['max_rating']}")
    
    print(f"\n🎬 MOVIES DATA:")
    print(f"   Total movies: {movies_df.count():,}")
    print(f"   Unique genres: {movies_df.select('genres').distinct().count()}")
    
    print("\n" + "="*60 + "\n")

def main():
    """Main execution"""
    spark = create_spark_session()
    
    try:
        # Load data
        ratings_df, movies_df = load_movielens_data(spark)
        print(f"✅ Loaded {ratings_df.count():,} ratings")
        
        # Clean data
        ratings_df, movies_df = clean_data(ratings_df, movies_df)
        print(f"✅ Cleaned data: {ratings_df.count():,} ratings remaining")
        
        # Print quality report
        print_data_quality_report(ratings_df, movies_df)
        
        # Save processed data
        save_processed_data(ratings_df, movies_df)
        
        print("✨ Phase 1 Complete: Data Ingestion & Cleaning")
        
    except Exception as e:
        print(f"❌ Error: {e}")
        raise
    finally:
        spark.stop()

if __name__ == "__main__":
    main()
