# CodeLens 0.24.0 • File search and verified agent setup

## 1. Install or explore
Extract the whole ZIP. Open Phase24-demo.html for a recorded demo and choose Validation lab > File scope. For live work install Python 3.12 x64 on Windows, open VS Code or Cursor, choose Extensions > … > Install from VSIX and select CodeLens-0.24.0.vsix. Reload the editor and open one trusted local project folder. Start Tracking launches the local dashboard. No hosting or API key is required for built-in search. The Word and PDF reports cover Phase 16. Subsequent phase guides document the changes.

## 2. Connect an agent
Use a disposable trusted project first. Choose Agent Tracking Setup, select Claude or Cursor and inspect the generated commands. Create hooks writes missing files. Refresh version path backs up unchanged CodeLens settings and updates an old installation path. Merge custom settings manually. Keep settings and backup files out of Git. Hooks invoke local Python even when the dashboard is closed. Remove the CodeLens entries to disconnect. Restart the provider after changes.

The Explorer sidebar polls /summary every three seconds while visible. live.py now reads the expected project settings with verify21.setup on every poll. The scan totals remain cached until the scan ID changes. Each provider has a separate latest receipt. A configured hook confirms a matching edit command exists. A historical receipt shows past activity. Neither establishes current sign-in. Missing or malformed settings are shown even if previous events remain in SQLite.

Use Connect Agent > Verify an IDE edit. Submit its temporary request to the selected provider in that project. The check requires the correct file and a matching new provider receipt within 180 seconds. Inspect and remove the test file. Paused capture and redacted paths prevent a match. Avoid simultaneous hook and stream tracking for one session.

Choose Connect Agent > Sign in and verify a test edit, or run python connect16.py claude login-probe or python connect16.py cursor login-probe. terminal17.py calls connect16.main. Failed login stops the process. Successful login triggers a fresh status check before a temporary edit. Success requires a clean exit, expected file contents and a matching stream receipt. Simulated login tests cover both clients. Sign in only through the provider.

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
2. scope24.scope checks one explicit filename after in, inside, within or from. It compares the name with indexed paths. Use forward slashes and match case. No file is opened from the prompt. If several paths match, add the parent folder. If none match, rescan. Multiple explicit scopes and paths containing spaces are outside this syntax.
3. scope24.action looks for a unique declaration matching the first verb. Some paraphrases map to verbs. For example, expanding compressed bytes suggests decompress. These rules can misinterpret intent. Check the cited line.
4. scope24.conversions reads the two sides of a conversion in order. It tries words and initials against a name like cm_to_mm. Reversing the request reverses the candidate. Abbreviations can collide.
5. When neither rule resolves the question, retrieval keeps the full prompt including the filename for context while limiting candidates to that file. The Validation lab > File scope view separates named and unnamed examples. Expand each row for the expected and actual MiniLM citation.

## 5. Reproduce the experiment
Use CPython 3.12.6 with the model cached. Run python -X utf8 evaluate24.py repeat.json and python -X utf8 transfer24.py other.json. Choose new output files. For the earlier behavior run these drivers alongside Phase 23 sources. The four JSON files baseline24, results24, transfer-old24 and transfer-new24 include source hashes and the first selected locations. A hit requires the right file, declaration name and line in the first answer line. Divide hits by questions to measure first-citation accuracy. MiniLM mode includes lexical shortcuts.

The 20 development prompts cover gzip, bz2, lzma, colorsys and statistics. Built-in improved from 8 to 18 and MiniLM from 9 to 17. Both missed LZMAFile and sample standard deviation. The second batch covers base64, quopri, calendar and uuid. Built-in initially dropped from 7 to 6 out of 12. Keeping the original prompt restored 7 and improved MiniLM from 7 to 8. This correction used the second batch, so neither set is blind. One more hit on twelve questions is weak evidence. These tests measure Python citation selection only. A blinded multilingual evaluation and live paid account checks remain open.

## 6. Validate and distribute
On Windows in the extracted ZIP run python -S -m unittest -q and node --test test_reason.cjs test_study.cjs test_requirements.js test_sidebar.cjs test_ranking.js. With Playwright and Edge run python check_validation.py. See .github/workflows/validate.yml for the platform jobs. Windows CI also produces a separate VSIX artifact. This does not publish it to the Marketplace.

To rebuild with Node 24 run npm install --prefix ../vsce18 --ignore-scripts --no-fund --no-audit @vscode/vsce@4.1.1 and python package_release.py. Run python publish24.py to inspect the release offline. It checks package integrity, manifest, publisher consistency and key runtime files. Verify control of codelens-student or change extension/package.json to your real publisher ID and rebuild and retest. Review licensing and privacy before public release. No new license was assigned. Sign in privately with npx --yes @vscode/vsce@4.1.1 login YOUR_PUBLISHER_ID. Run python publish24.py --publisher YOUR_PUBLISHER_ID to verify access. Adding --publish submits the release publicly. A clean install from the listing would then be needed. Public publication remains pending.
