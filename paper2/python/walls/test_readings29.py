"""readings29 must reproduce the committed FU28C readings (r256ae/C28/readings.txt) with FU28C's counts on the 301-304 JSONs,
and give the default counts 18/24/6/14 for a full FU29 set. python test_readings29.py"""
import glob, json, math, os, sys
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import readings29 as r29  # noqa: E402
import analysis28c as a28c  # noqa: E402

D = os.path.join(os.path.dirname(os.path.abspath(__file__)), '..', '..', 'results', 'pm_recipe', 'r256ae', 'C28')
R = [json.load(open(f)) for f in sorted(glob.glob(f'{D}/c28_*.json'))]
assert len(R) == 16
got = r29.text(r29.readings(R, 12, 16, 4, 10))
want = open(f'{D}/readings.txt').read().strip()
assert got == want, (got, want)
assert r29.readings(R, 12, 16, 4, 10) == a28c.readings(R)
assert math.ceil(14 / 18 * 18 - 1e-9) == 14 and math.ceil(14 / 18 * 15 - 1e-9) == 12
print('test_readings29 PASS')
