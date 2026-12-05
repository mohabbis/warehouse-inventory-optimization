#!/bin/bash
# AI assistance: OpenAI ChatGPT (GPT-6.2), December 5, 2026.
# I used AI to help draft the preliminary SLURM workload testing script.

#SBATCH --job-name=inventory-pilot
#SBATCH --account=compfor203f26s001_class
#SBATCH --partition=standard
#SBATCH --nodes=1
#SBATCH --ntasks=1
#SBATCH --cpus-per-task=1
#SBATCH --mem=2G
#SBATCH --time=00:10:00
#SBATCH --output=results/pilot-%j.out
#SBATCH --error=results/pilot-%j.err

set -e

cd "$SLURM_SUBMIT_DIR"

WORKERS=$SLURM_CPUS_PER_TASK

echo "Job ID: $SLURM_JOB_ID"
echo "Compute node: $(hostname)"
echo "Allocated CPUs: $SLURM_CPUS_PER_TASK"
echo "Git commit: $(git rev-parse --short HEAD)"

python3 --version
lscpu

for SCENARIOS in "$@"
do
    echo ""
    echo "Workers: $WORKERS"
    echo "Demand scenarios: $SCENARIOS"

    python3 inventory.py "$WORKERS" "$SCENARIOS"
done