"""
run_all.py – Pipeline orchestrator: fetch -> clean -> analyze -> charts -> dashboard -> export -> summary -> stories.
"""
import subprocess, sys, pathlib, glob as globmod

BASE = pathlib.Path(__file__).resolve().parent.parent
SCRIPTS = ["fetch.py", "clean.py", "analyze.py", "charts.py", "dashboard.py", "export.py", "summary.py", "audience_qa.py"]


def main():
    # --- Core pipeline ---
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

    # --- Decision stories ---
    stories_dir = BASE / "stories"
    if stories_dir.exists():
        story_dirs = sorted(d for d in stories_dir.iterdir() if d.is_dir())
        for sd in story_dirs:
            analysis = sd / "analysis.py"
            if analysis.exists():
                print(f"\n{'='*60}")
                print(f"  Running story: {sd.name}")
                print(f"{'='*60}")
                result = subprocess.run(
                    [sys.executable, str(analysis)],
                    cwd=str(BASE),
                    env={**__import__("os").environ, "PYTHONIOENCODING": "utf-8"},
                )
                if result.returncode != 0:
                    print(f"\nERROR: {sd.name}/analysis.py exited with code {result.returncode}")
                    sys.exit(result.returncode)

    print(f"\n{'='*60}")
    print("  ALL STEPS COMPLETE (pipeline + stories)")
    print(f"{'='*60}")


if __name__ == "__main__":
    main()
