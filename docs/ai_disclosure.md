# AI usage disclosure (draft for the instructor's review)

**Tools used.** cosmology-sims v2 was developed with Claude, a large language model by Anthropic, used through Claude Code
(an agentic command-line tool that reads and edits files and runs commands in the repository). The model versions
are recorded in the commit trailers ("Co-Authored-By: Claude …").

**Nature of the help.** The assistant:
- restructured the existing, human-validated code (the background solver of paper one and the kz3d particle-mesh and
  field solvers of paper two) into the crates and the Python package;
- wrote new modules (2LPT, friends-of-friends, Gadget export, modified gravity, screened scalar fields, cosmic strings,
  Hu–Sawicki f(R), nDGP), their tests, validation scripts, examples and documentation;
- ran the tests and diagnosed failures.

Reference values in the tests were taken from the cited papers, read from the papers themselves, not typed from
memory. Tests whose source could not be accessed were marked PENDING.

**Human review and decisions.** The author and a supervising reviewer made the core design decisions: the package
scope and layout, which physics enters, and the choice of reference results. They fixed every pass mark before the
corresponding test was run and did not loosen any after seeing a result. They reviewed the results in `STATUS.md`
and ruled on each failure; recorded failures stay recorded with their diagnosis. The author is responsible for the
code and its results.
