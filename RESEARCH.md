# Evaluating CodeLens as a local explanation tool for AI-assisted programming

Working paper · engineering pilot · no human subjects results

## Abstract

CodeLens combines static analysis and scoped agent activity to teach developers to inspect project evidence. We evaluated scan time, concurrent receipt ingestion, recommendation consistency and the limits of automatic claim checking. The Windows pilot observed a median scan time of 3.491 seconds across three scans of 1,000 generated Python files. The checker admitted one unsupported claim. These results motivate a controlled study of whether students can transfer understanding to unseen tasks.

## Questions and method

1. How long does scanning take? validate13.py creates 1,000 files with one small function each in a temporary workspace. A monotonic clock measures discovery through serialized analysis, excluding file creation, dashboard rendering and persistence. Same-process runs share caches.
2. Do concurrent receipts lose or duplicate rows? Eight threads deliver 240 unique IDs twice. Success requires 240 joined activity and telemetry records and 240 duplicate outcomes. Each submission opens a SQLite connection. A verified SQLite backup is copied into a new database. The test compares counts and checks structural integrity.
3. Does ranking reproduce fixed design expectations? eval_rank.cjs evaluates 11 manually defined scenarios using one high priority and optional constraints. Top-one match requires a unique correct winner. The examples use the same catalog assumptions as the implementation. This is internal consistency, not independent expert validation.
4. Can citation rules reject unsupported text? Seven constructed statements share a reference about GET /balances in account.py. The reference is synthetic. Two statements are supported and five are deliberately unsupported. The gate checks evidence tags and selected anchors, not semantic entailment.
5. Can regrouping repeated logs reduce input? Compare UTF-8 bytes before and after grouping 100 synthetic events containing two unique strings. Optional local model mode requests actual prompt counts. Grouping discards ordering.

## Results from validation.json

| Measurement | Observed |
|---|---|
| Scan times in ms | 18,561 / 3,491 / 2,360 |
| Median | 3,491 ms |
| Duplicate submissions suppressed | 240 of 240 |
| Unique events retained | 240 of 240 |
| Concurrent batch wall time | 5,675 ms |
| Restored schema version | 13 |
| Ranking agreement | 11 of 11 |
| Unsupported statements rejected | 4 of 5 |
| Supported statements accepted | 2 of 2 |
| Raw and grouped bytes | 1,599 and 43 |

The first scan was substantially slower. Startup, caching and machine activity were uncontrolled. A full rescan at this size can exceed a one-second polling target. Incremental parsing should be evaluated next. A single stress run does not establish sustained throughput or crash durability.

The false acceptance was “account.py uses blockchain [E1]”. The filename and citation existed, but the claimed technology did not appear in the evidence. The false acceptance proportion here is 1/5. It is not an LLM hallucination rate. No installed local generation model was available. Actual token savings, cost and model accuracy remain unmeasured. The roughly 97.3% byte reduction reflects an intentionally repetitive fixture. Do not generalize it to normal sessions.

## Proposed student evaluation

Before recruiting, follow institutional review and consent requirements. Participation should be voluntary, unrelated to grades and based on fictional projects. Do not collect names, passwords, private repositories or agent transcripts. Allow withdrawal. Store study data separately under the institution's approved policy.

Define the primary outcome in advance as the change in an independently graded architecture explanation score on a new project. Obtain a sample-size plan from a pilot variance and an educationally meaningful target difference. Randomly assign consenting participants to ordinary code review or CodeLens-assisted review. Balance initial experience. Give equal time and equivalent but different pre/post projects. Counterbalance task order. Disable help during assessment and blind graders to assignment.

Use five dimensions worth 0–4 each. A score of zero means absent or wrong, two means partly correct and four means accurate with specific evidence. Intermediate values reflect partial achievement. Assess request tracing, data model explanation, failure analysis, alternative selection and a verification plan. Multiply the total by five for a percentage. Use two graders, record disagreements and reconcile using a predeclared rule.

Example tasks for both forms

- Trace a balance request or inventory lookup from route to persistence.
- Identify which claim is observed and which is inferred.
- Explain one failure mode and propose an observable test.
- Defend a database choice under a changed constraint.
- Explain how to validate a proposed optimization.

For each group calculate paired changes and their sample standard deviation. Compare treatment mean change minus control mean change and report uncertainty, attrition and any missing pairs. The dashboard calculates within-group summaries only. A positive before/after difference alone cannot establish causation. Test delayed retention separately. No participants have been enrolled and no student scores are claimed.

## Reproduction and limitations

Use the bundled validation.json for this paper. Save new runs to separate files and record hardware, OS, dependency versions, workload, date and deviations. Repeat across platforms and use independent, previously unseen workloads. Seek expert labels before interpreting recommendation validity. Include a model-specific manual review of unsupported claims if generation is enabled. See PHASE13.md for commands and release limitations.
