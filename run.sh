#!/bin/bash
# Mini Netflix - Linux/Mac Launcher
# This script sets up the environment and runs the pipeline

echo ""
echo "==============================================================================="
echo ""
echo "  🎬 MINI NETFLIX - SPARK RECOMMENDATION SYSTEM"
echo ""
echo "  Powered by Apache Spark | Collaborative Filtering with ALS"
echo "  Real-time Streaming | Grafana Dashboard"
echo ""
echo "==============================================================================="
echo ""

# Check Python
if ! command -v python3 &> /dev/null; then
    echo "ERROR: Python 3 is not installed"
    exit 1
fi

echo "[1/5] Checking Python installation..."
python3 --version
echo ""

# Update pip
echo "[2/5] Updating pip..."
python3 -m pip install --quiet --upgrade pip
echo ""

# Install requirements
echo "[3/5] Installing dependencies..."
python3 -m pip install --quiet -r requirements.txt
echo ""

# Check PySpark
echo "[4/5] Verifying PySpark installation..."
python3 -c "import pyspark; print('PySpark version:', pyspark.__version__)" 2>/dev/null
if [ $? -ne 0 ]; then
    echo "Installing PySpark..."
    python3 -m pip install --quiet pyspark
fi
echo ""

# Run pipeline
echo "[5/5] Launching Mini Netflix Pipeline..."
echo ""
python3 run_pipeline.py
