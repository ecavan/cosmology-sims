"""round10_score reproduces round 4 item 3 (out/round4/item3.txt, scored by round4_score_hist.py) from its committed
outputs, plus the reading rule's three branches.   pytest test_round10_score.py"""
from pathlib import Path

import pytest

import round10_score as rs

O = Path(__file__).resolve().parent / "out"


def test_reading_rule():
    assert rs.reading(True, (0.45, 0.03, 96)).startswith("prediction fails")      # 0.51 >= 0.5
    assert rs.reading(True, (0.40, 0.04, 96)).startswith("history does not")     # 0.48 < 0.5
    assert rs.reading(False, (0.1, 0.01, 96)).startswith("INVALID")


@pytest.mark.skipif(not any((O / "round4" / "item3").glob("*/result.npz")), reason="needs the round 4 spectra (on request)")
def test_round4_item3_reproduced():
    src = {w: ("round4/item3", j) for w, j in
           [("A", "A_nu+0.05_s8"), ("B1", "B1_nu+0.05_s8"), ("T", "twin_onset_fa"), ("H_B1", "hist4")]}
    r = rs.score(O, "B1", src, [f"s{s}{p}" for s in range(25, 33) for p in "pm"])
    want = {2.0: (1.27616, -0.051, 0.022), 1.0: (1.13801, -0.009, 0.017), 0.5: (1.06673, 0.050, 0.012),
            0.0: (1.00000, 0.168, 0.004)}
    for z, (e, m, s) in want.items():
        assert round(r["exp"][z], 5) == e and round(100 * r["val"][z][0], 3) == m and round(100 * r["val"][z][1], 3) == s, z
    m, s, n = r["q"][0.0]
    assert (round(m, 3), round(s, 3), n) == (0.269, 0.017, 16) and round(m + 2 * s, 3) == 0.302
    assert [round(x, 4) for x in r["E_B"][0.0][:2] + r["E_H"][0.0][:2]] == [0.0288, 0.0021, 0.0072, 0.0002]
    assert r["valid"] and r["reading"].startswith("history does not explain it")
