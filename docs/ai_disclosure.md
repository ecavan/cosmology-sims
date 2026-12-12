# AI usage disclosure

**Tools.** cosmology-sims was developed with Claude, a large language model by Anthropic, used through Claude Code (an
agentic tool that reads and edits files and runs commands in the repository). Model versions are recorded in the
commit trailers ("Co-Authored-By: Claude …").

**What the AI did.** It restructured the author's earlier solvers into the Rust crates and the Python package; wrote
the newer modules, their tests, validation scripts, examples and documentation; ran the tests and diagnosed
failures. A second Claude session reviewed results, proposed pass marks and audited the package as a user.

**Reference values.** Numbers used as test references were read from the cited papers or produced by the cited
codes, not recalled from memory. Features whose published reference could not be reproduced were left out.

**Pass marks.** Each mark was written down before its test ran. Where a mark later proved ill-posed, it was replaced
by a corrected test and the original failure was kept on record in `STATUS.md`.

**Human responsibility.** The author set the scope, decided which physics enters and what is released, and is
responsible for the code and its results.
