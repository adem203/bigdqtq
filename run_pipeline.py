"""
Main orchestration script to run the entire pipeline
- Executes all 5 phases sequentially
- Provides progress tracking
"""

import subprocess
import sys
from pathlib import Path
import time

def run_phase(phase_num, script_path, description):
    """Run a single phase and track execution"""
    print("\n" + "="*70)
    print(f"🚀 PHASE {phase_num}: {description}")
    print("="*70 + "\n")
    
    try:
        result = subprocess.run(
            [sys.executable, script_path],
            cwd=Path(script_path).parent.parent.parent,
            capture_output=False,
            text=True
        )
        
        if result.returncode == 0:
            print(f"\n✅ Phase {phase_num} completed successfully!\n")
            return True
        else:
            print(f"\n❌ Phase {phase_num} failed!\n")
            return False
    except Exception as e:
        print(f"\n❌ Error running phase {phase_num}: {e}\n")
        return False

def main():
    """Run entire pipeline"""
    project_root = Path(__file__).parent
    
    print("\n" + "="*70)
    print("🎬 MINI NETFLIX RECOMMENDATION SYSTEM - FULL PIPELINE")
    print("="*70)
    print("\nThis will execute all phases of the Big Data project:")
    print("1. Data Ingestion & Cleaning")
    print("2. SQL Analytics")
    print("3. ALS Model Training")
    print("4. User Similarity Graphs")
    print("5. Spark Streaming Consumer")
    print("\nEstimated time: 10-15 minutes (depending on dataset size)")
    
    start_time = time.time()
    
    # Phase 1: Ingest and Clean
    if not run_phase(
        1,
        str(project_root / "src" / "spark_jobs" / "01_ingest_and_clean.py"),
        "Data Ingestion & Cleaning"
    ):
        return False
    
    # Phase 2: SQL Analytics
    if not run_phase(
        2,
        str(project_root / "src" / "spark_jobs" / "02_sql_analytics.py"),
        "SQL Analytics"
    ):
        return False
    
    # Phase 3: Train ALS Model
    if not run_phase(
        3,
        str(project_root / "src" / "spark_jobs" / "03_train_als_model.py"),
        "ALS Model Training"
    ):
        return False
    
    # Phase 4: User Similarity
    if not run_phase(
        4,
        str(project_root / "src" / "spark_jobs" / "04_user_similarity_graphs.py"),
        "User Similarity Graphs"
    ):
        return False
    
    # Phase 5: Streaming (optional - runs indefinitely)
    print("\n" + "="*70)
    print("🚀 PHASE 5: Spark Streaming Consumer")
    print("="*70)
    print("\nNote: Streaming will run continuously. Press Ctrl+C to stop.")
    print("To skip streaming and go directly to viewing results, type 'skip'\n")
    
    user_input = input("Continue with streaming? (yes/skip): ").strip().lower()
    
    if user_input != "skip":
        run_phase(
            5,
            str(project_root / "src" / "streaming" / "spark_streaming_consumer.py"),
            "Real-time Streaming"
        )
    
    # Summary
    end_time = time.time()
    duration = (end_time - start_time) / 60
    
    print("\n" + "="*70)
    print("✨ PIPELINE COMPLETED!")
    print("="*70)
    print(f"\n⏱️  Total execution time: {duration:.1f} minutes")
    print("\n📊 Next Steps:")
    print("   1. Import grafana/mini-netflix-dashboard.json into Grafana")
    print("   2. Configure Grafana data sources (Prometheus/JSON)")
    print("   3. View dashboard at http://localhost:3000")
    print("\n📁 Data locations:")
    print(f"   - Processed data: data/processed/hdfs_data/")
    print(f"   - Models: data/processed/hdfs_models/")
    print(f"   - Streaming: data/streaming/")
    print("="*70 + "\n")

if __name__ == "__main__":
    main()
