# CodeLens 0.20.0 • Local search and IDE tracking

## 1. Start
Extract the ZIP. For a recorded demonstration open Phase20-demo.html and choose Validation lab > Unfamiliar questions. To track a project use Windows x64, Python 3.12 x64 and VS Code. Choose Extensions > … > Install from VSIX, select CodeLens-0.20.0.vsix and reload. Open a trusted local folder and choose CodeLens: Start Tracking. The dashboard runs on loopback. It does not require public hosting. Keep local project history private. The academic Word and PDF report covers Phase 16. Read the later phase guides for subsequent changes.

## 2. Enable semantic retrieval
The built-in search works without model downloads. MiniLM is optional. For a separate environment run the following in PowerShell with Python 3.12 installed.

    python -m venv .venv
    .\.venv\Scripts\python.exe -m pip install sentence-transformers
    .\.venv\Scripts\python.exe -c "from sentence_transformers import SentenceTransformer; SentenceTransformer('sentence-transformers/all-MiniLM-L6-v2',trust_remote_code=False,device='cpu')"
    (Resolve-Path .\.venv\Scripts\python.exe).Path

The initial download needs internet access. Copy the resulting Python executable path into buildExplorer.pythonPath in VS Code user settings and reload the editor. Start tracking again. In the live question panel select MiniLM for retrieval and extractive answers. Ask about a Python function by behavior. Check the provider label and verify the citation. MiniLM inference uses local CPU and memory. It does not require a hosted text generation API. Vendor agents use their own subscriptions.

## 3. Follow the code
1. live.py and describe19.py parse the Python syntax tree. Each declaration has a name, path, line and category. Documentation words are normalized for case, inflection and common abbreviations. The built-in ranker weights rare matching terms and considers the filename and declaration type.
2. semantic20.py takes the declaration name and up to 450 documentation characters. A content digest identifies the text. Two in-memory caches hold up to 4,096 descriptions and 4,096 vectors. Fingerprints and IDs can appear in scan history. The raw excerpts and MiniLM declaration vectors from this new index are not written to the scan. Treat all metadata as sensitive.
3. rag.py preserves direct identifier lookup. For eligible descriptive queries in MiniLM mode, the first search embeds missing descriptions in batches of 64. The normalized 384-component query and declaration vectors have a dot product equal to their cosine similarity. Candidates below 0.24 are discarded. The score is 0.78 times similarity plus 0.22 times the lexical shortlist score. Nested declarations receive a 0.95 multiplier. Up to six candidates enter the citation budget. The score is a ranking heuristic, not a calibrated probability.
4. When a snapshot is missing cached descriptions, exceeds capacity or lacks a model, the dashboard can use lexical evidence. Older generic retrieval paths retain their 1,500-fact cap. Use a smaller project folder if needed. Local history, cache space and first-query latency matter in large projects.

## 4. Reproduce the experiment
The same 18 handwritten questions and six CPython 3.12.6 modules were used for all runs. glob, tempfile, pathlib, zipfile, configparser and queue were scanned together. The baseline was recorded before changing retrieval. Each answer must identify the correct first cited path, symbol and line. Phase 19 scored 7/18, Phase 20 built-in scored 8/18, and MiniLM scored 9/18. All 18 MiniLM results used local embeddings. The 50% result leaves nine misses. This small internal benchmark does not establish performance on other languages, independent reviewers or arbitrary enterprise repositories. The prior Phase 19 dashboard tab describes different questions.

For a repeat, run evaluate20.py using an absolute path to the script from a fresh empty working directory. Pass local or minilm as its argument. The script refuses to overwrite existing result files. For the old baseline, place evaluate20.py beside a Phase 19 checkout and pass baseline. Compare baseline20.json, local20.json and minilm20.json. No neural weights were trained.

## 5. Connect Claude Code and Cursor
Choose one capture method per session to avoid duplicate events. Install the official vendor clients separately. In CodeLens: Connect Agent, check connection, sign in using the vendor, then verify an edit. Optional user settings buildExplorer.claudePath and buildExplorer.cursorPath select trusted installations. The probe needs a successful exit, correct temporary file and matching tool receipt. It may consume subscription allowance. Use a disposable project to test before real work. The terminal equivalents are python connect16.py claude login and python connect16.py claude probe. Replace claude with cursor for the other client.

For editor sessions select CodeLens: Agent Tracking Setup and choose Claude or Cursor. Read the preview and choose Create hooks only in a trusted project. activity.py writes .claude/settings.local.json or .cursor/hooks.json using exclusive creation. Existing files are preserved. Merge only the generated entries into existing settings manually. Avoid committing machine-specific settings. Restart the provider and check Validation lab > Readiness after a real edit. Hooks invoke Python even if the dashboard closes. To disconnect, remove only the CodeLens entries. Refresh paths after extension upgrades. Tests executed the generated commands with simulated input. Both accounts remained signed out during verification.

## 6. Release checks
Run python -S -m unittest -q on Windows and node --test test_reason.cjs test_study.cjs test_requirements.js test_sidebar.cjs test_ranking.js. With Playwright and Edge installed run python check_validation.py. See .github/workflows/validate.yml for the platform build. Rebuilding the Windows VSIX uses Node 24, npm install --prefix ../vsce18 --ignore-scripts --no-fund --no-audit @vscode/vsce@4.1.1 and python package_release.py.

Run python publish20.py to inspect the package offline. It checks target, version, publisher consistency, archive contents and key source files. It does not prove ownership. No public release is claimed. Confirm the publisher ID in extension/package.json belongs to you. Rebuild and test if it changes. Review licensing, permissions and privacy before distributing. This release does not assign a new license. Authenticate privately via npx --yes @vscode/vsce@4.1.1 login YOUR_PUBLISHER_ID. Use python publish20.py --publisher YOUR_PUBLISHER_ID to verify access and add --publish only when ready to release publicly. Confirm a clean Marketplace installation after publication.
