"""Step 2 - run every experiment by executing the notebook.

``notebooks/Navigating_Wikipedia.py`` is the source (jupytext percent format,
easy to diff and review). This script turns it into
``notebooks/Navigating_Wikipedia.ipynb``, executes it, and so regenerates every
table in ``results/`` and every figure in ``results/figures/``.

    python scripts/02_run_notebook.py            # reuse cached sweeps
    python scripts/02_run_notebook.py --fresh    # recompute the slow sweeps too (about 25 minutes)
"""
import subprocess
import sys

from wikinav.data import CACHE, RESULTS, ROOT

NB = ROOT / "notebooks" / "Navigating_Wikipedia"


def main():
    if "--fresh" in sys.argv:
        for path in (CACHE / "kleinberg.json", RESULTS / "overlay_sweep.csv", RESULTS / "semantic_lattice.csv"):
            path.unlink(missing_ok=True)
    run = [sys.executable, "-m"]
    subprocess.run(run + ["jupytext", "--to", "ipynb", f"{NB}.py", "-o", f"{NB}.ipynb"], check=True)
    subprocess.run(run + ["nbconvert", "--to", "notebook", "--execute", "--inplace",
                          "--ExecutePreprocessor.timeout=7200", f"{NB}.ipynb"], check=True, cwd=NB.parent)


if __name__ == "__main__":
    main()
