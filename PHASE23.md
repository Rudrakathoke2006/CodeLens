# CodeLens 0.23.0 • Search and live hook diagnostics

## 1. Install or explore
Extract the whole ZIP. Open Phase23-demo.html for a recorded demo and choose Validation lab > Transfer test. For live work install Python 3.12 x64 on Windows, open VS Code or Cursor, choose Extensions > … > Install from VSIX and select CodeLens-0.23.0.vsix. Reload the editor and open one trusted local project folder. Start Tracking launches the local dashboard. No hosting or API key is required for built-in search. The Word and PDF reports cover Phase 16. Subsequent phase guides document the changes.

## 2. Connect an agent
Use a disposable trusted project first. Choose Agent Tracking Setup, select Claude or Cursor and inspect the generated commands. Create hooks writes missing files. Refresh version path backs up unchanged CodeLens settings and updates an old installation path. Merge custom settings manually. Keep settings and backup files out of Git. Hooks invoke local Python even when the dashboard is closed. Remove the CodeLens entries to disconnect. Restart the provider after changes.

The Explorer sidebar polls /summary every three seconds while visible. live.py now reads the expected project settings with verify21.setup on every poll. The scan totals remain cached until the scan ID changes. Each provider has a separate latest receipt. A configured hook confirms a matching edit command exists. A historical receipt shows past activity. Neither establishes current sign-in. Missing or malformed settings are shown even if previous events remain in SQLite.

Use Connect Agent > Verify an IDE edit. Submit its temporary request to the selected provider in that project. The check requires the correct file and a matching new provider receipt within 180 seconds. Inspect and remove the test file. Paused capture and redacted paths prevent a match. Avoid simultaneous hook and stream tracking for one session.

For a separate CLI test use python connect16.py claude login and python connect16.py claude probe, then repeat with cursor. Custom user settings buildExplorer.claudePath and buildExplorer.cursorPath select installed clients. Tasks can use provider credit. Do not include secrets in chat or CLI arguments. During release testing the real Claude client emitted SessionStart, UserPromptSubmit and SessionEnd before a login failure. Cursor reported an authentication error. Neither completed a verified live edit.

## 3. Choose search
For optional MiniLM create a Python 3.12 environment with these PowerShell commands.

    python -m venv .venv
    .\.venv\Scripts\python.exe -m pip install sentence-transformers
    .\.venv\Scripts\python.exe -c "from sentence_transformers import SentenceTransformer; SentenceTransformer('sentence-transformers/all-MiniLM-L6-v2',trust_remote_code=False,device='cpu')"
    (Resolve-Path .\.venv\Scripts\python.exe).Path

Set buildExplorer.pythonPath to the printed executable in user settings and reload. Start a new scan, choose MiniLM retrieval and extractive answers, then inspect the actual provider and citations. Weights download separately. Local inference uses CPU and memory. The 4,096-entry semantic cache is process-local. Missing or evicted descriptions may trigger lexical fallback. Treat project history as sensitive.

## 4. Understand ranking
live.py parses Python source without running the scanned project. describe19.py groups related verbs and indexes class base names with documentation terms. semantic20.py embeds the name, declaration kind and up to 280 characters of documentation. It discounts unrequested private names and slightly boosts classes when their names share a word with a class or exception query. The hybrid score uses 0.68 × cosine similarity × declaration preference + 0.32 × lexical score. These weights rank candidates and do not indicate certainty. Exact identifier lookup retains priority. No neural weights were trained.

## 5. Reproduce and interpret the research
All questions require the correct first cited module, declaration and line. The development set includes threading, logging, asyncio tasks, socket servers, unit test suites and text wrapping. Its 20 questions influenced changes. Built-in search went from 10 to 13 hits and MiniLM went from 15 to 16. An earlier shortened-documentation experiment gave 12 MiniLM hits and was discarded.

A separate 17-question internal transfer set covers copy, pickle, traceback, weakref, string and platform. Built-in went from 5 to 6 hits. MiniLM stayed at 10. This does not demonstrate a general semantic accuracy gain. On the previous Phase 22 questions built-in changed from 12 to 11 of 24 and MiniLM stayed at 14. Do not pool these sets or claim independent external validation. A larger blinded multi-language study remains outstanding.

With the model cached and CPython 3.12.6 run python -X utf8 evaluate23.py repeat.json and python -X utf8 transfer23.py repeat-transfer.json. Supply new filenames. Compare the results with results23.json and transfer-new23.json. For the baselines run the same scripts beside the Phase 22 sources. baseline23.json and transfer-old23.json store the earlier outputs. prior23.json stores the replay of evaluate22.run for both local and minilm.

## 6. Validate and distribute
On Windows in the extracted ZIP run python -S -m unittest -q and node --test test_reason.cjs test_study.cjs test_requirements.js test_sidebar.cjs test_ranking.js. With Playwright and Edge run python check_validation.py. See .github/workflows/validate.yml for the platform jobs. Windows CI also produces a separate VSIX artifact. This does not publish it to the Marketplace.

To rebuild with Node 24 run npm install --prefix ../vsce18 --ignore-scripts --no-fund --no-audit @vscode/vsce@4.1.1 and python package_release.py. Run python publish23.py to inspect the release offline. It checks package integrity, manifest, publisher consistency and key runtime files. Verify control of codelens-student or change extension/package.json to your real publisher ID and rebuild and retest. Review licensing and privacy before public release. No new license was assigned. Sign in privately with npx --yes @vscode/vsce@4.1.1 login YOUR_PUBLISHER_ID. Run python publish23.py --publisher YOUR_PUBLISHER_ID to verify access. Adding --publish submits the release publicly. A clean install from the listing would then be needed. Public publication remains pending.
