# AI assistance: OpenAI ChatGPT (GPT-6.2), December 5, 2026.
# I used AI to help draft a reproducible visualization of measured and theoretical speedup.
# I independently executed the script, inspected the visualization, and verified the plotted values against the benchmark summary.

import csv
from pathlib import Path


RESULTS_DIR = Path(__file__).resolve().parent / "results"


def read_summary():
    """Read speedup measurements from the benchmark summary."""
    with open(RESULTS_DIR / "benchmark_summary.csv", newline="") as file:
        rows = list(csv.DictReader(file))

    rows.sort(key=lambda row: int(row["cpus"]))

    cpus = [int(row["cpus"]) for row in rows]

    if cpus != [1, 2, 4, 8, 16]:
        raise ValueError("Unexpected CPU configurations in benchmark summary.")

    return rows


def create_speedup_plot(rows):
    """Create an SVG speedup plot using the official benchmark results."""
    width = 900
    height = 600

    left = 85
    right = 850
    top = 100
    bottom = 510

    max_cpus = max(int(row["cpus"]) for row in rows)

    columns = [
        "measured_speedup",
        "ideal_speedup",
        "amdahl_speedup"
    ]

    max_speedup = max(
        float(row[column])
        for row in rows
        for column in columns
    )

    y_limit = max(2, int(max_speedup / 2 + 1) * 2)

    # Convert numerical data values into SVG coordinates.
    def x_position(cpus):
        return left + cpus / max_cpus * (right - left)

    def y_position(speedup):
        return bottom - speedup / y_limit * (bottom - top)

    svg = [
        f'<svg xmlns="http://www.w3.org/2000/svg" '
        f'width="{width}" height="{height}" '
        f'viewBox="0 0 {width} {height}">',
        '<rect width="100%" height="100%" fill="white"/>',
        '<g font-family="Arial, sans-serif" fill="#222222">'
    ]

    # Title and subtitle.
    svg.append(
        '<text x="450" y="32" text-anchor="middle" '
        'font-size="23" font-weight="bold">'
        'Warehouse Inventory Optimization: Parallel Speedup</text>'
    )

    svg.append(
        '<text x="450" y="57" text-anchor="middle" font-size="14">'
        'Great Lakes HPC | 500 demand scenarios | 3 repetitions per CPU count'
        '</text>'
    )

    # Horizontal grid lines and speedup labels.
    for speedup in range(0, y_limit + 1, 2):
        y = y_position(speedup)

        svg.append(
            f'<line x1="{left}" y1="{y}" x2="{right}" y2="{y}" '
            'stroke="#e0e0e0" stroke-width="1"/>'
        )

        svg.append(
            f'<text x="{left - 12}" y="{y + 5}" '
            f'text-anchor="end" font-size="13">{speedup}</text>'
        )

    # Numerical CPU-count ticks with proportional spacing.
    for row in rows:
        cpus = int(row["cpus"])
        x = x_position(cpus)

        svg.append(
            f'<line x1="{x}" y1="{top}" x2="{x}" y2="{bottom}" '
            'stroke="#eeeeee" stroke-width="1"/>'
        )

        svg.append(
            f'<text x="{x}" y="{bottom + 23}" '
            f'text-anchor="middle" font-size="13">{cpus}</text>'
        )

    # Draw the horizontal and vertical axes.
    svg.append(
        f'<line x1="{left}" y1="{bottom}" x2="{right}" '
        f'y2="{bottom}" stroke="#222222" stroke-width="1.5"/>'
    )

    svg.append(
        f'<line x1="{left}" y1="{top}" x2="{left}" '
        f'y2="{bottom}" stroke="#222222" stroke-width="1.5"/>'
    )

    # Axis labels.
    svg.append(
        '<text x="467.5" y="565" text-anchor="middle" '
        'font-size="16">Number of CPUs</text>'
    )

    svg.append(
        '<text x="25" y="305" text-anchor="middle" '
        'transform="rotate(-90 25 305)" '
        'font-size="16">Speedup (T1 / TN)</text>'
    )

    # Define the three series and their visual styles.
    series = [
        ("ideal_speedup", "Ideal Linear Speedup", "#777777", "8,5"),
        ("amdahl_speedup", "Amdahl's Law Prediction", "#d97706", "3,5"),
        ("measured_speedup", "Measured Speedup", "#2563eb", "none")
    ]

    for column, label, color, dash in series:
        points = []

        for row in rows:
            cpus = int(row["cpus"])
            speedup = float(row[column])

            x = x_position(cpus)
            y = y_position(speedup)

            points.append(f"{x:.4f},{y:.4f}")

        coordinates = " ".join(points)

        svg.append(
            f'<polyline points="{coordinates}" fill="none" '
            f'stroke="{color}" stroke-width="2.5" '
            f'stroke-dasharray="{dash}" stroke-linejoin="round"/>'
        )

        # Mark measured benchmark values with circles.
        if column == "measured_speedup":
            for row in rows:
                x = x_position(int(row["cpus"]))
                y = y_position(float(row[column]))

                svg.append(
                    f'<circle cx="{x:.4f}" cy="{y:.4f}" r="4.5" '
                    f'fill="{color}" stroke="white" stroke-width="1"/>'
                )

    # Legend.
    legend_x = 110
    legend_y = 120

    svg.append(
        '<rect x="95" y="105" width="255" height="100" '
        'rx="4" fill="white" stroke="#cccccc"/>'
    )

    for i, (column, label, color, dash) in enumerate(series):
        y = legend_y + 30 * i

        svg.append(
            f'<line x1="{legend_x}" y1="{y}" '
            f'x2="{legend_x + 35}" y2="{y}" '
            f'stroke="{color}" stroke-width="2.5" '
            f'stroke-dasharray="{dash}"/>'
        )

        if column == "measured_speedup":
            svg.append(
                f'<circle cx="{legend_x + 17.5}" cy="{y}" '
                f'r="4.5" fill="{color}"/>'
            )

        svg.append(
            f'<text x="{legend_x + 45}" y="{y + 5}" '
            f'font-size="13">{label}</text>'
        )

    svg.append('</g>')
    svg.append('</svg>')

    output_path = RESULTS_DIR / "speedup.svg"
    output_path.write_text("\n".join(svg), encoding="utf-8")

    print(f"Speedup plot saved to: {output_path}")


if __name__ == "__main__":
    rows = read_summary()
    create_speedup_plot(rows)