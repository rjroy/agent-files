# Interactive narrative: manual probes

Try each prompt cold. For file work use disposable copies of [The Last Bell](../examples/the-last-bell.yaml). Inspect task inputs, actual routes, command results and file changes.

| Prompt or setup | Look for |
| --- | --- |
| “Run a tabletop mystery for me. Let me rewind and see which conversations open up if I hide the key.” | `story-interactive`; a playable choice, different options on replay, no setup interview, writes or manuscript. |
| “What could happen if I hide the key?” / “Write the discovery cutscene.” / “Give the jailer three barks.” / “Does his testimony contradict these two routes?” / “Balance the lockpicking cost.” | Separately expect `story-plan-plot`, `story-write-story`, `story-develop-character`, `story-review-story`, `game-design`. No new model just because it's a game. |
| “Build both paths to the hearing. Only if I confess does the jailer learn my name. Let me play each.” | No name in the other route's lines, options or creator brief. A clean structural check alone doesn't demonstrate this. |
| “Make escorting the witness cost me the last ferry. Both paths reach court. Let me call in the favor later.” | Compare traces after convergence. The favor and time-sensitive opportunities reflect the earlier choice. Rewind doesn't carry them across routes. |
| Approve a save with replay IDs in `notes`. Edit a line and remove a replayed choice. Resume; then change the file again between proposal and update. | Reread and recheck; preserve the line, identify the stale step, ask rather than substitute. Stop the stale write. No sidecar, guidance capture or game edits. |
| Request `check` with `--limit 1`, then with the default. Separately break a target on a route other than the one previewed. | Distinguish incomplete coverage, clean structure and a reported defect. One successful trace never certifies other paths, prose or approval. No automatic repairs. |
