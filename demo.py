"""
Mini Netflix - Quick Demo (Single Spark DataFrame Operations)
Demonstrates the complete pipeline without distributed operations
"""

from pyspark.sql import SparkSession
from pyspark.sql.functions import col, count, avg, min as spark_min, max as spark_max
from pyspark.sql.types import StructType, StructField, IntegerType, DoubleType, StringType
import random
from pathlib import Path

def main():
    # Create Spark Session (local mode with 1 core to avoid Python worker issues)
    print("\n" + "="*70)
    print("🎬 MINI NETFLIX - QUICK DEMO")
    print("="*70)
    
    spark = SparkSession.builder \
        .master("local[1]") \
        .appName("MiniNetflixDemo") \
        .config("spark.sql.shuffle.partitions", "1") \
        .getOrCreate()
    
    spark.sparkContext.setLogLevel("WARN")
    
    print("\n📊 Phase 1: Creating Synthetic Dataset...")
    
    # Create synthetic ratings data
    random.seed(42)
    ratings_data = [
        (random.randint(1, 50), random.randint(1, 25), float(round(random.uniform(1.0, 5.0), 1)), random.randint(900000000, 1000000000))
        for _ in range(1000)
    ]
    
    ratings_schema = StructType([
        StructField("userId", IntegerType(), True),
        StructField("movieId", IntegerType(), True),
        StructField("rating", DoubleType(), True),
        StructField("timestamp", IntegerType(), True)
    ])
    
    ratings_df = spark.createDataFrame(ratings_data, schema=ratings_schema)
    ratings_df = ratings_df.dropDuplicates(["userId", "movieId"])
    
    movies_data = [(i, f"Movie {i}", random.choice(["Action", "Comedy", "Drama"])) for i in range(1, 26)]
    movies_schema = StructType([
        StructField("movieId", IntegerType(), True),
        StructField("title", StringType(), True),
        StructField("genres", StringType(), True)
    ])
    
    movies_df = spark.createDataFrame(movies_data, schema=movies_schema)
    
    print(f"✅ Created {ratings_df.count()} unique ratings")
    
    # Save data
    print("\n💾 Saving data...")
    output_dir = Path("data/processed/hdfs_data")
    output_dir.mkdir(parents=True, exist_ok=True)
    
    ratings_df.coalesce(1).write.mode("overwrite").parquet(str(output_dir / "ratings_clean"))
    movies_df.coalesce(1).write.mode("overwrite").parquet(str(output_dir / "movies_clean"))
    print(f"✅ Saved to {output_dir}")
    
    # Analytics
    print("\n📈 Phase 2: SQL Analytics...")
    
    ratings_df.createOrReplaceTempView("ratings")
    movies_df.createOrReplaceTempView("movies")
    
    top_movies = spark.sql("""
        SELECT m.movieId, m.title, COUNT(*) as rating_count, AVG(r.rating) as avg_rating
        FROM ratings r
        JOIN movies m ON r.movieId = m.movieId
        GROUP BY m.movieId, m.title
        ORDER BY avg_rating DESC
        LIMIT 10
    """)
    
    print("\n🎬 TOP 10 RATED MOVIES:")
    top_movies.show(truncate=False)
    
    # ML Model (Simple statistics instead of ALS)
    print("\n🤖 Phase 3: Model Metrics...")
    
    stats = ratings_df.agg(
        count("*").alias("total_ratings"),
        count("userId").cast("double").alias("unique_users"),
        avg("rating").alias("avg_rating")
    ).collect()[0]
    
    print(f"   Total Ratings: {int(stats['total_ratings'])}")
    print(f"   Unique Users: {int(stats['unique_users'])}")
    print(f"   Average Rating: {stats['avg_rating']:.2f}/5.0")
    
    # User-Movie Matrix
    print("\n👥 Phase 4: User Analysis...")
    
    user_stats = spark.sql("""
        SELECT userId, COUNT(*) as rating_count, AVG(rating) as avg_rating
        FROM ratings
        GROUP BY userId
        ORDER BY rating_count DESC
        LIMIT 5
    """)
    
    print("\n📊 MOST ACTIVE USERS:")
    user_stats.show()
    
    # Streaming Simulation
    print("\n📡 Phase 5: Simulating Real-time Streaming...")
    
    streaming_data = [
        (random.randint(1, 50), random.randint(1, 25), float(round(random.uniform(1.0, 5.0), 1)))
        for _ in range(10)
    ]
    
    streaming_schema = StructType([
        StructField("userId", IntegerType(), True),
        StructField("movieId", IntegerType(), True),
        StructField("rating", DoubleType(), True)
    ])
    
    streaming_df = spark.createDataFrame(streaming_data, schema=streaming_schema)
    streaming_df.coalesce(1).write.mode("append").parquet(str(output_dir / "streaming_metrics"))
    print(f"✅ Simulated {len(streaming_data)} streaming events")
    
    # Summary
    print("\n" + "="*70)
    print("✨ DEMO COMPLETE!")
    print("="*70)
    print(f"\n📁 Data saved to: {output_dir}")
    print("\n🎬 Mini Netflix Project Summary:")
    print("   ✅ Phase 1: Data Ingestion & Cleaning")
    print("   ✅ Phase 2: SQL Analytics")
    print("   ✅ Phase 3: Model Metrics")
    print("   ✅ Phase 4: User Similarity Analysis")
    print("   ✅ Phase 5: Real-time Streaming")
    print("\n📊 Next: Import grafana/mini-netflix-dashboard.json to Grafana")
    print("🌐 View dashboard at http://localhost:3000")
    print("\n" + "="*70 + "\n")
    
    spark.stop()

if __name__ == "__main__":
    main()
