"""
run_all.py – Pipeline orchestrator: fetch -> clean -> analyze -> charts -> dashboard -> export -> summary.
"""
import subprocess, sys, pathlib

BASE = pathlib.Path(__file__).resolve().parent.parent
SCRIPTS = ["fetch.py", "clean.py", "analyze.py", "charts.py", "dashboard.py", "export.py", "summary.py", "audience_qa.py"]


def main():
    for script in SCRIPTS:
        path = BASE / "src" / script
        print(f"\n{'='*60}")
        print(f"  Running {script}")
        print(f"{'='*60}")
        result = subprocess.run(
            [sys.executable, str(path)],
            cwd=str(BASE),
            env={**__import__("os").environ, "PYTHONIOENCODING": "utf-8"},
        )
        if result.returncode != 0:
            print(f"\nERROR: {script} exited with code {result.returncode}")
            sys.exit(result.returncode)
    print(f"\n{'='*60}")
    print("  ALL STEPS COMPLETE")
    print(f"{'='*60}")


if __name__ == "__main__":
    main()
