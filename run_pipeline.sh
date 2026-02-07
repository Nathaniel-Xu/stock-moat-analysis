#!/bin/bash

# Activate venv
source .venv/bin/activate

echo "==========================================="
echo "   Starting Moat Analysis Pipeline"
echo "==========================================="

# 1. Run Independent Analyses
echo "[1/5] Running Independent Analysis: Llama 3.3 (Junior Analyst)..."
# python stock_analysis.py llama3.3
echo "Skipping... (Already completed)"

echo "[2/5] Running Independent Analysis: GPT-OSS-120B (Senior Analyst)..."
# Check if result already exists to save time? 
# For now, let's assume we want to re-run or just rely on existing file if safe.
# Actually, the python script overwrites. 
# But if we already have the 120B run, we might want to skip it?
# Let's run it if the file doesn't exist, or just assume user wants a full run.
# For this script, let's run it.
# NOTE: User might want to comment this out if they already have 120B results.
# python stock_analysis.py gpt-oss:120b
echo "Skipping... (Already completed)"

# 2. Committee Review
echo "[3/5] Convening Committee (Peer Review & Synthesis)..."
.venv/bin/python committee_analysis.py

# 3. Post-Processing
echo "[4/5] Repairing Output Formats..."
.venv/bin/python repair_consensus.py

# 4. Visualization
echo "[5/5] Generating Dashboard..."
.venv/bin/python generate_dashboard.py moat_analysis_consensus.csv

echo "==========================================="
echo "   Pipeline Complete."
echo "   Dashboard: moat_dashboard.html"
echo "==========================================="
