# Phase 16 • From a prompt to verifiable evidence

## 1. Start with the offline demo
Extract the entire ZIP. Open Phase16-demo.html in a modern browser. In Validation lab select External validation. Each row compares the expected declaration with the actual result. The demo contains saved evidence. To observe new work, use Python 3.12 on Windows x64 and run `python live.py demo --open` in the extracted CodeLens directory. Install CodeLens-0.16.0.vsix via Extensions → Install from VSIX in VS Code.

## 2. Connect one agent at a time
Install the official Claude Code and Cursor Agent command-line clients. An editor installation alone may lack its CLI. Run these commands separately. Skip login when status is ready. Complete authentication in the vendor's own interface. Never put keys into a prompt or this repository.

```
python connect16.py claude status
python connect16.py claude login
python connect16.py claude probe
python connect16.py cursor status
python connect16.py cursor login
python connect16.py cursor probe
```

Probes and real tasks use the provider's allowance and may incur charges. The probe makes a temporary project and asks for one randomly named file. It checks three independent signals. The process must exit successfully, the file must contain sample = 16 and the adapter must report that filename. A missing signal fails the probe. Both clients required sign-in on the development machine. Simulated client tests cover the adapter logic. A successful authenticated edit remains to be demonstrated for each.

## 3. Track an actual task
Use a disposable trusted project, preferably under version control. Review changes before committing. Run `python connect16.py cursor run --project "C:\Projects\Demo"` or replace cursor with claude. Enter a small edit when prompted. The task goes to the selected provider. This tracks runs started through the connector. It cannot see arbitrary private IDE sessions or hidden reasoning.

Read connect16.py from main to invoke, then native15.py. The launcher checks availability, runs the client and processes its events. The adapter translates provider-specific messages into a common record. The viewer can then link observed actions to files. A changed file establishes what changed. Treat a proposed reason as an inference unless the agent explicitly supplied it. See PHASE15.md for earlier integrations.

## 4. Reproduce the external evaluation
Use a separate copy because rerunning writes external-results.json. In a fresh Python environment run the following. Allow disk space for model downloads and a network connection for package retrieval.

```
python -m pip install torch transformers sentence-transformers
python model_setup.py --qwen
python -X utf8 external16.py
```

Read external16.py for the questions, pinned package hashes and scoring. The experiment reads selected Python source files from Flask, Requests and Click without importing those packages. Python's syntax tree supplies the declaration line. Retrieval ranks passages and the local model selects evidence. A hit requires the expected path and line. For example, a reference inside a function can be relevant while still missing its declaration.

Accuracy = exact hits / questions. Keyword first place scored 8/18, hybrid top-three coverage 15/18, final selection 11/18. Coverage measures whether a correct option was available. It cannot be compared directly with first-place accuracy. Named queries scored 9/9 and descriptions 2/9. This is an external-source experiment designed by the project team. Independent reviewers and a fresh unseen question set are still needed for an independent audit. Local inference uses tokens and compute but requires no hosted model quota.

## 5. Check and present
Run `python -S -m unittest -q` and `node --test test_reason.cjs test_study.cjs test_requirements.js test_sidebar.cjs test_ranking.js`. See .github/workflows/validate.yml for the platform matrix. Open CodeLens-Report.docx to fill in student, institution and supervisor details. Export a fresh PDF after editing. In your viva show one correct result, one missed declaration and the difference between a real edit receipt and a simulated test.
