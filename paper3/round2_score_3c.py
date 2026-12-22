"""Round 2 step 3c: score_production.py (unchanged) on the flipped-coupling seeds 5-8.   python round2_score_3c.py DIR
Only the flipped rows are meaningful (the other couplings were not run: 'not run'). Reported beside seeds 1-4, no mark."""
import runpy
import sys
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parent))
import production as pr  # noqa: E402

pr.SEEDS = (5, 6, 7, 8)
sys.argv = [str(Path(__file__).with_name("score_production.py")), sys.argv[1]]
runpy.run_path(sys.argv[0], run_name="__main__")
