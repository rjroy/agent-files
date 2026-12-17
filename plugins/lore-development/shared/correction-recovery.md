# Correction recovery

Stop the current correction strategy after **two failed attempts on one
finding** or **three correction rounds in one phase**, whichever comes first.
Keep stable finding IDs and carry forward the failure history and evidence.
These thresholds trigger a change of strategy, not a user checkpoint.

Get a fresh, independent diagnosis from another agent (for example, `oracle`
using a supported invocation). Give that agent the unresolved findings, failed
attempts, relevant diff, and validation evidence, not an expected conclusion.
Then use the diagnosis to choose a different correction strategy and run a
bounded recovery. State its scope, checks, and stopping point before dispatching
it. If independent diagnosis is unavailable or the different strategy cannot
be run with the available capabilities, report what is missing instead of
retrying. Do not reset the original counters to repeat the same loop.
Rerun the relevant checks and obtain fresh focused verification; do not reopen
accepted, unrelated work.

If bounded recovery is exhausted, report the genuine blocker, including what
remains unresolved, the finding IDs, and what was tried. Ask the user only when
a required permission or consequential choice remains theirs. Investigate and
recommend a path before asking; include the evidence and trade-off.
