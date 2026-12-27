# Decision lab | Phase 11

## First experiment

Extract the whole ZIP. Open Phase11-demo.html and choose Decision lab in the workspace sidebar. For your own project use Windows x64 with Python 3.12. From PowerShell in CodeLens run the following, replacing demo with a quoted folder path if needed.

    python live.py demo --open

Use the address printed by the terminal. Close and reopen Decision lab after a new scan. The lab reads the latest scan at opening even when replay shows an older one. Changing categories resets controls and your interview draft. Export before switching. For VS Code use Extensions, Install from VSIX and CodeLens-0.11.0.vsix.

Choose Database. Inspect the ranking, then select Embedded operation. The catalog now admits SQLite. Add Server database. The combination excludes every entry because the catalog describes deployment modes independently. An empty result tells you to revisit constraints or expand the catalog. Reset and change Setup simplicity under What if to see the decision boundary. The selected criterion controls the sensitivity experiment. Move its left-hand slider to change the actual ranking.

## Code walkthrough and the fifteen capabilities

Start with one file in demo. The earlier scanner produces structured data about declarations and imports. Follow the button in studio/main.tsx to the reason-open event. presentation.py bundles reason.js and reason.html alongside knowledge.json and ranking.js for both live and offline pages. Pure functions calculate outcomes. The dialog renders them and sends an optional interview request only after a click.

1. **Decision knowledge graph.** An entity is an object such as a file, endpoint, pattern or technology. A relationship connects two entities. In Evidence graph, follow the source and line to the detected declaration, then use the pattern button to open the corresponding decision category. The lower rows link catalog signals to options and results. This is a derived graph held in memory. The display limits example rows for readability. Reports include the complete detected list.
2. **Contextual recommendations.** Reason.defaults starts with relative priorities 30, 30, 20 and 20. SQL table evidence shifts Database to 50, 15, 25 and 10. HTTP endpoints emphasize framework contracts. A possible queue dependency emphasizes background work. Language uses the general defaults. These preferences are assumptions you can challenge.
3. **Pattern detection.** Reason.inspect reads HTTP routes, SQL tables and selected queue or messaging imports. A Celery import is a reason to investigate workers. It does not establish that one runs in production. Deployment boundaries require additional evidence.
4. **Multi-criteria analysis.** Open knowledge.json. Database, Language, Framework and Architecture each contain three options, four criteria and three hard constraints. Ratings between one and five are editorial judgments. Inspect reason, limit and test for each option. Extend the catalog only after testing how new ratings affect decisions.
5. **Weighted selection.** evaluateChoices computes 20 times the sum of rating times weight divided by total weight. For PostgreSQL with ratings 5,3,5,4 and the SQL defaults the calculation is 20 × (250 + 45 + 125 + 40) / 100 = 92. This is a fit score. Doubling all weights leaves the result unchanged when values stay in range. Zero total weight gives no ranking. Ties remain unresolved.
6. **Counterfactuals.** What if repeats the calculation for every integer from zero through 100 on the selected criterion while holding the other priorities and constraints fixed. Consecutive values with the same leaders become a band. Compare the scan defaults and edited outcome. This is a preference experiment, not a simulated production deployment.
7. **Compatibility.** A mandatory feature must have a yes in the option flags. An unknown or negative answer blocks the option. This checks catalog capabilities only. Package version conflicts, dependencies across categories and actual deployment compatibility need separate testing.
8. **Evidence-based explanations.** signals matches exact language labels or imported module roots. An import can be unused. An absent signal can reflect incomplete scanning. A recommendation describes what fits the selected criteria. Only an explicit recorded explanation can establish the agent's stated reason.
9. **Confidence proxy.** Ranking stability equals 100 times the count of trials in which the current winner wins alone divided by 101, rounded to an integer. A tie has no unique winner. High stability can result from strict constraints and says nothing about rating accuracy. Repeat on several criteria.
10. **Local interview.** Enter your defense in Interview. Ask local model uses the live /coach endpoint, an existing local Ollama service at 127.0.0.1 port 11434 and a locally installed generation model that fits the memory estimate. The browser submits the scoring brief and answer. No model is bundled. The offline page provides a fixed follow-up instead. The local model uses compute and inference tokens. No paid provider is called by this feature.
11. **Semantic feedback.** coach.py requests feedback, concerns and one follow-up in JSON. It asks the model to consider paraphrases and negation. This is qualitative, unvalidated feedback. Read it against the catalog. With no suitable model the deterministic check remains available and does not claim to understand meaning.
12. **Contradiction checks.** Check reasoning looks for explicit claims about compatibility, leadership, adoption and file references. Try PostgreSQL meets all requirements after checking Embedded operation. Try Read nonexistent.py. The rules can miss paraphrases and flag a denial incorrectly. No alert never proves a statement true.
13. **Architecture decision record.** Draft ADR downloads Markdown containing context, proposed decision, consequences, validation and alternatives. When no winner exists, the draft defers the decision. Review it with the team before accepting.
14. **Explainable visuals.** Each bar segment shows one criterion's contribution to the score. Expand a row to see its numeric breakdown. Read the adjacent text for the costs and a concrete experiment. The What if colors distinguish ranges, with text labels beneath.
15. **Comparison report.** Compare downloads a Markdown matrix of raw ratings, weighted results, constraints, trade-offs, sensitivity bands and evidence. Both downloads may reveal internal paths. Keep them private. They exclude the interview draft.

## Viva exercise

Explain why PostgreSQL can score 92 and still be excluded. Demonstrate the embedded constraint. Ask whether a vector database would be better. First establish that similarity retrieval is required. The current database catalog lacks a vector-search criterion. A responsible answer identifies the missing requirement, proposes a representative retrieval experiment and avoids ranking unsupported options. Compare recall, latency, write cost and operations before adding ratings.

## Tests and maintenance

The prebuilt ZIP needs no npm installation to run. See PHASE8.md for browser prerequisites. Run these from CodeLens.

    npm.cmd --prefix studio ci
    npm.cmd --prefix studio run build
    python -S -m unittest -q
    node --test test_reason.cjs test_study.cjs test_requirements.js test_sidebar.cjs test_ranking.js
    python check_reason.py
    python check_studio.py
    python check_lab.py
    python check_study.py
    python check_ui.py
    python package_release.py

The model adapter tests simulate JSON and missing models. To evaluate real feedback, connect a local model and compare several correct, negated and unsupported answers against a human instructor's review. This release has no measured model accuracy.
