#!/bin/bash
# AI assistance: OpenAI ChatGPT (GPT-6.2), December 5, 2026.
# I used AI to help draft the SLURM correctness testing script.

#SBATCH --job-name=inventory-test
#SBATCH --account=compfor203f26s001_class
#SBATCH --partition=standard
#SBATCH --nodes=1
#SBATCH --ntasks=1
#SBATCH --cpus-per-task=4
#SBATCH --mem=2G
#SBATCH --time=00:05:00
#SBATCH --output=results/test-%j.out
#SBATCH --error=results/test-%j.err

set -e

cd "$SLURM_SUBMIT_DIR"

echo "Job ID: $SLURM_JOB_ID"
echo "Compute node: $(hostname)"
echo "Allocated CPUs: $SLURM_CPUS_PER_TASK"
echo "Git commit: $(git rev-parse --short HEAD)"

python3 --version
python3 test_inventory.py