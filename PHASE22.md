# CodeLens 0.22.0 • Release candidate

## 1. Install or explore
Extract the complete ZIP. Open Phase22-demo.html for recorded results without installing Python. Select Validation lab > Everyday language. Expand any question to compare citations.

For live work use 64-bit Python 3.12 and VS Code on Windows x64. Install CodeLens-0.22.0.vsix via Extensions > … > Install from VSIX. Reload, open one trusted local project and select CodeLens: Start Tracking. The dashboard uses loopback. The bundled academic report covers Phase 16 and later phase guides document the changes. No public hosting is required.

## 2. Compare the search modes
Built-in retrieval works offline without downloading models. MiniLM is optional. In PowerShell create an environment using Python 3.12 and cache the model once.

    python -m venv .venv
    .\.venv\Scripts\python.exe -m pip install sentence-transformers
    .\.venv\Scripts\python.exe -c "from sentence_transformers import SentenceTransformer; SentenceTransformer('sentence-transformers/all-MiniLM-L6-v2',trust_remote_code=False,device='cpu')"
    (Resolve-Path .\.venv\Scripts\python.exe).Path

Copy the printed executable path into the user setting buildExplorer.pythonPath. Reload the editor, start tracking again, and choose MiniLM retrieval with extractive answers. Check the provider label. Older snapshots, a missing model or a project above the 4,096-entry semantic cache limit may use lexical evidence. Model weights are separate. Local inference consumes CPU and memory. External agent tasks may use paid allowances.

## 3. Follow a request through the code
Consider “Turn a Python object into a JSON string.” The earlier question filter could skip description ranking when the request lacked a particular question word. semantic20.eligible now recognizes common question forms and requests of at least four words. It excludes route, table, import, caller, rationale and negation patterns that need other evidence. These are heuristics. An ambiguous request can still be routed incorrectly.

describe19.py normalizes related verbs and ranks documentation words, identifiers and module names. Rare matches receive higher weight. semantic20.py compares a normalized question vector with each cached description vector. Their dot product is cosine similarity. Candidates below 0.24 are dropped. The ranking score uses 0.65 × similarity × type preference + 0.35 × lexical score. A class request discounts functions, for example. rag.py returns a bounded set of citations. This change improves which questions reach the ranker. No model weights were retrained.

## 4. Read the evidence
The 24 new internal questions cover argparse, json, shlex, subprocess, uuid, html and functools from CPython 3.12.6. One scan contains all seven modules. The baseline used the previous implementation before edits. A correct first citation must match symbol, file and line. The built-in result rose from 4/24 to 12/24. MiniLM rose from 7/24 to 14/24. All 48 new results reproduced on a separate run. The earlier 20 questions retained 11/20 built-in and 16/20 MiniLM. Do not compare the 80% on that earlier set with 58.3% on this different question set as a trend. Ten new MiniLM answers still missed. This small internally authored test does not establish accuracy across languages, independent review or training-data independence.

With MiniLM installed run python -X utf8 evaluate22.py repeat.json in a copy. Compare it with results22.json. The script requires a new output name. To reproduce baseline22.json place evaluate22.py beside the Phase 21 source files and run it there. The JSON files record source hashes, prompts, expected targets and first citations.

## 5. Connect Claude Code or Cursor
Choose a disposable trusted folder. Use either the IDE hook or native CLI stream for a session. Combining both may duplicate events. Install the provider separately. Sign in privately with the vendor. Never put tokens in chat or in a tracked project.

In Agent Tracking Setup choose Claude or Cursor. Review the JSON, then choose Create hooks for missing settings. For generated files from an older VSIX, Refresh version path accepts only an otherwise unchanged CodeLens configuration. It saves a sibling .bak and replaces the versioned settings atomically. If the interpreter changed or the settings have custom entries, merge the CodeLens commands manually instead. Keep settings and backups out of Git. These hooks run local Python even after closing the dashboard. To disconnect remove only the CodeLens entries. Restart the provider after updating hooks.

In Connect Agent choose Verify an IDE edit. Give the displayed request to the selected agent. A fresh edit receipt and the correct file must arrive within 180 seconds. Review and remove the temporary file. Path redaction or paused capture prevents this test. For CLI tests run python connect16.py claude login followed by python connect16.py claude probe and repeat with cursor. Custom executable settings are buildExplorer.claudePath and buildExplorer.cursorPath.

The Explorer sidebar polls /summary every three seconds while visible. live.py reuses scan totals when the scan ID stays unchanged, while independently querying the most recent hook or stream receipt for each provider. The row tooltip shows the last recorded event in UTC. This is historical evidence, not a connection indicator. Synthetic inputs tested event processing. Authenticated editing was not established on the development machine.

## 6. Validate and distribute
From a clean extracted Windows copy run python -S -m unittest -q and node --test test_reason.cjs test_study.cjs test_requirements.js test_sidebar.cjs test_ranking.js. Run python check_validation.py with Playwright and Edge. See .github/workflows/validate.yml for the CI matrix. Rebuild with Node 24, npm install --prefix ../vsce18 --ignore-scripts --no-fund --no-audit @vscode/vsce@4.1.1 and python package_release.py.

Run python publish22.py for offline package checks. It compares the target, publisher, manifest fields, editor code and selected runtime files, and rejects duplicate ZIP names. This does not establish publisher ownership. The manifest identifies codelens-student. Confirm your real publisher ID and review licensing and privacy before publishing. If the ID differs, update extension/package.json and rebuild and retest the VSIX. Sign in privately using npx --yes @vscode/vsce@4.1.1 login YOUR_PUBLISHER_ID. Run python publish22.py --publisher YOUR_PUBLISHER_ID to verify access. Adding --publish submits a public release. Check the live listing and install from it afterwards. No Marketplace release is claimed.
