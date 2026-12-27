# CodeLens | From a saved file to a defensible engineering decision

**Research question** Can a local tool help students explain and challenge AI-generated architecture using verifiable evidence, even when model access ends?

Your first deliverable is an experiment. Give a classmate a generated project. Ask them to locate its persistence code, explain a trade-off and propose a test. Repeat with CodeLens on a comparable project. This defines success more clearly than counting features.

## Lab 1 | Understand every line you ship

In PowerShell from the CodeLens folder run these in order.

    python observe.py demo
    Start-Process .\report.html
    python observe.py demo --watch

Only scan this small trusted fixture. The script uses the Python standard library. Do not install the imported sample packages. The fixture is deliberately incomplete and is never executed. Stop the loop with Ctrl+C. Open report.html separately and refresh after edits. History and the report contain local paths. Keep them private. Use a separate working folder per project because history is shared within a working folder.

1. Open demo/account.py. Predict which line suggests a database. Try searching for redis in a comment. Why would plain text search be misleading?
2. Read inspect_file. Source text becomes a tree of syntax objects. Run the following to see one. Import is the operation, alias contains the name. ast.walk visits nested objects too.

       python -c "import ast; print(ast.dump(ast.parse('import redis as r'),indent=2))"

3. Trace found. The key is a signal and the value is a line. setdefault keeps the first match per file in traversal order. The rules table supplies human-written teaching notes. The program has no knowledge of author intent.
4. Read snapshot. It scans Python files, turns observations and parse failures into JSON and keeps the program alive through broken syntax. An error means incomplete coverage. Do not interpret a missing node during an error as a confirmed deletion.
5. Read the main loop. SQLite persists a snapshot only when the serialized signals or errors change. The loop still regenerates HTML. Editing a comment at the end produces no new snapshot. This is signal replay, not edit replay. The very first scan cannot establish build order.
6. Read render. SQL returns scans in insertion order. Each section represents a scan. The slider hides all but one section. HTML escaping protects filenames. A line number points into the scanned version and may drift if the file changes.
7. Delete import redis, save, wait three seconds and refresh. Expect four cards. Scrub back to five. Undo and repeat. Now replace it with a comment. No Redis signal should appear.
8. Replace app.get with unrelated.get. The detector still fires. This false positive is your first research problem. Resolve the receiver to a FastAPI instance, track aliases, and test unrelated decorators. Add a test before improving the rule.
9. Write your own first detector for sqlite3. Predict what happens if two database drivers coexist. Keep both signals and ask which is used in production. Check a migration, connection construction and call sites.
10. Rebuild inspect_file from memory and explain each object aloud. Commit one working improvement with a failing example and its fix. Keep a lab notebook with prediction, change, observed result, failure and lesson for every sprint.

## Requirements and boundaries

Primary user is a student reviewing their own repository. Secondary user is an examiner checking evidence. The product accepts a consented prompt, workspace changes and optional public agent events. It outputs a timeline, evidence graph, comparisons and a printable explanation. Exclude autonomous code execution, hidden reasoning, screen recording, real customer data and automatic architecture changes. Start with synthetic accounts only.

For "build a banking API" the only explicit request is a banking API. Account lookup and transfers are proposed functions. Consistency, authentication, auditability, latency and throughput are candidate constraints. Ask the owner to confirm them. Never turn guesses into requirements. Example confirmed classroom invariant for an internal transfer with no fee in one currency is total balance before = total balance after. A repeated request with the same idempotency key must not debit twice. Test concurrency and partial failure.

Suggested acceptance targets are five explainable categories, evidence on every factual claim, offline replay after restart, no cloud requests in local mode, and p95 save-to-display under two seconds on a documented test repository. Measure before claiming them. The polling lab does not guarantee these targets.

## Design the modules in dependency order

1. **Requirements.** Learn strings, JSON, validation and unit tests. Store exact prompt spans with functional behavior, quality constraint, assumption or open question. Begin with a form and user confirmation. Add phrase rules for measurable conditions such as "under 200 ms". Preserve negation and units.
2. **Capture.** Learn TypeScript, promises, disposables and extension activation. Start with a CLI watcher. Add VS Code workspace.onDidSaveTextDocument and a filesystem watcher for external edits, renames and deletes. Deduplicate by project, relative path and content digest. Debounce bursts. On restart compare a manifest with disk. Unknown actor stays unknown. A save can originate from a formatter.
3. **Agent adapters.** Learn stdin, JSON, exit codes and process boundaries. For each supported hook read its documented payload, validate against a versioned schema, filter locally, enqueue and return promptly. Build a test fixture per host. Log successful and failed actions separately. A pre-tool request is an intention. A post-tool result plus changed code gives stronger evidence. MCP can expose a record_decision tool if the agent calls it. It cannot guarantee complete observation. Offer file-only mode when hooks are unavailable.
4. **Event store.** Learn SQL transactions, indexes and migrations. Use SQLite locally. Store events(event_id UNIQUE, project_id, session_id, seq, observed_at, source, actor, kind, path, revision, payload, schema_version), facts(event_id, symbol, start_line, end_line, detector_version), decisions(id, category, choice, status), claims(decision_id, kind, text, evidence_id), edges(src, dst, relation). Index project and seq together. Sequence is ingestion order. Keep source timestamps separately. Preserve changed versions with Git revisions or opt-in sanitized snapshots. A digest alone cannot reconstruct code. Mark replaced claims superseded.
5. **Static analysis.** Learn tokens, grammar, syntax trees, scopes and name resolution. Use Python ast first. Then add Tree-sitter grammars per language. Parse only changed files, extract imports, decorators, calls, SQL migrations and manifest entries. Resolve aliases and distinguish test code, dead code and running services. Dynamic imports or generated SQL may remain unknown. Never import user code into the analyzer.
6. **Evidence graph.** Learn adjacency lists and graph traversal. Connect requirement → decision → component → symbol → revision. Link contradictions too. Store observed facts separately from captured explanations, inferred benefits and challenged suggestions. A model explanation generated after the change is retrospective. Never invent an option list for the original agent. Show "alternatives to compare" separately.
7. **Comparison engine.** Maintain reviewed, versioned JSON cards with use case, hard constraints, capabilities, costs, evidence links, date checked and a benchmark. Filter infeasible choices first. Missing data means unknown. Generate plain-language sentences from templates. Let the student change assumptions and see the ranking change.
8. **Service.** Learn HTTP, Pydantic validation and asynchronous streams. FastAPI endpoints can include POST /events, GET /projects/{id}/graph?at=42 and GET /projects/{id}/stream. Start with server-sent events for one-way changes, ordinary HTTP for commands. Reconnect from the last sequence and fetch missed records. Bind to loopback, require a random session credential and restrict origins. Keep raw source outside browser responses by default.
9. **Dashboard.** Learn HTML, CSS, JavaScript arrays, TypeScript unions, React props, state and effects. Use React Flow for clickable nodes and a layout library such as Dagre. Put timeline below, evidence drawer to the right, keyboard-accessible list alongside. Clicking a node should show fact, file at revision, possible reason, downside, alternative and test. Use text labels alongside colors. Three.js is optional for a large spatial overview. Test whether users actually navigate faster.
10. **Architecture and order.** Convert routes to method/path nodes, tables and foreign keys to schema edges, verified client calls to service edges. Separate temporal "happened before" from dependency "requires". For example a schema may precede an endpoint because its integration test needs a table, while a mock endpoint could be written first. Replay events up to sequence k with a deterministic reducer. Cache checkpoints. A decision graph may contain cycles. Only topologically sort acyclic task dependencies.
11. **Learning.** Generate questions from verified facts, reveal evidence after an answer and ask for one counterexample. Export a print-friendly page with confirmed requirements, diagram, five choices, uncertainties, risks and measured versus hypothetical load. Add an optional model critic only after rule-based comparisons work. A second model can share the same error.
12. **Operations.** Learn Git branches, pull requests, pytest and GitHub Actions before Docker. Add Prometheus counters for events, parse errors, dropped records and optional model calls, plus latency histograms. Grafana can visualize them. Avoid labels containing paths or prompts. Runbook for a stale dashboard: inspect last sequence, verify watcher and queue, inspect parse errors, reconnect, rescan and mark the gap. Test restart and duplicate delivery.
13. **Domain lenses.** Define a lens with file patterns, parsers, detectors, comparison cards, questions and fixtures. Backend first. Web adds routes, UI state and accessibility. Android adds Gradle, manifest permissions and lifecycle. ML adds dataset versions, split leakage, preprocessing, model artifacts and metrics. Keep the same event and claim formats.

## What the agent does and what you can prove

A typical tool-using model receives instructions, a user request and selected context. It generates text or a tool call. The host may ask permission, runs a tool, returns a result and repeats. Retrieval, compression and model routing differ across products. The IDE displays only part of that process. An exposed progress message is evidence of what was displayed. It cannot prove the internal cause of a choice. Screenshots lose file identity, miss background changes and can capture credentials. Prefer structured events. A skill tells an agent how to produce a concise decision record. A hook runs at a supported lifecycle event. A plugin packages integration code. These solve different problems.

Example trace to implement and test:

    01 user prompt received -> proposed requirement list
    02 agent explicitly states "I chose PostgreSQL for transactions" -> captured statement
    03 dependency file adds psycopg -> observed driver declaration
    04 transfer function commits two writes together -> evidence for transaction use
    05 critic asks whether retries duplicate transfers -> challenge
    06 concurrent retry test fails -> observed test result, risk remains open

This is a fictional trace. If event 02 is missing, display "Original reason unknown". If 04 never occurs, the driver alone cannot establish atomic transfers.

Optional Claude exercise: copy decision-note/SKILL.md into .claude/skills/decision-note/SKILL.md in a trusted test project. Invoke /decision-note database after a change. Inspect the JSON manually before ingestion. This uses the host model and is separate from the free local lab.

## Decision cards to author yourself

|Signal|Possible fit|Credible alternative|What would change the answer?|
|---|---|---|---|
|Python handlers|Team familiarity and quick iteration|Go|Measured CPU cost and operational skills|
|FastAPI|Typed HTTP contracts|Django|Need built-in admin and integrated ORM|
|PostgreSQL|Relational constraints and transactions|SQLite or distributed SQL|Writer concurrency, regions and failure requirements|
|JWT|Independent token validation|Opaque sessions|Immediate revocation and trust boundaries|
|HTTP resource routes|Interoperable clients|gRPC|Internal streaming and schema needs|
|Redis|Repeated reads with tolerated staleness|No cache|Invalidation cost, hit rate and freshness|
|Uvicorn|ASGI application serving|Managed container runtime running ASGI workers|Who handles scaling and restarts? Compare deployment separately from server choice|
|New library|Existing tested functionality|Standard library|Maintenance, compatibility, license and actual usage|

A vector index retrieves similar embeddings. It answers "which help article resembles this question?" A ledger answers "did both entries commit exactly once?" For a support search feature, compare lexical search, PostgreSQL with pgvector and a dedicated vector service on recall, latency, filtering and operational cost. Store transactional truth in a suitable transactional system. Do not recommend a new database simply because it is fashionable.

## Mathematics notebook

Learn algebra, units, sets, graphs, probability, percentiles and basic linear algebra. Implement each formula in a five-line function and verify by hand.

* Ranking S(a) = Σ w_i s_i(a), weights nonnegative summing to 1 and scores in [0,1]. For simplicity and throughput weights 0.7 and 0.3, A=(0.9,0.5) scores 0.78 and B=(0.6,0.9) scores 0.69. Reverse the weights and B wins. Scores are illustrative preferences, never probabilities of intent. For lower-is-better metrics use (max-x)/(max-min) with fixed bounds and handle equal bounds explicitly.
* Graph traversal costs O(V+E) with adjacency lists. V counts nodes, E counts links. Earliest finish of task v is duration(v) + max finish of prerequisites, using 0 for an empty set. This assumes unlimited parallel resources and an acyclic graph.
* Little's law L = λW for a stable system. At 20 completed requests/s and 0.15 s mean time, average in flight is 3. At 200 and 2,000 requests/s it would be 30 and 300 only if mean time stayed constant. Never substitute p95 for the mean.
* Approximate pool utilization ρ = λqD/c, with q acquisitions/request, D mean seconds held and c connections. At 200 requests/s, q=1, D=0.04 and c=20, ρ=0.4. At 2,000, demand is four times capacity. This predicts overload under assumptions, not actual latency. Estimated capacity c/(qD)=500 requests/s ignores other bottlenecks.
* Eligible backend reads/s = reads/s × (1-hit fraction). 800 eligible reads/s at 75% hits leaves 200. Writes and uncached reads count separately. Nearest-rank p95 is sorted observation ceil(0.95n) counting from one.
* Test your own synthetic API under controlled load. Fix hardware, dataset, read/write mix and duration. Warm up, repeat each level three times, record achieved throughput, p50/p95/p99, failures, CPU, memory, pool waits and invariant violations. Stop on overload. Report failed targets honestly.
* Precision = TP/(TP+FP), recall = TP/(TP+FN), F1 = 2PR/(P+R). With 8 true hits, 2 false hits and 4 misses, P=0.80, R=0.667 and F1≈0.727. Report undefined denominators as unavailable. Measure evidence-line correctness and unsupported rationale rate separately.
* Optional semantic matching uses cosine similarity (a·b)/(||a|| ||b||) for nonzero vectors. Recall@k is relevant results in top k divided by all known relevant results. Similarity does not prove causality.
* Optional transformer study: tokens map to vectors. Attention(Q,K,V)=softmax(QKᵀ/√d_k)V. Q asks what to match, K describes available matches and V supplies weighted content. Next-token probability is softmax(logits), where p_i=exp(z_i)/Σexp(z_j). Training loss averages -log p(correct token). Attention values do not reveal a reliable human explanation of an agent's decision.

## Budget and continuity

Separate the coding agent's subscription, CodeLens cloud calls and local compute. CodeLens cannot increase the host quota. Local parsing, rules, graph updates and template quizzes need zero model tokens. A local LLM still uses tokens, memory, power and time. A host skill can consume subscription allowance. Unknown host usage must display "unavailable".

For priced APIs cost = (input tokens × input rate + output tokens × output rate)/1,000,000 when rates are per million. Account separately for cached input, tools or other billed units. At 100 reviews/day × 30 days × (600 input + 150 output) the total is 1.8M input and 450k output tokens. Reviewing only 10% cuts that to 180k and 45k. These are examples, not a subscription conversion.

Default cloud budget is zero. For opt-in calls reserve worst-case estimated cost atomically, enforce output limits, reconcile actual usage and reject calls when price or remaining allowance is unknown. Key cached explanations by sanitized facts, relevant requirements, rule, prompt and model versions. Batch once per meaningful change. Never resend the repo on every save. During quota failures keep capturing locally, mark pending explanations and require opt-in before paid retries. Never silently switch providers. A stopped host produces no new agent actions to explain.

## Research data and evaluation

Create 20 small repositories you control, five categories each, including unused imports, misleading comments, aliases, failed installs, replaced libraries and no-decision cases. Keep paired variants in the same split. Use 12 for development, four for tuning and four untouched for final evaluation. This is pilot evidence. Two reviewers label category, actual usage, supporting span, explicit reason if present and unknowns. Adjudicate disagreements. Compare keyword baseline, syntax rules and optional model. Report per-category results and failure examples. Preserve licenses and avoid publishing private prompts.

For learning outcomes, use two comparable tasks and counterbalance order across consenting volunteers. Grade identification, evidence, trade-off and verification each 0–2. Record score difference per student, median change and time. Repeat later without the dashboard to test retention. Report sample size and limits. Check university research requirements before recruiting.

No model training is needed for the MVP. CodeSearchNet provides code and documentation for retrieval practice, not ground truth about intent. If rules fail repeatedly, first try a TF-IDF plus logistic regression classifier on labeled examples. Split by repository. Only keep it if held-out performance improves without raising unsupported claims. Never train a model to guess private reasoning.

## Six two-week sprints

|Weeks|Study and implement|Exit demonstration|
|---|---|---|
|1–2|Python, Git, tests, requirements, architecture and consent|Rebuild lab, expose one false positive|
|3–4|AST, SQL, detectors, evidence revisions|Five categories with positive and negative fixtures|
|5–6|TypeScript, VS Code save listener, one agent hook|Live change, unknown actor fallback, duplicate test|
|7–8|HTTP, React Flow, replay|Click evidence, restart, replay a replacement|
|9–10|Comparison cards, quiz, report, synthetic load|Defend one choice and one rejected alternative|
|11–12|Evaluation, CI, runbook, demo recording|Offline viva, results table, limitations and reproducible setup|

Keep an SRS, component diagram, event schema and decision records in Git. Each record should include context, alternatives, evidence, decision, consequences and review trigger. Each sprint ends with a demo, test results and retrospective. Rotate roles only for a team. If time slips, cut 3D, training and additional hosts first.

## Primary references and practice datasets

- [VS Code workspace events](https://code.visualstudio.com/api/references/vscode-api#workspace) and [first extension](https://code.visualstudio.com/api/get-started/your-first-extension)
- [Claude Code hooks](https://code.claude.com/docs/en/hooks) and [skills](https://code.claude.com/docs/en/skills)
- [Codex hooks](https://developers.openai.com/codex/hooks/), [Cursor afterFileEdit](https://cursor.com/marketplace/hooks/afterfileedit), [Antigravity hooks](https://antigravity.google/docs/hooks/)
- [Python AST](https://docs.python.org/3/library/ast.html), [Tree-sitter](https://tree-sitter.github.io/tree-sitter/), [FastAPI tutorial](https://fastapi.tiangolo.com/tutorial/), [React Flow](https://reactflow.dev/)
- [PostgreSQL transactions](https://www.postgresql.org/docs/current/tutorial-transactions.html), [pgvector](https://github.com/pgvector/pgvector), [k6](https://grafana.com/docs/k6/latest/)
- [CodeSearchNet](https://github.com/github/CodeSearchNet) and [SWE-bench](https://www.swebench.com/) for issue-to-patch examples. Neither records the original agent's private reasoning.
