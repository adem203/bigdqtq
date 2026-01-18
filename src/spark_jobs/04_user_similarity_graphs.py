"""
PHASE 4: User Similarity Graphs (GraphFrames)
- Build user similarity graph based on rating patterns
- Compute similarities between users
- Create heatmap data
"""

from pyspark.sql import SparkSession
from pyspark.sql.functions import col, when, row_number, collect_list, struct, broadcast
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
        .getOrCreate()
    spark.sparkContext.setLogLevel(SPARK_LOG_LEVEL)
    return spark

def load_data(spark):
    """Load ratings and user stats"""
    print("📖 Loading data...")
    
    ratings_df = spark.read.parquet(f"{HDFS_DATA_PATH}/ratings_clean")
    user_stats = spark.read.parquet(f"{HDFS_DATA_PATH}/user_statistics")
    
    return ratings_df, user_stats

def compute_user_similarity(ratings_df):
    """Compute cosine similarity between users based on ratings"""
    print("🔄 Computing user-user similarity matrix...")
    
    from pyspark.sql.functions import sqrt, sum as spark_sum
    
    # Get unique user pairs
    ratings_wide = ratings_df.repartition("movieId")
    
    # Self-join to compare users
    r1 = ratings_df.alias("r1")
    r2 = ratings_df.alias("r2")
    
    # Find common movies
    common_movies = r1.join(
        r2,
        (r1.movieId == r2.movieId) & (r1.userId < r2.userId),
        "inner"
    )
    
    # Compute cosine similarity
    similarity = common_movies.groupBy(r1.userId.alias("user1"), r2.userId.alias("user2")).agg(
        spark_sum(r1.rating * r2.rating).alias("dot_product"),
        spark_sum(r1.rating * r1.rating).alias("norm1_sq"),
        spark_sum(r2.rating * r2.rating).alias("norm2_sq")
    ).filter(col("dot_product") > 0)
    
    # Compute cosine similarity formula
    similarity = similarity.withColumn(
        "similarity",
        col("dot_product") / (sqrt(col("norm1_sq")) * sqrt(col("norm2_sq")))
    ).select("user1", "user2", "similarity")
    
    print(f"✅ Computed {similarity.count():,} user pairs")
    
    return similarity

def filter_strong_similarities(similarity_df):
    """Filter to keep only strong similarities"""
    print(f"🔍 Filtering similarities (threshold: {SIMILARITY_THRESHOLD})...")
    
    strong_sims = similarity_df.filter(
        col("similarity") >= SIMILARITY_THRESHOLD
    )
    
    print(f"✅ {strong_sims.count():,} similar user pairs found")
    
    return strong_sims

def create_similarity_edges(similarity_df):
    """Create edges for graph representation"""
    print("🕸️  Creating graph edges...")
    
    edges = similarity_df.select(
        col("user1").alias("src"),
        col("user2").alias("dst"),
        col("similarity").alias("weight")
    ).union(
        similarity_df.select(
            col("user2").alias("src"),
            col("user1").alias("dst"),
            col("similarity").alias("weight")
        )
    )
    
    return edges

def compute_user_clustering(similarity_df):
    """Compute user clusters based on similarity"""
    print("👥 Computing user clusters...")
    
    # Simple connected components approach
    # Group similar users
    similar_users = similarity_df.filter(
        col("similarity") >= 0.7
    ).select("user1", "user2")
    
    # Create adjacency lists
    clusters = similar_users.union(
        similar_users.select(col("user2").alias("user1"), col("user1").alias("user2"))
    ).groupBy("user1").agg(
        collect_list("user2").alias("similar_users")
    )
    
    return clusters

def save_graph_data(similarity_df, edges, clusters):
    """Save graph data for visualization"""
    print("💾 Saving graph data...")
    
    Path(HDFS_DATA_PATH).mkdir(parents=True, exist_ok=True)
    
    similarity_df.write \
        .mode("overwrite") \
        .parquet(f"{HDFS_DATA_PATH}/user_similarity_matrix")
    
    edges.write \
        .mode("overwrite") \
        .parquet(f"{HDFS_DATA_PATH}/user_similarity_edges")
    
    clusters.write \
        .mode("overwrite") \
        .parquet(f"{HDFS_DATA_PATH}/user_clusters")
    
    print("✅ Graph data saved")

def print_similarity_stats(similarity_df):
    """Print similarity statistics"""
    print("\n" + "="*60)
    print("📊 USER SIMILARITY STATISTICS")
    print("="*60)
    
    stats = similarity_df.select("similarity").describe().show()
    
    print("\n🔝 TOP 10 MOST SIMILAR USERS:")
    similarity_df.orderBy(col("similarity").desc()).limit(10).show()
    
    print("="*60 + "\n")

def main():
    """Main execution"""
    spark = create_spark_session()
    
    try:
        # Load data
        ratings_df, user_stats = load_data(spark)
        
        # Compute similarities
        similarity_df = compute_user_similarity(ratings_df)
        print_similarity_stats(similarity_df)
        
        # Filter and create graph
        strong_sims = filter_strong_similarities(similarity_df)
        edges = create_similarity_edges(strong_sims)
        clusters = compute_user_clustering(similarity_df)
        
        # Save
        save_graph_data(similarity_df, edges, clusters)
        
        print("✨ Phase 4 Complete: User Similarity Graphs")
        
    except Exception as e:
        print(f"❌ Error: {e}")
        raise
    finally:
        spark.stop()

if __name__ == "__main__":
    main()
