<!-- Redacted copy: machine names, IP addresses and home paths replaced (1 lines). sha256 of the original: 0af11eb1425df17e033e0398fbcc19ca091c1102e9fa438f79a6ced54e87f22a -->
# Follow-up 18 (work-queue item 5, 2026-12-15): asevolution scoping (no readings)

This item is scoping only: no production runs and no pass marks. It is written down before the build starts.

**Question.** Can the public asevolution code (github.com/oyvach/asevolution) be built on a pod and run one small
symmetron case?

**Reported:**
- the build steps;
- run time and peak memory for the smallest case that works;
- what it would take to compare one of our landscapes with back-reaction on.

**Limits:**
- At most 2 h of wall time.
- Pod pod35 only, using at most about 8 cores (the rest of that pod runs queue items 1-3).
- Everything is installed under the pod's local scratch (/tmp/asevo), nothing outside it: no sudo or apt, no shared
  venvs, no edits to the home dotfiles.
- No rm or mv.
- If it does not build in 2 h, the report says where it stopped.

**Output:** r256r/ITEM5_asevolution.md.
