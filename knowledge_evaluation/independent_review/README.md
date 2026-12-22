# Blind audit and literature recovery

The review is pending Claude authentication. No Claude scores or recommendations have been recorded.

## Round one

Supply only local/blind_review/schema.md and the nine accompanying paper files. Use the [audit prompt](../../kg_review_bsh/claude_prompts.md) adapted to the nine paper IDs. Request separate findings for each file and a combined gap analysis after all nine. Record all reviewed Claim IDs and the model version. Never show the file paths, answer key, remaining publications or this document to the reviewer. Missing IDs reveal no findings. Recheck every proposed error against its source before accepting it.

## Round two

Freeze the gap list. Supply only local/round_two_candidates.json and ask for the top three candidate IDs per gap with explanations and uncertainty. The opening text is for screening. Verify recommendations against the full papers. An equivalent study can be valuable even if it is outside the hidden set.

| Candidate key for evaluator only | Missing study | Reference passage |
|---|---|---|
| C4 | BSh P000003, winter station trends | P000003:S13:P0113 |
| C2 | BSh P000007, basin land surface cooling | P000007:S04:P0019 |
| C7 | BSh P000009, low-level winds | P000009:S01:P0010 |

Report confirmed errors divided by reported errors, detected target gaps out of three, and whether a verified relevant paper appeared in each top three. Score discovery independently from ranking. Unverified proposals remain unresolved. No corpus-wide absence can be inferred from one batch.

## Equal-budget recovery check

[Enumerated results](../BSH/equal_size_baselines.csv) use the last eight rows. The retained nine-paper graph covers 4 of 12 selected evidence sets. Restoring the station paper alone brings this to 6, the basin paper to 8, or the wind paper to 7. The uniform random one-paper mean is 7. Restoring all three yields 12 by construction. These are Claim membership calculations. The graph retrieval and answer quality of a recommended expansion still require a separate run.
