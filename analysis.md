# Performance Analysis: Parallel Warehouse Inventory Optimization

## 1. Project Overview

The objective of this project is to determine which inventory replenishment policy minimizes the average annual operating cost of a warehouse experiencing variable customer demand. The model evaluates two decision variables: the reorder point (R), which determines when inventory should be replenished, and the order quantity (Q), which determines how many units should be purchased.

The simulation begins with 150 units of inventory and assumes daily customer demand between 10 and 50 units, a supplier delivery lead time of three days, and the following operating costs:

- Holding cost: $0.25 per unit of remaining inventory per day.
- Ordering cost: $50 per replenishment order.
- Stockout cost: $10 per unit of unmet demand.

Each simulated day includes receiving scheduled deliveries, fulfilling customer demand, calculating operating costs, and determining whether a replenishment order should be placed. Unfulfilled demand is treated as lost sales rather than backorders.

The program evaluates reorder points ranging from 20 to 200 units and order quantities ranging from 40 to 300 units, both in increments of 10. This produces 513 possible inventory policies. Each policy is evaluated against the same demand scenarios, and the policy with the lowest average total cost is selected.

Individual policy evaluations are independent, making them suitable for parallel execution. I parallelized the policy evaluation process using Python's `multiprocessing.Pool.starmap()` with a fixed chunk size of four. Each worker evaluates assigned inventory policies across all demand scenarios. Individual simulation days remain sequential because inventory levels depend on the preceding day's transactions.

## 2. Experimental Methodology

### Preliminary Workload Selection

Before conducting the official benchmarks, I performed preliminary experiments on Great Lakes to identify a workload large enough to produce meaningful performance measurements.

| Demand Scenarios | Serial Runtime (seconds) |
|---:|---:|
| 500 | 47.530808 |
| 1,000 | 94.507927 |
| 2,000 | 193.044490 |

I selected 500 demand scenarios because the serial runtime fell within my target range of approximately 30 to 60 seconds. A preliminary 16-CPU execution also completed successfully in approximately 3.506 seconds.

These preliminary measurements were excluded from the official performance calculations.

### Official Experimental Configuration

All official benchmarks used the following configuration:

| Parameter | Value |
|---|---|
| Computing environment | University of Michigan Great Lakes HPC |
| Processor | Intel Xeon Gold 6154 |
| Python version | 3.6.8 |
| SLURM partition | standard |
| Compute nodes per job | 1 |
| Requested memory per job | 2 GB |
| CPU configurations | 1, 2, 4, 8, 16 |
| Repetitions per configuration | 3 |
| Demand scenarios | 500 |
| Inventory policies | 513 |
| Days per scenario | 365 |
| Random seed | 42 |
| Multiprocessing chunk size | 4 |

Each benchmark evaluated 256,500 inventory simulations, equivalent to 93,622,500 simulated inventory days.

I submitted 15 independent SLURM batch jobs. Jobs were executed sequentially using SLURM dependencies to prevent my benchmark executions from competing with one another.

The workload, computational implementation, random seed, and multiprocessing chunk size remained fixed across all configurations. The single-CPU configuration executed the serial implementation without creating a multiprocessing pool.

### Timing Methodology

The program uses Python's `time.perf_counter()` to measure wall-clock execution time across four timing categories:

- Preparation time: generating demand scenarios and inventory policies.
- Policy evaluation time: evaluating all inventory policies and collecting their results.
- Policy selection time: identifying the minimum-cost inventory policy.
- Total runtime: the complete timed computational process.

For parallel executions, policy evaluation time includes task preparation, worker initialization, task distribution, result collection, and worker shutdown. Terminal printing is excluded from the internal runtime measurements.

I used SLURM's `sacct` and `seff` commands to collect independent accounting records. Mean Python runtimes and SLURM elapsed times differed by less than one second across all five configurations. These differences are consistent with SLURM's whole-second reporting resolution and additional batch execution overhead.

All performance calculations use the more precise internal Python runtime measurements.

## 3. Correctness Verification

I developed 13 correctness tests to verify the inventory simulation and parallel implementation. The original 11 tests cover inventory calculations, sufficient and insufficient inventory, delivery timing, outstanding orders, reorder boundaries, demand generation, policy generation, and average policy costs.

The additional two tests compare serial execution against parallel execution using two and four workers. Each equivalence test evaluates all 513 inventory policies using 10 demand scenarios per policy.

These tests verify that:

- Both implementations evaluate the same workload.
- All 513 policy results are returned in the expected order.
- Corresponding inventory policies have equivalent average costs.
- Both implementations identify the same minimum-cost policy.

Floating-point costs are compared using `math.isclose()` with a relative tolerance of `1e-9` and an absolute tolerance of `1e-8`.

All 13 tests passed locally and on Great Lakes. The Great Lakes correctness testing job, 363087, completed with an exit code of 0.

All 15 official benchmark executions also completed successfully and produced the following identical reported results:

| Optimal Policy Parameter | Result |
|---|---:|
| Reorder point | 100 units |
| Order quantity | 120 units |
| Average annual inventory cost | $12,238.25 |

The equivalence tests establish agreement across all individual policy results for the reduced testing workload. The official benchmark outputs establish agreement in the reported optimal policy and average cost for the full experimental workload.

## 4. Performance Results

The following results were calculated from the 15 official benchmark executions using `analyze_results.py`.

| CPUs | Mean Runtime (s) | Sample Standard Deviation (s) | Measured Speedup | Parallel Efficiency |
|---:|---:|---:|---:|---:|
| 1 | 47.685007 | 0.651696 | 1.0000x | 100.00% |
| 2 | 24.084671 | 0.118522 | 1.9799x | 98.99% |
| 4 | 12.043547 | 0.059832 | 3.9594x | 98.98% |
| 8 | 6.340640 | 0.060759 | 7.5205x | 94.01% |
| 16 | 3.506777 | 0.006670 | 13.5980x | 84.99% |

Measured speedup was calculated by dividing the mean serial runtime by the mean runtime at each CPU configuration:

$$
S(N)=\frac{\overline{T}_1}{\overline{T}_N}
$$

Parallel efficiency was calculated by dividing measured speedup by the number of allocated CPUs:

$$
E(N)=\frac{S(N)}{N}\times100\%
$$

The program demonstrates nearly linear scaling through four CPUs, maintaining approximately 99% parallel efficiency. At eight and sixteen CPUs, speedup continues to increase, but efficiency declines as additional CPUs provide diminishing returns.

The sixteen-CPU configuration achieves the lowest mean runtime of 3.506777 seconds, compared with 47.685007 seconds for serial execution. This represents a speedup of approximately 13.60x and a runtime reduction of 92.65%.

The relatively small sample standard deviations indicate consistent performance across the three repetitions of each configuration, although additional repetitions would provide stronger statistical evidence.

### Speedup Visualization

![Measured speedup, ideal linear speedup, and Amdahl's Law predicted speedup](results/speedup.svg)

The visualization shows that measured speedup closely follows ideal linear speedup at lower CPU counts but increasingly diverges from both ideal scaling and Amdahl's Law predictions at higher CPU counts.

The complete calculated results are available in [benchmark_summary.csv](results/benchmark_summary.csv).

## 5. CPU-Bound versus Memory-Bound Analysis

The SLURM accounting and efficiency records provide additional evidence about the computational characteristics of the program.

| CPUs | Mean SLURM Elapsed Time (s) | Mean Total CPU Time (s) | Mean SLURM CPU Efficiency | Mean Reported Memory Usage (MB) |
|---:|---:|---:|---:|---:|
| 1 | 48.000 | 47.565 | 99.32% | 8.28 |
| 2 | 24.333 | 47.717 | 98.67% | 18.76 |
| 4 | 12.333 | 47.142 | 95.41% | 26.84 |
| 8 | 7.000 | 47.572 | 85.12% | 42.90 |
| 16 | 4.000 | 48.953 | 76.56% | 75.58 |

The evidence suggests that the program is primarily CPU-bound over the tested range.

First, the serial implementation achieved approximately 99% reported CPU utilization. Second, increasing the number of CPUs substantially reduced execution time, with nearly linear speedup through four CPUs. Third, total CPU time remained approximately constant at 47 to 49 CPU-seconds across all configurations. This indicates that the computational work was distributed across additional processors rather than substantially reduced.

The implementation also consists primarily of repeated Python loops, arithmetic operations, conditional statements, and inventory updates rather than large-scale data transfers or disk operations.

Reported memory usage increased with the number of worker processes, which is consistent with multiprocessing requiring additional process memory and copies of computational data. However, the highest reported memory usage was only 76.02 MB, approximately 3.71% of the requested 2 GB allocation.

This indicates that memory capacity was not a significant constraint during the experiments. However, low memory usage does not rule out memory bandwidth limitations, memory latency, or cache contention. High CPU utilization also does not independently prove that processors are limited exclusively by computational throughput.

A definitive distinction between CPU execution limitations and memory bandwidth limitations would require additional hardware profiling, including measurements of cache misses and memory bandwidth.

SLURM CPU efficiency should also be distinguished from parallel efficiency. SLURM CPU efficiency measures reported CPU time relative to allocated CPU wall-time, while parallel efficiency measures application speedup relative to the number of CPUs.

At sixteen CPUs, the program achieved 84.99% parallel efficiency but 76.56% reported SLURM CPU efficiency. These values differ because they use different measurement definitions and because SLURM accounting includes batch execution overhead and coarser timing resolution.

The original resource measurements are preserved in [accounting.txt](results/official/accounting.txt) and [efficiency.txt](results/official/efficiency.txt).

## 6. Amdahl's Law

Amdahl's Law estimates the maximum speedup achievable when only a portion of a program can be parallelized.

$$
S(N)=\frac{1}{(1-P)+\frac{P}{N}}
$$

Where:

- $S(N)$ is the predicted speedup using $N$ CPUs.
- $P$ is the parallelizable fraction of the program.
- $1-P$ is the remaining serial fraction.

### Estimating the Parallelizable Fraction

I estimated the parallelizable fraction independently using the measured section timings from the three official serial executions, rather than fitting the fraction to the observed parallel speedups.

| Serial Execution Section | Mean Runtime (seconds) |
|---|---:|
| Preparation | 0.173533 |
| Policy evaluation | 47.511419 |
| Policy selection | 0.00005433 |
| Total runtime | 47.685007 |

Policy evaluation is the parallelizable section, while preparation and final policy selection remain serial.

The parallelizable fraction is:

$$
P=\frac{T_{\text{evaluation}}}{T_{\text{total}}}
$$

$$
P=\frac{47.511419}{47.68500733}
$$

$$
P=0.996359687
$$

Therefore, approximately 99.636% of the original serial runtime is associated with parallelizable policy evaluation.

The remaining serial fraction is:

$$
1-P=1-0.996359687
$$

$$
1-P=0.003640313
$$

Approximately 0.364% of the original runtime remains serial, including the negligible timing overhead between measured sections.

### Predicted versus Measured Speedup

Substituting the estimated parallelizable fraction into Amdahl's Law gives:

$$
S(N)=\frac{1}{0.003640313+\frac{0.996359687}{N}}
$$

For sixteen CPUs:

$$
S(16)=\frac{1}{0.003640313+\frac{0.996359687}{16}}
$$

$$
S(16)\approx15.1716
$$

The predicted and measured speedups are compared below.

| CPUs | Measured Speedup | Ideal Linear Speedup | Amdahl's Predicted Speedup |
|---:|---:|---:|---:|
| 1 | 1.0000x | 1.0000x | 1.0000x |
| 2 | 1.9799x | 2.0000x | 1.9927x |
| 4 | 3.9594x | 4.0000x | 3.9568x |
| 8 | 7.5205x | 8.0000x | 7.8012x |
| 16 | 13.5980x | 16.0000x | 15.1716x |

Measured speedup closely matches Amdahl's predictions at lower CPU counts. At four CPUs, measured speedup slightly exceeds the predicted value, which may be explained by normal runtime variability and differences between compute nodes.

At sixteen CPUs, measured speedup is approximately 10.37% below Amdahl's prediction.

The predicted runtime at sixteen CPUs is approximately 3.143 seconds, compared with the measured mean runtime of 3.507 seconds.

Amdahl's Law assumes that the parallelizable portion scales perfectly and that no additional overhead is introduced. The actual multiprocessing implementation requires worker initialization, serialization of task arguments, interprocess communication, task scheduling, result collection, and worker shutdown.

These factors provide plausible explanations for the difference between predicted and measured performance. However, their individual contributions were not separately measured.

### Theoretical Maximum Speedup

As the number of CPUs approaches infinity, the parallelizable portion of the runtime approaches zero under Amdahl's assumptions.

$$
S_{\max}=\lim_{N\to\infty}S(N)=\frac{1}{1-P}
$$

Substituting the measured serial fraction:

$$
S_{\max}=\frac{1}{0.003640313}
$$

$$
S_{\max}\approx274.70
$$

The theoretical maximum speedup is approximately 274.70x.

This value represents a mathematical limit under idealized assumptions, not a realistic performance forecast for the existing implementation.

The program has only 513 independent inventory policy tasks, distributed in 129 chunks with a fixed chunk size of four. Consequently, the available task-level parallelism is finite, and increasing the worker count indefinitely would eventually leave additional workers without useful computational work.

Multiprocessing overhead, memory contention, and scheduling costs would further restrict practical speedup. Therefore, the theoretical limit substantially exceeds what this implementation could reasonably achieve.

## 7. Limitations and Conclusion

Several limitations should be considered when interpreting the experimental results.

Although every benchmark used the same processor model and Python version, the jobs executed on different physical compute nodes. Differences in processor frequency, cache behavior, resource placement, and other users' activity could influence runtime measurements.

Sequential SLURM dependencies prevented my own benchmark jobs from competing with one another, but did not guarantee exclusive access to the compute nodes.

The fixed multiprocessing chunk size also creates finite task granularity. Individual policies may require different amounts of computation, potentially causing load imbalance when some workers finish earlier than others.

The observed decrease in parallel efficiency at higher CPU counts is consistent with multiprocessing overhead, serial execution requirements, and potential resource contention. However, the experiment did not individually profile serialization costs, scheduling delays, memory bandwidth, or worker idle time. These remain plausible explanations rather than independently verified bottlenecks.

Finally, only three repetitions were conducted per CPU configuration. Although the measured runtimes were relatively consistent, additional repetitions and stronger hardware controls could improve the reliability of future experiments.

Overall, parallelization substantially improved the computational performance of the warehouse inventory optimization program without changing its reported optimal inventory policy.

Increasing the CPU count from one to sixteen reduced mean runtime from 47.685007 seconds to 3.506777 seconds, achieving a 13.598x speedup, 84.99% parallel efficiency, and a 92.65% reduction in execution time.

The results demonstrate that independent inventory policy evaluations are well suited for multiprocessing. The program achieves nearly linear scaling at lower CPU counts, while the declining efficiency at higher CPU counts illustrates the practical limitations of parallel execution and the distinction between theoretical and measured speedup.