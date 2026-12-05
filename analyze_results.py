# AI assistance: OpenAI ChatGPT (GPT-6.2), December 5, 2026.
# I used AI to help draft the performance results extraction and analysis functions.
# I independently reviewed the code, verified the calculations, and validated the generated CSV against the official benchmark results.

import csv
import statistics
from pathlib import Path


RESULTS_DIR = Path(__file__).resolve().parent / "results" / "official"
CPU_COUNTS = [1, 2, 4, 8, 16]
REPETITIONS = [1, 2, 3]


def read_job_manifest():
    """Read and validate the official benchmark job manifest."""
    jobs = []

    with open(RESULTS_DIR / "job_ids.txt") as file:
        lines = file.readlines()

    for line in lines[1:]:
        if line.strip():
            cpus, repetition, job_id = line.split()

            jobs.append({
                "cpus": int(cpus),
                "repetition": int(repetition),
                "job_id": job_id
            })

    expected = set()

    for cpus in CPU_COUNTS:
        for repetition in REPETITIONS:
            expected.add((cpus, repetition))

    actual = set()
    job_ids = set()

    for job in jobs:
        actual.add((job["cpus"], job["repetition"]))
        job_ids.add(job["job_id"])

    if len(jobs) != 15 or actual != expected or len(job_ids) != 15:
        raise ValueError("The manifest must contain 15 unique benchmark jobs.")

    return jobs


def read_benchmark_output(job):
    """Extract and validate one official benchmark output file."""
    cpus = job["cpus"]
    repetition = job["repetition"]
    job_id = job["job_id"]

    filename = f"benchmark-c{cpus}-r{repetition}-{job_id}.out"
    path = RESULTS_DIR / filename

    content = path.read_text()
    values = {}
    python_version = None

    if "Benchmark completed successfully." not in content:
        raise ValueError(f"Missing success message in {filename}")

    for line in content.splitlines():
        if line.startswith("Python "):
            python_version = line.strip()

        if ":" in line:
            key, value = line.split(":", 1)
            values[key.strip()] = value.strip()

    # Verify job metadata.
    if values["Job ID"] != job_id:
        raise ValueError(f"Incorrect job ID in {filename}")

    if int(values["Allocated CPUs"]) != cpus:
        raise ValueError(f"Incorrect CPU allocation in {filename}")

    if int(values["CPU cores requested"]) != cpus:
        raise ValueError(f"Incorrect worker count in {filename}")

    if int(values["Repetition"]) != repetition:
        raise ValueError(f"Incorrect repetition in {filename}")

    # Verify the fixed experimental workload.
    if int(values["Demand scenarios"]) != 500:
        raise ValueError(f"Incorrect scenario count in {filename}")

    if int(values["Inventory policies"]) != 513:
        raise ValueError(f"Incorrect policy count in {filename}")

    if int(values["Total simulations"]) != 256500:
        raise ValueError(f"Incorrect simulation count in {filename}")

    # Verify the optimal inventory policy.
    if int(values["Reorder point"]) != 100:
        raise ValueError(f"Incorrect reorder point in {filename}")

    if int(values["Order quantity"]) != 120:
        raise ValueError(f"Incorrect order quantity in {filename}")

    average_cost = float(values["Average total cost"].replace("$", ""))

    if average_cost != 12238.25:
        raise ValueError(f"Incorrect average cost in {filename}")

    # Verify the recorded software and hardware environment.
    if python_version != "Python 3.6.8":
        raise ValueError(f"Unexpected Python version in {filename}")

    if "Xeon(R) Gold 6154" not in values["Model name"]:
        raise ValueError(f"Unexpected processor model in {filename}")

    if cpus == 1:
        expected_mode = "Warehouse Inventory Optimization - Serial"
    else:
        expected_mode = "Warehouse Inventory Optimization - Parallel"

    if expected_mode not in content:
        raise ValueError(f"Incorrect execution mode in {filename}")

    # Extract Python's measured section timings.
    preparation = float(values["Preparation time"].split()[0])
    evaluation = float(values["Policy evaluation time"].split()[0])
    selection = float(values["Policy selection time"].split()[0])
    total = float(values["Total runtime"].split()[0])

    if preparation < 0 or evaluation <= 0 or selection < 0 or total <= 0:
        raise ValueError(f"Invalid timing measurement in {filename}")

    section_total = preparation + evaluation + selection

    if abs(total - section_total) > 0.001:
        raise ValueError(f"Inconsistent section timings in {filename}")

    return {
        "cpus": cpus,
        "repetition": repetition,
        "job_id": job_id,
        "node": values["Compute node"],
        "processor": values["Model name"],
        "python_version": python_version,
        "git_commit": values["Git commit"],
        "preparation_time": preparation,
        "evaluation_time": evaluation,
        "selection_time": selection,
        "total_time": total
    }


def slurm_time_to_seconds(value):
    """Convert a SLURM time value into seconds."""
    days = 0

    if "-" in value:
        day_part, value = value.split("-", 1)
        days = int(day_part)

    parts = value.split(":")
    seconds = days * 86400

    for i in range(len(parts)):
        seconds += float(parts[i]) * 60 ** (len(parts) - i - 1)

    return seconds


def read_accounting():
    """Extract allocation-level SLURM accounting records."""
    accounting = {}

    with open(RESULTS_DIR / "accounting.txt") as file:
        for line in file:
            parts = line.split()

            if not parts or not parts[0].isdigit():
                continue

            job_id = parts[0]

            if job_id in accounting:
                raise ValueError(f"Duplicate accounting record: {job_id}")

            accounting[job_id] = {
                "job_name": parts[1],
                "partition": parts[2],
                "state": parts[3],
                "exit_code": parts[4],
                "allocated_cpus": int(parts[5]),
                "elapsed_seconds": int(parts[7]),
                "total_cpu_seconds": slurm_time_to_seconds(parts[8]),
                "allocated_cpu_seconds": slurm_time_to_seconds(parts[9]),
                "requested_memory": parts[10],
                "node": parts[-1]
            }

    return accounting


def read_efficiency():
    """Extract CPU efficiency and reported memory usage from seff."""
    efficiency = {}
    job_id = None

    with open(RESULTS_DIR / "efficiency.txt") as file:
        for line in file:
            line = line.strip()

            if line.startswith("Job ID:"):
                job_id = line.split(":", 1)[1].strip()

                if job_id in efficiency:
                    raise ValueError(f"Duplicate efficiency record: {job_id}")

                efficiency[job_id] = {}

            elif line.startswith("CPU Efficiency:"):
                value = line.split(":", 1)[1].strip()
                efficiency[job_id]["cpu_efficiency"] = float(
                    value.split("%")[0]
                )

            elif line.startswith("Memory Utilized:"):
                value = line.split(":", 1)[1].strip()
                amount, unit = value.split()

                if unit != "MB":
                    raise ValueError(f"Unexpected memory unit: {unit}")

                efficiency[job_id]["memory_mb"] = float(amount)

    return efficiency


def load_results():
    """Load and cross-check all 15 official benchmark records."""
    jobs = read_job_manifest()
    accounting = read_accounting()
    efficiency = read_efficiency()

    expected_ids = set(job["job_id"] for job in jobs)

    if set(accounting) != expected_ids:
        raise ValueError("Accounting records do not match the manifest.")

    if set(efficiency) != expected_ids:
        raise ValueError("Efficiency records do not match the manifest.")

    output_files = list(RESULTS_DIR.glob("benchmark-*.out"))

    if len(output_files) != 15:
        raise ValueError("Expected exactly 15 official output files.")

    results = []

    for job in jobs:
        result = read_benchmark_output(job)
        job_id = result["job_id"]

        account = accounting[job_id]
        resources = efficiency[job_id]

        if account["state"] != "COMPLETED":
            raise ValueError(f"Job {job_id} did not complete.")

        if account["exit_code"] != "0:0":
            raise ValueError(f"Job {job_id} has a nonzero exit code.")

        if account["allocated_cpus"] != result["cpus"]:
            raise ValueError(f"CPU allocation mismatch for job {job_id}")

        if account["partition"] != "standard":
            raise ValueError(f"Unexpected partition for job {job_id}")

        if account["requested_memory"] != "2G":
            raise ValueError(f"Unexpected memory request for job {job_id}")

        if result["node"].split(".")[0] != account["node"]:
            raise ValueError(f"Compute node mismatch for job {job_id}")

        expected_name = f"benchmark-c{result['cpus']}-r{result['repetition']}"

        if account["job_name"] != expected_name:
            raise ValueError(f"Job name mismatch for job {job_id}")

        result["elapsed_seconds"] = account["elapsed_seconds"]
        result["total_cpu_seconds"] = account["total_cpu_seconds"]
        result["allocated_cpu_seconds"] = account["allocated_cpu_seconds"]
        result["cpu_efficiency"] = resources["cpu_efficiency"]
        result["memory_mb"] = resources["memory_mb"]

        # A small difference is expected because SLURM reports
        # whole-second elapsed times and includes job overhead.
        result["elapsed_difference"] = (
            result["elapsed_seconds"] - result["total_time"]
        )

        if abs(result["elapsed_difference"]) > 2:
            print(f"WARNING: Inspect elapsed time for job {job_id}")

        results.append(result)

    commits = set(result["git_commit"] for result in results)
    processors = set(result["processor"] for result in results)

    if len(commits) != 1:
        raise ValueError("Benchmark Git commits are inconsistent.")

    if len(processors) != 1:
        raise ValueError("Benchmark processor models are inconsistent.")

    return results


def calculate_parallel_fraction(results):
    """Estimate the parallelizable fraction using serial timings."""
    serial_results = []

    for result in results:
        if result["cpus"] == 1:
            serial_results.append(result)

    preparation = statistics.mean(
        [result["preparation_time"] for result in serial_results]
    )

    evaluation = statistics.mean(
        [result["evaluation_time"] for result in serial_results]
    )

    selection = statistics.mean(
        [result["selection_time"] for result in serial_results]
    )

    total = statistics.mean(
        [result["total_time"] for result in serial_results]
    )

    parallel_fraction = evaluation / total
    serial_fraction = 1 - parallel_fraction

    return {
        "mean_preparation": preparation,
        "mean_evaluation": evaluation,
        "mean_selection": selection,
        "mean_total": total,
        "parallel_fraction": parallel_fraction,
        "serial_fraction": serial_fraction,
        "maximum_speedup": 1 / serial_fraction
    }


def calculate_statistics(results, parallel_fraction):
    """Calculate performance statistics for each CPU configuration."""
    summary = []

    serial_times = []

    for result in results:
        if result["cpus"] == 1:
            serial_times.append(result["total_time"])

    serial_mean = statistics.mean(serial_times)

    for cpus in CPU_COUNTS:
        group = []

        for result in results:
            if result["cpus"] == cpus:
                group.append(result)

        if len(group) != 3:
            raise ValueError(f"Expected three repetitions for {cpus} CPUs.")

        runtimes = [result["total_time"] for result in group]

        mean_runtime = statistics.mean(runtimes)
        std_runtime = statistics.stdev(runtimes)

        measured_speedup = serial_mean / mean_runtime
        ideal_speedup = cpus

        parallel_efficiency = measured_speedup / cpus * 100

        runtime_reduction = (
            (serial_mean - mean_runtime) / serial_mean * 100
        )

        amdahl_speedup = 1 / (
            (1 - parallel_fraction) + parallel_fraction / cpus
        )

        summary.append({
            "cpus": cpus,
            "repetitions": len(group),
            "mean_runtime": mean_runtime,
            "std_runtime": std_runtime,
            "mean_preparation": statistics.mean(
                [result["preparation_time"] for result in group]
            ),
            "mean_evaluation": statistics.mean(
                [result["evaluation_time"] for result in group]
            ),
            "mean_selection": statistics.mean(
                [result["selection_time"] for result in group]
            ),
            "measured_speedup": measured_speedup,
            "ideal_speedup": ideal_speedup,
            "amdahl_speedup": amdahl_speedup,
            "parallel_efficiency": parallel_efficiency,
            "runtime_reduction": runtime_reduction,
            "mean_slurm_elapsed": statistics.mean(
                [result["elapsed_seconds"] for result in group]
            ),
            "mean_total_cpu_time": statistics.mean(
                [result["total_cpu_seconds"] for result in group]
            ),
            "mean_allocated_cpu_time": statistics.mean(
                [result["allocated_cpu_seconds"] for result in group]
            ),
            "mean_cpu_efficiency": statistics.mean(
                [result["cpu_efficiency"] for result in group]
            ),
            "mean_memory_mb": statistics.mean(
                [result["memory_mb"] for result in group]
            )
        })

    return summary


def write_summary(summary):
    """Write the calculated statistics to a CSV file."""
    output_path = RESULTS_DIR.parent / "benchmark_summary.csv"

    with open(output_path, "w", newline="") as file:
        writer = csv.DictWriter(
            file,
            fieldnames=list(summary[0].keys())
        )

        writer.writeheader()
        writer.writerows(summary)

    print(f"\nCSV summary saved to: {output_path}")


def print_results(results, summary, amdahl):
    """Print verified measurements and calculated statistics."""
    print("Warehouse Inventory Optimization - Performance Analysis")
    print("------------------------------------------------------")
    print(f"Validated benchmark executions: {len(results)}")
    print(f"Benchmark Git commit: {results[0]['git_commit']}")

    print("\nPerformance Statistics")
    print(
        f"{'CPUs':>4} {'Mean (s)':>12} {'SD (s)':>12} "
        f"{'Speedup':>10} {'Efficiency':>12} {'Reduction':>12}"
    )

    for row in summary:
        print(
            f"{row['cpus']:>4} "
            f"{row['mean_runtime']:>12.6f} "
            f"{row['std_runtime']:>12.6f} "
            f"{row['measured_speedup']:>10.4f} "
            f"{row['parallel_efficiency']:>11.2f}% "
            f"{row['runtime_reduction']:>11.2f}%"
        )

    print("\nSerial Section Timings")
    print(f"Mean preparation: {amdahl['mean_preparation']:.6f} seconds")
    print(f"Mean evaluation: {amdahl['mean_evaluation']:.6f} seconds")
    print(f"Mean selection: {amdahl['mean_selection']:.6f} seconds")
    print(f"Mean total runtime: {amdahl['mean_total']:.6f} seconds")

    print("\nAmdahl's Law")
    print(f"Parallelizable fraction: {amdahl['parallel_fraction']:.9f}")
    print(f"Serial fraction: {amdahl['serial_fraction']:.9f}")
    print(f"Theoretical maximum speedup: {amdahl['maximum_speedup']:.4f}")

    print(
        f"\n{'CPUs':>4} {'Measured':>12} "
        f"{'Ideal':>12} {'Amdahl':>12}"
    )

    for row in summary:
        print(
            f"{row['cpus']:>4} "
            f"{row['measured_speedup']:>12.4f} "
            f"{row['ideal_speedup']:>12.4f} "
            f"{row['amdahl_speedup']:>12.4f}"
        )

    print("\nSLURM Resource Usage")
    print(
        f"{'CPUs':>4} {'Elapsed (s)':>12} "
        f"{'CPU time (s)':>14} {'CPU efficiency':>16} "
        f"{'Memory (MB)':>14}"
    )

    for row in summary:
        print(
            f"{row['cpus']:>4} "
            f"{row['mean_slurm_elapsed']:>12.3f} "
            f"{row['mean_total_cpu_time']:>14.3f} "
            f"{row['mean_cpu_efficiency']:>15.2f}% "
            f"{row['mean_memory_mb']:>14.2f}"
        )

    print("\nPython Runtime and SLURM Elapsed Time")
    print(
        f"{'Job ID':>8} {'CPUs':>4} {'Rep':>4} "
        f"{'Python (s)':>12} {'SLURM (s)':>12} "
        f"{'Difference (s)':>16}"
    )

    for result in results:
        print(
            f"{result['job_id']:>8} "
            f"{result['cpus']:>4} "
            f"{result['repetition']:>4} "
            f"{result['total_time']:>12.6f} "
            f"{result['elapsed_seconds']:>12.3f} "
            f"{result['elapsed_difference']:>16.6f}"
        )


if __name__ == "__main__":
    results = load_results()

    amdahl = calculate_parallel_fraction(results)

    summary = calculate_statistics(
        results,
        amdahl["parallel_fraction"]
    )

    print_results(results, summary, amdahl)
    write_summary(summary)