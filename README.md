# Parallel Warehouse Inventory Optimization

## Project Overview

This project investigates how parallel computing can improve the performance of warehouse inventory optimization under variable customer demand.

The program evaluates 513 inventory policies across 500 demand scenarios, each consisting of 365 simulated days. The objective was to identify the reorder point and order quantity that minimized average annual inventory costs.

I used Python's multiprocessing library to parallelize independent inventory policy evaluations and compared performance across 1, 2, 4, 8, and 16 CPUs on Great Lakes.

## Repository Structure

| File | Purpose |
|---|---|
| `inventory.py` | Serial and parallel inventory optimization |
| `test_inventory.py` | Correctness and equivalence tests |
| `test.slurm` | Great Lakes correctness testing |
| `pilot.slurm` | Preliminary workload experiments |
| `benchmark.slurm` | Official performance benchmarks |
| `analyze_results.py` | Performance statistics and Amdahl's Law |
| `plot_results.py` | Speedup visualization |
| `analysis.md` | Written performance analysis |
| `results/` | Experimental results and logs |

## Running the Project

The project uses Python 3 and requires no external packages. I used Python 3.6.8 on Great Lakes.

Clone the repository:

```bash
git clone https://github.com/mohabbis/warehouse-inventory-optimization.git
cd warehouse-inventory-optimization
```

The program accepts two arguments: the number of workers and the number of demand scenarios. The default values are one worker and 100 scenarios.

Serial execution:

```bash
python3 inventory.py 1 500
```

Parallel execution using four workers:

```bash
python3 inventory.py 4 500
```

Run the correctness tests:

```bash
python3 test_inventory.py
```

All 13 tests passed locally and on Great Lakes.

## Reproducing the Great Lakes Experiments

I used the `standard` partition and the `compfor203f26s001_class` SLURM account. Each official benchmark used 500 demand scenarios, a random seed of 42, and a fixed multiprocessing chunk size of four.

To reproduce the experiments without overwriting the original results, create a separate checkout of the benchmark execution commit on Great Lakes:

```bash
git clone https://github.com/mohabbis/warehouse-inventory-optimization.git warehouse-reproduction
cd warehouse-reproduction
git checkout --detach db25e6f
mkdir -p results/official
```

Use an authorized SLURM account if the original course account is unavailable.

### Preliminary Experiments

```bash
sbatch test.slurm
sbatch pilot.slurm 500 1000 2000
sbatch --cpus-per-task=16 --mem=8G pilot.slurm 500
```

Run each job separately after the previous job completes.

I selected 500 demand scenarios based on the preliminary serial runtime of approximately 47.53 seconds.

### Official Benchmarks

I conducted three repetitions for each of the five CPU configurations, resulting in 15 official benchmark jobs. Each job requested 2 GB of memory.

The following Bash commands reproduce the benchmarks sequentially:

```bash
(
    set -e

    if [ -n "$(ls -A results/official)" ]; then
        echo "Use a fresh results directory."
        exit 1
    fi

    echo "CPUs Repetition JobID" > results/official/job_ids.txt
    PREVIOUS_JOB=""

    for REP in 1 2 3; do
        for CPUS in 1 2 4 8 16; do
            DEPENDENCY=()

            if [ -n "$PREVIOUS_JOB" ]; then
                DEPENDENCY=(--dependency="afterany:$PREVIOUS_JOB")
            fi

            JOB_ID=$(sbatch --parsable "${DEPENDENCY[@]}" \
                --job-name="benchmark-c${CPUS}-r${REP}" \
                --cpus-per-task="$CPUS" benchmark.slurm "$REP")

            JOB_ID=${JOB_ID%%;*}
            echo "$CPUS $REP $JOB_ID" >> results/official/job_ids.txt
            PREVIOUS_JOB=$JOB_ID
        done
    done
)
```

If using a different SLURM account, supply `--account=YOUR_ACCOUNT` in each `sbatch` command.

After all jobs completed, I collected the accounting and efficiency records using:

```bash
JOB_IDS=$(awk 'NR > 1 {print $3}' results/official/job_ids.txt | paste -sd, -)

sacct -j "$JOB_IDS" --format=JobID%20,JobName%30,Partition,State,ExitCode,AllocCPUS,Elapsed,ElapsedRaw,TotalCPU,CPUTime,ReqMem,MaxRSS,NodeList%25 > results/official/accounting.txt

for JOB_ID in $(awk 'NR > 1 {print $3}' results/official/job_ids.txt); do
    seff "$JOB_ID"
    echo ""
done > results/official/efficiency.txt
```

The original benchmark logs and accounting records are available in [results/official](results/official/).

## Performance Analysis

The original experimental results are included in the repository. From the latest version of the repository, regenerate the performance statistics and visualization using:

```bash
python3 analyze_results.py
python3 plot_results.py
```

These scripts generate:

- `results/benchmark_summary.csv`
- `results/speedup.svg`

To analyze newly reproduced experiments, transfer their official results into a separate clone of the latest repository, replacing only that clone's official results directory. The analysis script expects the original experimental configuration and log formats.

## Results

All 15 official benchmark executions returned the same optimal policy:

- Reorder point: 100 units
- Order quantity: 120 units
- Average annual cost: $12,238.25

| CPUs | Mean Runtime (s) | Standard Deviation (s) | Speedup | Efficiency |
|---:|---:|---:|---:|---:|
| 1 | 47.685 | 0.651696 | 1.000x | 100.00% |
| 2 | 24.085 | 0.118522 | 1.980x | 98.99% |
| 4 | 12.044 | 0.059832 | 3.959x | 98.98% |
| 8 | 6.341 | 0.060759 | 7.521x | 94.01% |
| 16 | 3.507 | 0.006670 | 13.598x | 84.99% |

Using 16 CPUs resulted in a 13.598x speedup and reduced mean execution time by approximately 92.65%.

![Parallel speedup comparison](results/speedup.svg)

The complete performance analysis, including CPU and memory utilization, Amdahl's Law, and experimental limitations, is available in [analysis.md](analysis.md).

## AI Usage and Disclosure

I used OpenAI ChatGPT (GPT-6.2) on December 5, 2026, to assist with the development, testing, analysis, and documentation of this project.

### AI-Generated Material

- Inventory simulation, demand generation, and policy evaluation functions.
- Serial and parallel implementations and performance timing.
- Correctness and serial-parallel equivalence tests.
- SLURM scripts and benchmark submission commands.
- Performance analysis and Amdahl's Law calculations.
- SVG visualization script.
- Initial drafts of the written analysis and README.

I selected the computational problem, approved the model assumptions and experimental parameters, and chose the final workload based on preliminary experiments.

I verified the implementation by:

- Reviewing the generated code and its computational logic.
- Testing inventory calculations, demand generation, and policy evaluation.
- Running all 13 correctness tests locally and on Great Lakes.
- Comparing serial and parallel results.
- Submitting all 15 official benchmark jobs and collecting their results.
- Independently checking performance statistics and Amdahl's Law calculations.
- Generating and inspecting the speedup visualization.

