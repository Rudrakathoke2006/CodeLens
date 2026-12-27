# CodeLens 0.21.0 • Local release candidate

## Step 1. Run the product
Open Phase21-demo.html after extraction for a recorded demonstration. Select Validation lab > Search comparison to inspect misses and compare citations. To analyze a real workspace, use Windows x64 with 64-bit Python 3.12 on PATH. VS Code > Extensions > … > Install from VSIX > CodeLens-0.21.0.vsix. Reload, open one trusted local project and choose CodeLens: Start Tracking. The browser connects to a loopback server. Python analysis is local. External agents have separate accounts and usage limits. The older academic PDF and Word document cover Phase 16, with the later phase guides serving as supplements.

## Step 2. Enable the optional model
The default built-in engine needs no model. For the measured MiniLM engine create a Python 3.12 environment in PowerShell and download the weights once.

    python -m venv .venv
    .\.venv\Scripts\python.exe -m pip install sentence-transformers
    .\.venv\Scripts\python.exe -c "from sentence_transformers import SentenceTransformer; SentenceTransformer('sentence-transformers/all-MiniLM-L6-v2',trust_remote_code=False,device='cpu')"
    (Resolve-Path .\.venv\Scripts\python.exe).Path

Set buildExplorer.pythonPath in user settings to the printed executable and reload VS Code. Start a new scan. In live questions choose MiniLM retrieval and extractive answers. Check for MiniLM description search as the provider. A missing model, old snapshot or cache capacity limit can trigger lexical fallback. This mode consumes local compute, with no hosted generation tokens. Model files are not included.

## Step 3. Understand ranking
Read live.py for scanning, describe19.py for lexical weighting, semantic20.py for local embeddings and rag.py for routing. Exact declaration names get priority. For descriptive queries the code separates adjacent acronym and word boundaries such as XMLReader into XML and Reader. The model sees the declaration type, name and up to 280 documentation characters. The local cache holds up to 4,096 items. Treat metadata as sensitive.

The semantic ranker compares normalized vectors by dot product. Candidates need similarity at least 0.24. The score is 0.65 × cosine similarity × preference + 0.35 × lexical shortlist score. Lexical scores also apply the preference. A request for a class or exception discounts functions by multiplying by 0.35. A function or method request discounts classes by multiplying by 0.45. Nested symbols receive a factor of 0.76 unless a method is requested. Private names receive a factor of 0.78 unless requested. These are heuristics. Ambiguous questions and private APIs can still rank poorly.

## Step 4. Read and reproduce the research
evaluate21.py defines 20 handwritten questions about six CPython 3.12.6 modules. One scan includes logging.handlers, http.server, concurrent.futures._base, contextlib, email.parser and collections. Each answer must cite the exact path, symbol and declaration line first. The baseline ran before changing ranking. Phase 20 MiniLM scored 9/20 and Phase 21 MiniLM scored 16/20. Built-in search scored 11/20 in both. The four MiniLM misses were RotatingFileHandler, as_completed, wait and ExitStack. On the earlier Phase 20 questions, MiniLM moved from 9/18 to 11/18 and built-in from 8/18 to 9/18. These small internal samples do not establish general accuracy, independence from model training data or reliability on other languages. No model weights were retrained.

Use the configured environment to run python -X utf8 evaluate21.py repeat.json. It requires a new output filename and the model cache. Compare against results21.json. To reproduce baseline21.json, place evaluate21.py alongside a Phase 20 checkout and run it there. The included regression tests check that questions, source hashes and labels match across versions.

## Step 5. Verify editor integration
Use a disposable, trusted folder. In Agent Tracking Setup choose Claude or Cursor. Review the preview, then select Create hooks. Existing settings are preserved. If there is already a file, merge only the previewed entries and update stale extension paths. Restart the provider. The generated commands invoke local Python even after closing the editor. Keep paths out of Git and remove only CodeLens entries to disconnect. Do not use hooks and a native stream for the same session.

In Connect Agent choose the provider and Verify an IDE edit. It works with an editor account even if its separate CLI is absent. It still requires an authenticated editor to perform the task. Send the displayed one-file request to the chosen provider in the same workspace. This may consume account credit. A 180-second monitor checks that both the expected small file and a matching new edit hook exist. It rejects old events, wrong providers and mismatched file contents. The probe cannot pass when path redaction is enabled. It leaves the new file for review and manual cleanup. No raw task or code is needed in the receipt. A hook is evidence of local event flow, not proof of provider identity.

verify21.py implements this check. CLI alternatives are python connect16.py claude editor --project "C:\Projects\Demo" or the same command with cursor. To verify native streams separately, choose Sign in followed by Verify a CLI edit. Alternatively run python connect16.py claude login then python connect16.py claude probe and repeat with cursor. Automated tests invoked both generated hook commands with synthetic inputs. Signed-in live edits were not confirmed.

## Step 6. Test and release
From the extracted Windows folder run python -S -m unittest -q and node --test test_reason.cjs test_study.cjs test_requirements.js test_sidebar.cjs test_ranking.js. For browser testing install Playwright and Edge and run python check_validation.py. See .github/workflows/validate.yml for the CI matrix. The Windows build uses Node 24, npm install --prefix ../vsce18 --ignore-scripts --no-fund --no-audit @vscode/vsce@4.1.1 and python package_release.py.

Run python publish21.py for offline VSIX inspection. This checks package consistency and reports a digest. It cannot verify publisher ownership offline. The package uses codelens-student. If your actual publisher differs, edit extension/package.json and rebuild and retest the VSIX. Review license terms and privacy before distribution. No new license has been selected. Sign in privately with npx --yes @vscode/vsce@4.1.1 login YOUR_PUBLISHER_ID. Run python publish21.py --publisher YOUR_PUBLISHER_ID to verify access. Adding --publish submits the VSIX publicly. Verify a clean Marketplace installation after publication. No public listing is claimed.
