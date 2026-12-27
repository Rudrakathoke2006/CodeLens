# CodeLens 0.6 | Requirements to evidence

## Start with one question

Can you trace what a stakeholder asked for to the code that might implement it and to the test that would settle the question? A static match is an investigation lead. Only an appropriate test or review can establish that a requirement is satisfied.

Extract the entire ZIP. Open Phase6-demo.html in a browser to try it without a server or internet connection. For live analysis on Windows x64 CPython 3.12 use Start-CodeLens.cmd or python live.py demo --open. Use python live.py "C:\Projects\learning" --open for another trusted folder. For VS Code install CodeLens-0.6.0.vsix, open one trusted local folder and run CodeLens: Start Tracking. See PHASE4.md for optional agent hooks. Regenerate old hook commands after updating.

A folder named demo starts with an editable example. Other folders start blank. Choose Load example followed by Analyze brief to use the sample. CodeLens does not read private agent prompts. It processes the English text you enter locally in the browser. One sentence per requirement gives the best results. Stay under 6,000 characters and 100 clauses. Do not paste credentials or customer data. Export the SRS before reloading. Your edits and baseline are in memory only. A downloaded SRS is a text document, not a project backup.

## First lab

1. Read the six clauses in the sample and predict which ones a static parser can locate. Select a row to see its initial type, priority, original clause and proposed verification plan.
2. Open Validation. Read the warning about fast responses. Ask what workload and percentile matter. Open Impact and choose Set baseline.
3. Return to Register. Edit R05 to "At 100 requests per second, p95 latency must stay below 250 ms." Set Type to Quality and Priority to Must. Replace the plan with "Replay the agreed workload for 15 minutes after warmup. Record p95 and errors." Save requirement. Use the editor to change an existing ID. Replacing a sentence directly in the brief creates a removal and an addition instead.
4. Open Impact. R05 should appear as edited. This change improves testability. It cannot establish that the endpoint meets the target. Traceability still needs real measurements.
5. In Decision weights inspect the proposed boosts. Apply Database, examine the new scores in Recommendations, then return to Requirements. This is a deliberate transfer. Later changes do not silently overwrite your matrix.
6. Export SRS. Open the downloaded plain text and find R05, its original source, edited text and test plan. Compare it with example-SRS.txt, which comes from a separate browser test that edits R01.

## Implementation from first principles

**1. Natural-language processing.** requirements-engine.js exposes RE, a group of pure functions. extract receives a string, prior records and an ID high-water mark. A regular expression is a pattern for locating text. The engine splits lines, sentence boundaries, some commas and selected conjunctions. It preserves common decimal points and thousands separators. A Set of lowercase strings removes duplicates. Each exact source match can retain its edited record. R01 is a stable identifier within a tab, not an array position.

**2. Functional behavior.** classify looks for topic cues such as accounts, refunds and login. A functional statement describes a behavior that a user or another component can observe. The engine proposes a verification task for each known topic. For example, review both permitted and rejected identities for login.

**3. Quality constraints.** Latency, throughput, availability and security describe how the system should behave. These are labeled Quality. A technology choice is labeled Constraint. An unrecognized statement goes to Review. A quality target needs measurements or policy evidence. The engine deliberately does not claim static quality coverage just because a file exists.

**4. Categorization.** The topics array is ordered. The first matching rule supplies one topic and the initial type. That makes overlapping cues predictable, but mixed statements can hide a second intention. Separate "Accept transfers" from "Respond within 200 ms." Type and priority remain editable. Saving an edited statement recalculates its topic, preserves the selected type and priority, and uses the verification text in the editor. Review that plan after changing topics.

**5. Ambiguity.** issues looks for vague adjectives, missing latency units or percentiles, an unspecified availability window and unclear concurrency. A requirement for 10,000 users could describe total registered users, simultaneous sessions or requests per second. These are different loads. The rule warns instead of inventing a target.

**6. Missing information.** evaluate asks a short checklist about identity, latency and downtime. Payment briefs can trigger a duplicate-request question. These are questions for the stakeholder. They do not create obligations or alter the coverage denominator. The checklist is intentionally small and may be irrelevant to some domains.

**7. Priority.** Must, Should and Could are suggested from modal verbs or a default Should. Excluded is an explicit scope choice. A phrase like "must not" is a prohibition that stays in scope for review. Negation rules are conservative and imperfect. A phrase such as "no downtime" deserves a manual check. An excluded requirement does not contribute to the weighting or coverage denominator.

**8. Decision weights.** Priority is mapped to a raw boost of 30, 20 or 10 for Must, Should or Could. For a criterion j the suggestion is min(100, default[j] + sum of applicable boosts). Payment requirements boost relational modeling and local transactions. Account requirements boost relational modeling. Capacity boosts concurrency tooling. Explicit concurrent writes can boost database write concurrency. See boosts and pairs in evaluate. These are transparent, editable teaching heuristics. Review every adjustment. A high requirement priority is not a Phase 5 mandatory capability gate.

Worked example: starting database weights [40,20,30,10] plus two Must requirements for accounts and payments yield [100,20,30,10]. The normalized first share is 100/160 = 62.5%. Applying Database replaces that category’s four weights and preserves your existing eligibility checks and technology ratings. The Phase 5 formula then computes 20 × sum(weight × rating) / sum(weight). See PHASE5.md for the derivation.

**9. Technology checks.** A small compatibility table expects a Python service for FastAPI or Django and a JavaScript or TypeScript application for Express. An explicit Go and FastAPI pairing raises a review prompt. Components in different services may legitimately use different stacks. Additional rules warn about conflicting inclusions and exclusions and SQLite writer contention. Absence of a warning does not establish compatibility. This is no substitute for dependency resolution or version testing.

**10. Traceability.** The Python backend and Tree-sitter create source facts. The browser compares functional topic cues and words against route paths, symbols, table names and selected authentication dependencies. A supported language or driver import can support a constraint. Each link includes path, line, description and a file revision. Click the line to open the file graph. A match is a candidate. A guard named verify_user can be an unimplemented stub, as it is in this demo.

**11. Coverage.** Let A be in-scope rows and L be rows in A with at least one candidate link. Coverage = 100 × |L| / |A|. Count a requirement once even with ten links. The sample has four linked rows out of six, rounded to 67%. Empty scope displays a dash. This is not acceptance rate, test coverage or completion. A partially matched multi-technology requirement still counts once. Split compound requirements for finer measurement.

**12. Validation dashboard.** requirements-view.js generates the register, issue groups, traceability list, decision proposals and impact views. The product brief is a draft until Analyze brief is pressed. Save each row before leaving its editor. Export uses the analyzed brief and saved records. requirements-view.css controls spacing, contrast, the coverage ring and mobile stacking. presentation.py assembles these local assets for both live and offline use.

**13. Change impact.** A baseline is a snapshot of the reviewed requirements and evidence at a specific scan. impact compares IDs, text, type, priority, plan and evidence. It reports Added, Removed, Edited or Evidence changed and lists affected candidate files. File digests are deliberately coarse. Editing even a comment in a linked file can prompt review. Changing the replay slider changes the evidence scan. Requirements themselves are not stored in Git or replay history. Replace baseline only when ready to start a new comparison.

**14. SRS generation.** report builds a plain-text Software Requirements Specification draft. The browser saves it using a Blob and a temporary object URL. It includes the original brief, register, verification tasks, evidence, unanswered questions, suggested weights and changes. Approval remains pending. The report is not a certified standard-compliant SRS. Treat the file as private because it contains the brief and local project metadata.

## Engineering and testing

Read requirements-engine.js first, then requirements-view.js, then presentation.py and check_ui.py. No API key or training dataset is needed. Let R be the number of rows and F the number of candidate facts. Trace matching is roughly O(R × F) for fixed-size strings. Baseline comparison currently uses repeated searches, giving O(R²) worst-case time. An ID map could reduce this for larger projects.

Run node --test test_requirements.js test_ranking.js and python -m unittest -v. Git is required for the temporary repository test. For UI tests install Playwright separately and use local Edge or Chrome, then run python check_ui.py. Tests exercise synthetic inputs, not your actual project or real paid agent conversations. Run python package_release.py to build a ZIP and VSIX. The example and preview files should be generated from the public demo fixtures only.

Exercise: add a shipping topic. First write a failing test for "Users must track a shipment." Supply a keyword rule, verification plan and evidence cue. Create a route named /shipments in a scratch copy. Demonstrate a true link and a misleading one, then explain why a person still needs to confirm the match.
