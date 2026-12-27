# CodeLens 0.25.0 • Windows paths and agent completion checks

## 1. Install or explore
Extract the whole ZIP. Open Phase25-demo.html for a recorded demo and choose Validation lab > Path accuracy. For live work install Python 3.12 x64 on Windows, open VS Code or Cursor, choose Extensions > … > Install from VSIX and select CodeLens-0.25.0.vsix. Reload the editor and open one trusted local project folder. Start Tracking launches the local dashboard. No hosting or API key is required for built-in search. The Word and PDF reports cover Phase 16. Subsequent phase guides document the changes.

## 2. Connect an agent
Use a disposable trusted project first. Choose Agent Tracking Setup, select Claude or Cursor and inspect the generated commands. Create hooks writes missing files. Refresh version path backs up unchanged CodeLens settings and updates an old installation path. Merge custom settings manually. Keep settings and backup files out of Git. Hooks invoke local Python even when the dashboard is closed. Remove the CodeLens entries to disconnect. Restart the provider after changes.

The Explorer sidebar polls /summary every three seconds while visible. live.py now reads the expected project settings with verify21.setup on every poll. The scan totals remain cached until the scan ID changes. Each provider has a separate latest receipt. A configured hook confirms a matching edit command exists. A historical receipt shows past activity. Neither establishes current sign-in. Missing or malformed settings are shown even if previous events remain in SQLite.

Use Connect Agent > Verify an IDE edit. Submit its temporary request to the selected provider in that project. The check requires the correct file and a matching new provider receipt within 180 seconds. Inspect and remove the test file. Paused capture and redacted paths prevent a match. Avoid simultaneous hook and stream tracking for one session.

Choose Connect Agent > Sign in and verify a test edit, or run python connect16.py claude login-probe or python connect16.py cursor login-probe. terminal17.py calls connect16.main. Failed login stops the process. Successful login triggers a fresh status check before a temporary edit. Success requires a clean exit, expected file contents and a matching stream receipt. native15.ClientTrace reads newline-delimited JSON from the client. The init event opens a session, tool IDs connect calls with results, and a success result closes the session. The CLI now returns 125 on an otherwise clean exit without a completed stream. A missing result, mismatched session or pending tool can indicate interruption or an unsupported format. Check actual changes before retrying. test_external16.py exercises successful subprocesses. test_phase25.py repeats the write and receipt without a final result and expects rejection. These are simulations. Sign in only through the provider.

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

### Trace one request from input to evidence
1. Ask "In src/tools.py, encode a message". rag.py saves the original question for the answer, cloud approval and cache key. Two files with the same command must have different cache entries.
2. scope24.scope checks one explicit filename after in, inside, within or from. It compares the name with indexed paths. Use either slash style and match case. Quote paths containing spaces, for example In "my app\tools.py", encode a message. No file is opened from the prompt. If several paths match, add the parent folder. If none match, rescan. Use a single relative path per question. Multiple scopes are outside this syntax.
3. scope24.action looks for a unique declaration matching the first verb. Some paraphrases map to verbs. For example, expanding compressed bytes suggests decompress. These rules can misinterpret intent. Check the cited line.
4. scope24.conversions reads the two sides of a conversion in order. It tries words and initials against a name like cm_to_mm. Reversing the request reverses the candidate. Abbreviations can collide.
5. When neither rule resolves the question, retrieval keeps the full prompt including the filename for context while limiting candidates to that file. scope24.representation also checks conversion questions for a source module and one matching as_X or to_X declaration. For example, a receipt conversion to JSON can resolve to receipts.py and to_json. Module substring matching and English plurals are heuristics, so check the citation. Expand each row for the expected and actual MiniLM citation.

## 5. Measure citation accuracy
Run from the extracted project with CPython 3.12.6 and the cached MiniLM model. Supply new output names each time.

    python -X utf8 evaluate25.py project-repeat.json
    python -X utf8 transfer25.py library-repeat.json
    python -X utf8 unseen25.py followup-repeat.json

To reproduce the baseline, place these three drivers alongside the Phase 24 sources and run there. Each driver scans temporary files without executing the examples. The first answer line must cite the correct path, declaration and source line. Divide hits by total questions. MiniLM mode includes lexical shortcuts. The files include per-question provider labels and source hashes.

|Internal test|Built-in 24 to 25|MiniLM 24 to 25|Evidence files|
|---|---|---|---|
|Synthetic projects and duplicate names|15 to 16 of 16|15 to 16 of 16|baseline25 and results25|
|Python standard library descriptions|11 to 12 of 16|12 to 14 of 16|transfer-old25 and transfer-new25|
|Follow-up synthetic questions after ranking changes|10 to 12 of 12|10 to 12 of 12|unseen-old25 and unseen-new25|

The first two sets guided development. The follow-up targets the new features and is small. MiniLM still missed dataclasses.replace and csv.Sniffer. These results measure retrieval in Python examples. They cannot establish general answer accuracy or performance on unrelated languages. No model weights were trained. External evaluation on independently authored questions remains open.

## 6. Validate and distribute
On Windows in the extracted ZIP run python -S -m unittest -q and node --test test_reason.cjs test_study.cjs test_requirements.js test_sidebar.cjs test_ranking.js. With Playwright and Edge run python check_validation.py. See .github/workflows/validate.yml for the platform jobs. Windows CI also produces a separate VSIX artifact. This does not publish it to the Marketplace.

To rebuild with Node 24 run npm install --prefix ../vsce18 --ignore-scripts --no-fund --no-audit @vscode/vsce@4.1.1 and python package_release.py. Run python publish25.py to inspect the release offline. It checks package integrity, manifest, publisher consistency and key runtime files. Verify control of codelens-student or change extension/package.json to your real publisher ID and rebuild and retest. Review licensing and privacy before public release. No new license was assigned. Sign in privately with npx --yes @vscode/vsce@4.1.1 login YOUR_PUBLISHER_ID. Run python publish25.py --publisher YOUR_PUBLISHER_ID to verify access. Adding --publish submits the release publicly. A clean install from the listing would then be needed. Public publication remains pending.
