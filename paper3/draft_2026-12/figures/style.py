"""One style for every paper-3 figure (same as paper 2): Okabe-Ito colours, DejaVu Sans with mathtext dejavusans,
TrueType in PDF, vector PDF plus a 300 dpi PNG. One fixed colour and marker per variant (FIGURE_NOTES.md)."""
import os
import re
import matplotlib
matplotlib.use("Agg")
import matplotlib.pyplot as plt

HERE = os.path.dirname(os.path.abspath(__file__))
OUT = os.path.join(HERE, "..", "..", "out")      # paper3/out
OI = ["#E69F00", "#56B4E9", "#009E73", "#F0E442", "#0072B2", "#D55E00", "#CC79A7"]
VAR = {"A": dict(color="#000000", marker="o"), "B1": dict(color=OI[4], marker="o"),
       "B1p": dict(color=OI[0], marker="s"), "B2": dict(color=OI[2], marker="^")}
REF = "#777777"
W = 3.4
PM = r"\s*±\s*"
NUM = r"([+-]?\d+\.\d+)"
MS = NUM + PM + NUM                               # "m ± s" -> two groups

plt.rcParams.update({"font.family": "DejaVu Sans", "mathtext.fontset": "dejavusans", "font.size": 8,
                     "pdf.fonttype": 42, "ps.fonttype": 42, "axes.linewidth": 0.6})


def read(rel):
    with open(os.path.join(OUT, rel)) as f:
        return f.read()


def one(pattern, text):
    """the single match of pattern in text (fails loudly on 0 or >1 matches)"""
    m = re.findall(pattern, text)
    assert len(m) == 1, (pattern, m)
    return m[0]


def show(label, m, s, n, unit=""):
    print(f"{label}: {m:+.4f} ± {s:.4f}{unit} (n {n})")


def save(fig, name):
    fig.savefig(f"{HERE}/{name}.pdf"); fig.savefig(f"{HERE}/{name}.png", dpi=300)
