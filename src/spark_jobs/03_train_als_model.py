"""
PHASE 3: Train ALS Recommendation Model
- Build collaborative filtering model with ALS
- Train on rating data
- Evaluate model performance (RMSE)
- Save model for inference
"""

from pyspark.sql import SparkSession
from pyspark.ml.recommendation import ALS
from pyspark.ml.evaluation import RegressionEvaluator
from pyspark.sql.functions import col, random
import sys
from pathlib import Path

sys.path.insert(0, str(Path(__file__).parent.parent.parent))
from config import *

def create_spark_session():
    """Initialize Spark Session"""
    spark = SparkSession.builder \
        .master(SPARK_MASTER) \
        .appName(SPARK_APP_NAME) \
        .config("spark.ml.recommendation.als.iterationSeed", 1) \
        .getOrCreate()
    spark.sparkContext.setLogLevel(SPARK_LOG_LEVEL)
    return spark

def load_ratings_data(spark):
    """Load cleaned ratings data"""
    print("📖 Loading ratings data...")
    
    ratings_df = spark.read.parquet(f"{HDFS_DATA_PATH}/ratings_clean")
    print(f"✅ Loaded {ratings_df.count():,} ratings")
    
    return ratings_df

def split_data(ratings_df):
    """Split data into train and test sets"""
    print("🔀 Splitting data (80/20)...")
    
    train_df, test_df = ratings_df.randomSplit([0.8, 0.2], seed=42)
    
    print(f"   Train: {train_df.count():,} ratings")
    print(f"   Test: {test_df.count():,} ratings")
    
    return train_df, test_df

def train_als_model(train_df):
    """Train ALS model"""
    print("🤖 Training ALS model...")
    print(f"   Rank: {ALS_RANK}")
    print(f"   Max Iterations: {ALS_MAX_ITERATIONS}")
    print(f"   Reg Param: {ALS_REG_PARAM}")
    
    als = ALS(
        rank=ALS_RANK,
        maxIter=ALS_MAX_ITERATIONS,
        regParam=ALS_REG_PARAM,
        userCol="userId",
        itemCol="movieId",
        ratingCol="rating",
        coldStartStrategy=ALS_COLD_START_STRATEGY,
        nonnegative=True,
        seed=42
    )
    
    model = als.fit(train_df)
    
    print("✅ Model trained successfully")
    
    return model

def evaluate_model(model, test_df):
    """Evaluate model performance"""
    print("📊 Evaluating model...")
    
    predictions = model.transform(test_df).dropna()
    
    evaluator = RegressionEvaluator(
        metricName="rmse",
        labelCol="rating",
        predictionCol="prediction"
    )
    
    rmse = evaluator.evaluate(predictions)
    
    # Also compute MAE
    from pyspark.sql.functions import abs, avg
    mae = predictions.select(
        avg(abs(col("rating") - col("prediction")))
    ).collect()[0][0]
    
    print(f"\n" + "="*60)
    print("📈 MODEL EVALUATION METRICS")
    print("="*60)
    print(f"RMSE (Root Mean Squared Error): {rmse:.4f}")
    print(f"MAE (Mean Absolute Error):      {mae:.4f}")
    print(f"Target RMSE:                    {RMSE_THRESHOLD}")
    print(f"Target MAE:                     {MAE_THRESHOLD}")
    
    if rmse <= RMSE_THRESHOLD:
        print("✅ RMSE within target!")
    else:
        print(f"⚠️  RMSE exceeds target by {rmse - RMSE_THRESHOLD:.4f}")
    
    print("="*60 + "\n")
    
    return rmse, mae, predictions

def generate_recommendations(model, ratings_df):
    """Generate recommendations for all users"""
    print("🎯 Generating recommendations for all users...")
    
    # Get unique users
    users_df = ratings_df.select("userId").distinct().limit(100)
    
    # Generate top-N recommendations for each user
    user_recs = model.recommendForUserSubset(users_df, TOP_N_RECOMMENDATIONS)
    
    print(f"✅ Generated recommendations for {user_recs.count()} users")
    
    return user_recs

def save_model(model, user_recommendations):
    """Save trained model and recommendations"""
    print("💾 Saving model and recommendations...")
    
    Path(HDFS_MODELS_PATH).mkdir(parents=True, exist_ok=True)
    
    model.write().overwrite().save(f"{HDFS_MODELS_PATH}/als_model")
    
    user_recommendations.write \
        .mode("overwrite") \
        .parquet(f"{HDFS_DATA_PATH}/user_recommendations")
    
    print("✅ Model saved")
    
    return f"{HDFS_MODELS_PATH}/als_model"

def print_sample_recommendations(user_recs):
    """Print sample recommendations"""
    print("\n" + "="*80)
    print("🎬 SAMPLE RECOMMENDATIONS (Top 5 Users)")
    print("="*80)
    
    user_recs.limit(5).show(truncate=False)
    
    print("="*80 + "\n")

def main():
    """Main execution"""
    spark = create_spark_session()
    
    try:
        # Load and prepare data
        ratings_df = load_ratings_data(spark)
        train_df, test_df = split_data(ratings_df)
        
        # Train model
        model = train_als_model(train_df)
        
        # Evaluate
        rmse, mae, predictions = evaluate_model(model, test_df)
        
        # Generate recommendations
        user_recs = generate_recommendations(model, ratings_df)
        print_sample_recommendations(user_recs)
        
        # Save
        save_model(model, user_recs)
        
        print("✨ Phase 3 Complete: ALS Model Training")
        
    except Exception as e:
        print(f"❌ Error: {e}")
        raise
    finally:
        spark.stop()

if __name__ == "__main__":
    main()
