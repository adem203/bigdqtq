"""
Setup and Quick Start Script
- Installs dependencies
- Verifies environment
- Launches the pipeline
"""

import sys
import subprocess
from pathlib import Path

def install_requirements():
    """Install Python dependencies"""
    print("📦 Installing dependencies...")
    
    requirements_file = Path(__file__).parent / "requirements.txt"
    
    try:
        subprocess.run(
            [sys.executable, "-m", "pip", "install", "-q", "-r", str(requirements_file)],
            check=True
        )
        print("✅ Dependencies installed")
        return True
    except Exception as e:
        print(f"❌ Failed to install dependencies: {e}")
        return False

def verify_spark():
    """Verify Spark installation"""
    print("🔍 Verifying Spark installation...")
    
    try:
        import pyspark
        print(f"✅ PySpark {pyspark.__version__} is installed")
        return True
    except ImportError:
        print("⚠️  PySpark not found. Installing...")
        try:
            subprocess.run(
                [sys.executable, "-m", "pip", "install", "-q", "pyspark"],
                check=True
            )
            print("✅ PySpark installed")
            return True
        except Exception as e:
            print(f"❌ Failed to install PySpark: {e}")
            return False

def create_directories():
    """Create necessary directories"""
    print("📁 Creating project directories...")
    
    project_root = Path(__file__).parent
    dirs = [
        project_root / "data" / "raw",
        project_root / "data" / "processed",
        project_root / "data" / "streaming",
        project_root / "logs"
    ]
    
    for dir_path in dirs:
        dir_path.mkdir(parents=True, exist_ok=True)
    
    print("✅ Directories created")

def main():
    """Main setup"""
    print("\n" + "="*70)
    print("🎬 MINI NETFLIX - SETUP & LAUNCH")
    print("="*70 + "\n")
    
    # Step 1: Install dependencies
    if not install_requirements():
        print("⚠️  Some dependencies may not have installed correctly")
    
    # Step 2: Verify Spark
    if not verify_spark():
        print("❌ Cannot proceed without Spark")
        return False
    
    # Step 3: Create directories
    create_directories()
    
    # Step 4: Launch pipeline
    print("\n" + "="*70)
    print("🚀 LAUNCHING PIPELINE")
    print("="*70 + "\n")
    
    pipeline_script = Path(__file__).parent / "run_pipeline.py"
    
    try:
        subprocess.run([sys.executable, str(pipeline_script)], check=False)
    except KeyboardInterrupt:
        print("\n⏹️  Pipeline interrupted by user")
    except Exception as e:
        print(f"❌ Error running pipeline: {e}")

if __name__ == "__main__":
    main()
