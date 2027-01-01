
"""
Performance Metrics Runner
Bluestock MF Analytics Platform

Runs the existing fund performance analytics
and verifies the generated output files.
"""

from pathlib import Path
import subprocess
import sys

PROJECT_ROOT = Path(__file__).resolve().parents[1]

PERFORMANCE_SCRIPT = PROJECT_ROOT / "fund_performance.py"

OUTPUT_DIR = PROJECT_ROOT / "reports" / "performance_analytics"

EXPECTED_OUTPUTS = [
    "daily_returns.csv",
    "cagr_comparison.csv",
    "sharpe_ratio.csv",
    "sortino_ratio.csv",
    "alpha_beta.csv",
    "maximum_drawdown.csv",
    "fund_scorecard.csv",
    "benchmark_comparison.png",
    "tracking_error.csv"
]


def main():

    print("=" * 55)
    print("BLUESTOCK MF ANALYTICS")
    print("PERFORMANCE METRICS EXECUTION")
    print("=" * 55)

    if not PERFORMANCE_SCRIPT.exists():
        raise FileNotFoundError(
            f"Missing script: {PERFORMANCE_SCRIPT}"
        )

    print("\nRunning existing performance analytics...")

    subprocess.run(
        [sys.executable, str(PERFORMANCE_SCRIPT)],
        cwd=PROJECT_ROOT,
        check=True
    )

    print("\nChecking generated output files...")

    missing_files = []

    for filename in EXPECTED_OUTPUTS:

        output_file = OUTPUT_DIR / filename

        if output_file.exists() and output_file.stat().st_size > 0:
            print(f"SUCCESS: {filename}")
        else:
            print(f"MISSING OR EMPTY: {filename}")
            missing_files.append(filename)

    if missing_files:
        raise RuntimeError(
            f"Some output files are missing: {missing_files}"
        )

    print("\n" + "=" * 55)
    print("PERFORMANCE METRICS COMPLETED SUCCESSFULLY!")
    print("All expected output files verified.")
    print("Output folder:", OUTPUT_DIR)
    print("=" * 55)


if __name__ == "__main__":
    main()
