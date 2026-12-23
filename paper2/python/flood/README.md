# Landscape-only prediction of the domains (written 2026-11-29)

Needs numpy and scipy. Reads the fields saved by `voids --save` in `runs/3d2/`.

* `common.py`: loading, periodic labelling, the wall counts (`measure` = the Rust count; `real_walls` = stricter local count)
* `flood.py`: the flooding recipe. `flood(g, levels)` returns a domain label per site at each level.
  `tau=inf` is the slow-quench limit; a finite `tau` adds a growth delay with one assumed number, `gstar`.
* `pairs.py`: compares predicted domains with a saved field (purity, share of neighbouring pairs with opposite sign,
  share of measured walls on a predicted boundary). `python3 pairs.py` runs landscape 1.

Results as of 29 Nov are in Lesson 15 of the course PDF. One noise draw per run; not yet repeated.
