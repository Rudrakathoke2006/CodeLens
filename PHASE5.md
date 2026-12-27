# CodeLens 0.5 | Build and defend a technology choice

## First five minutes

Extract the whole ZIP. On Windows x64 use CPython 3.12 and Start-CodeLens.cmd. Alternatively run python live.py demo --open. Select Recommendations. The dashboard needs no model, account, package download or running database. Opening Reference is optional and requires the web. For an immediate offline example, open the bundled Phase5-demo.html in a browser.

For the extension, use VS Code → Extensions → Install from VSIX → CodeLens-0.5.0.vsix. Open one small trusted folder and run CodeLens: Start Tracking. The same browser dashboard opens. Older hooks reference the previous installation path. If using them, regenerate their commands using the Phase 4 instructions.

Start with a question: should a student ledger run inside a desktop application or on a shared server? In Database, inspect PostgreSQL and the source signal from account.py. Select SQLite and read its trade-off. Enable Embedded operation. SQLite becomes the only eligible option. Now also enable Server database. The example catalog contains no candidate satisfying both. Reset and move Setup simplicity to 55. PostgreSQL and SQLite tie. At 56 SQLite wins. Explain the change before reading the math.

## Follow the implementation in order

1. **Knowledge base**. A JSON object is a dictionary. Open knowledge.json and find Database. Each category has four criteria, three mandatory capability checks, four starting weights and three options. Each option has a name, ratings, flags, a signal, benefit, limitation, proposed experiment and a reference. Flags correspond by position to the gate labels. y means the catalog accepts the capability, n means it does not, ? means evidence is incomplete. When adding a criterion, update every ratings array and the weights. Numeric judgments are teaching assumptions. Technical references support specific background claims, not the assigned scores.
2. **Database comparison**. PostgreSQL, SQLite and MongoDB represent different persistence choices. Consider atomic updates, ownership of deployment, data shape and simultaneous writers. The demo uses a driver import as a clue. This cannot prove that a real database is connected. Database capability flags describe the listed conventional configurations only.
3. **Language comparison**. Python, Go and TypeScript are scored for iteration, type checks, deployment and concurrency. The gate about static checking refers to the normal language toolchain. Optional Python type checkers exist. A TypeScript check cannot validate untrusted runtime JSON by itself. No Go parser is bundled, so the Go card is comparison-only.
4. **Framework comparison**. Compare FastAPI, Django and Express. Automatic OpenAPI and admin gates refer to core features without adding plugins. A choice here does not automatically constrain the language tab. Check cross-category compatibility before combining choices. For instance, a Go backend cannot directly use a Python web framework.
5. **Suitability score**. Read ranking.js, function evaluateChoices. An array stores ordered values. map transforms each value. reduce sums the weights. For rating r from 1 to 5 and nonnegative weight w, contribution = 20 × r × w / sum(weights). Sum the contributions for the score. A score of 100 means all positively weighted ratings are 5. The minimum eligible score is 20. A score is not a percentage probability of success.
6. **Mandatory checks**. Before comparing scores, collect unmet and unknown required gates. Either prevents ranking. Requiring a dedicated queue worker under Architecture leaves Web + worker eligible, excludes the monolith and flags Microservices for review. A topology does not guarantee queue use. If no candidate survives, revisit the requirements or enlarge the catalog. Zero total weight produces no recommendation. Exact ties remain visible. The list sorts full precision before displaying one decimal.
7. **Weighted matrix**. Open recommendations.js. defaults copies arrays so changing a scenario does not mutate the source catalog. A slider changes relative importance. A cell changes a technology rating. Ratings of 1, 3 and 5 mean weak fit, adequate fit and strong fit under the scenario. Use 2 or 4 between these anchors. Priority shares renormalize after every edit. A 40 slider value only means 40 percent when all sliders sum to 100. Reset restores just this category. Reload restores all defaults. Edits stay in memory and are not exported.
8. **Alternative architecture**. Compare a modular monolith, web plus worker and microservices. A single deployment may simplify a small team’s operations. Long jobs may benefit from a queue if retries are safe. Independent deployment requires service ownership and failure handling. These options are illustrative patterns that can overlap in reality. The scanner does not infer a distributed architecture from a directory name.
9. **Interactive charts**. Each score is a stacked bar. Segment width equals the contribution in points out of 100. Color identifies the criterion. Gray space is the unearned portion. Use the matrix as the numeric alternative. Select any row, even a rejected one, to review its trade-offs. Changing a weight returns inspection to the leader.
10. **Evidence**. signals checks file languages and exact import roots in the selected scan. An import matches a package or a submodule. Names with similar prefixes are ignored. The scan number, path and line are distinct from authored engineering advice. Matching a package does not boost its score. That would reward a decision simply for already being present. Replay changes evidence while preserving current priorities. A source link opens manually. Never attribute an inferred explanation to an agent.
11. **Sensitivity analysis**. sweep enumerates all 101 integer values for one raw weight, keeps other raw weights and gates fixed, recalculates the winner, then compresses adjacent identical results into intervals. Click a band to try its midpoint. The label Current marks the interval containing the current setting. This is one-factor analysis. It does not explore all simultaneous changes.
12. **Offline delivery**. presentation.py reads local CSS, JavaScript and catalog files, encodes catalog data and embeds them into dashboard.html. live.py serves the assembled page. export.py creates an HTML copy with recorded analysis data and default recommendation settings. Run python export.py demo report-local.html to choose an output path. Keep private snapshots local. A snapshot can contain project metadata, Git statistics and agent receipts. The Phase5-demo file is generated from the bundled fixture with a fresh temporary data directory.

## Work through the calculation by hand

|Criterion|Weight|PostgreSQL|SQLite|MongoDB|
|---|---:|---:|---:|---:|
|Relational modeling|40|5|5|2|
|Setup simplicity|20|3|5|3|
|Concurrent writes|30|5|2|4|
|Flexible documents|10|4|2|5|

PostgreSQL = 20 × (40×5 + 20×3 + 30×5 + 10×4) / 100 = 90.
SQLite = 20 × (40×5 + 20×5 + 30×2 + 10×2) / 100 = 76.
MongoDB = 20 × (40×2 + 20×3 + 30×4 + 10×5) / 100 = 62.

PostgreSQL’s contributions minus SQLite’s are 0, −8, +18 and +4. The net lead is 14. Replace setup weight 20 with x. The gap is 20 × (110 − 2x) / (80 + x). Solve 110 − 2x = 0 to obtain x = 55. Its normalized share is 55/135, about 40.7 percent. This is a breakpoint in an illustrative model, not a measured engineering threshold.

For N options, C criteria and G requirements, evaluating checks and ratings costs O(N(C+G)). Sorting adds O(N log N). A sweep repeats this 101 times. Evidence matching additionally traverses scanned files and imports. No machine learning training is involved.

## Reproduce and extend

Run node --test test_ranking.js with a recent Node.js installation. Run python -m unittest -v for the backend. For python check_ui.py install Playwright and use local Edge or Chrome. The browser test exercises live interactions, narrow and desktop screens, architecture and timeline regressions and an offline export. Use python package_release.py to rebuild after generating the included preview images. Native dependencies in vendor target Windows x64 CPython 3.12.

Lab assignment: propose another database. Choose a documented capability, mark any unsupported assertion as unknown and provide a verification experiment. Add its row to knowledge.json and adjust the three-option fixture expectations in test_ranking.js and check_ui.py. Before changing any number, write down a measured reason or state that the rating is an assumption. Record the workload, hardware and repeated measurements in your engineering notebook. A change in ranking is informative only if the scoring rationale survives review.
