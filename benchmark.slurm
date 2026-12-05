#!/bin/bash
# AI assistance: OpenAI ChatGPT (GPT-6.2), December 5, 2026.
# I used AI to help draft the SLURM script for reproducible official performance benchmarking.

#SBATCH --job-name=inventory-benchmark
#SBATCH --account=compfor203f26s001_class
#SBATCH --partition=standard
#SBATCH --nodes=1
#SBATCH --ntasks=1
#SBATCH --cpus-per-task=1
#SBATCH --mem=2G
#SBATCH --time=00:05:00
#SBATCH --output=results/official/%x-%j.out
#SBATCH --error=results/official/%x-%j.err

set -e

cd "$SLURM_SUBMIT_DIR"

WORKERS=$SLURM_CPUS_PER_TASK
SCENARIOS=500
REPETITION=$1

echo "Official Warehouse Inventory Benchmark"
echo "Job ID: $SLURM_JOB_ID"
echo "Compute node: $(hostname)"
echo "Allocated CPUs: $WORKERS"
echo "Repetition: $REPETITION"
echo "Demand scenarios: $SCENARIOS"
echo "Git commit: $(git rev-parse HEAD)"
echo "Start time: $(date -Is)"

python3 --version
lscpu | grep -E '^Model name:'

echo ""
python3 inventory.py "$WORKERS" "$SCENARIOS"

echo ""
echo "End time: $(date -Is)"
echo "Benchmark completed successfully."
