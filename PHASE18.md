# CodeLens 0.18.0 • Release candidate
This release targets local, trusted Windows x64 projects with 64-bit Python 3.12. It has no public cloud service. The PDF and Word report are historical Phase 16 documents. Read PHASE17.md for the prior scalability study and this supplement for the new results.

## 1. Install
Extract the ZIP. In VS Code select Extensions > … > Install from VSIX and choose CodeLens-0.18.0.vsix. Reload the editor and open one trusted local folder. Expand CodeLens in Explorer and start tracking. A loopback server builds the page and checks its own responses before opening the browser. For a demonstration without installation open Phase18-demo.html. The demo uses recorded data. For a manual live server run python live.py demo --open from this directory.

## 2. Connect a client
Install the official vendor CLI. Open VS Code user settings and search for CodeLens. Leave the paths blank for auto-detection or select a trusted absolute executable with buildExplorer.claudePath or buildExplorer.cursorPath. For the official Windows Cursor distribution the index.js entry alongside node.exe also works. Workspace settings cannot choose the executable. Restart VS Code after changing PATH.

Choose Connect Agent, select the provider and check connection. Sign in with the provider. Verify an edit in a temporary project. Check the file, receipt and process status. A task or probe may consume subscription allowance. Review permissions and keep secrets out of prompts and process arguments. Run a tracked task in a disposable project before using your own project. Inspect git diff. Avoid simultaneous hook and stream capture.

The equivalent terminal sequence is python connect16.py claude status, then python connect16.py claude login and python connect16.py claude probe. Replace claude with cursor for the other provider. For a custom client append --client followed by the absolute executable path. The installed clients were signed out during release tests. Authenticated editing remains an acceptance requirement.

## 3. Understand the data flow
extension/extension.js reads a user setting and passes separate arguments to terminal17.py. connect16.py validates the supplied path, starts the client and sends JSON events to native15.py. Claude tool IDs join tool_use to tool_result. Cursor call IDs join started to completed. A missing completion path can use the path from the same call within the session. A conflicting path is rejected. Only confirmed successful edit events contribute to the edit receipt. activity.py stores scoped metadata. This cannot expose private thinking or capture every external IDE action.

## 4. Evaluate the AI
In Validation lab choose Held-out checks. Expand a row to see expected line, returned line and provider. The experiment froze the Phase 17 retrieval logic and used CPython 3.12.6 modules calendar, statistics, textwrap, shutil, urllib.parse and ipaddress. holdout18.py takes the first four eligible public top-level declarations per module. Descriptions are the first documentation sentence or line, at least 20 characters, up to 160, excluding exact target names. Each module was searched separately. Source hashes, question hashes and code hashes are stored in holdout18.json.

Each target receives one direct and one descriptive query. A hit requires the first citation to identify the correct file, symbol and declaration line. Both pipelines answered 24/24 named questions through declaration search. For descriptions the default found 3/24 (12.5%) and MiniLM plus Qwen found 1/24 (4.2%). Of those 24 model-enabled responses, 21 used Qwen and 3 used extractive fallback. A citation check cannot guarantee relevance. Use the exact symbol when possible. This result is a warning against generalizing the 16/18 development score. The samples are small and CPython may have appeared in model pretraining.

Run the experiment in a separate copy with CPython 3.12.6, torch, transformers and sentence-transformers. Use python model_setup.py --qwen to prepare weights and ensure all-MiniLM-L6-v2 is cached. Run python -X utf8 holdout18.py. This overwrites the benchmark in that copy. Local inference still costs CPU time and memory.

For outside review run python review18.py on the matching Python version. Give only review.csv and the corresponding six CPython source modules to a reviewer. They should fill in symbol and declaration line without seeing scores. Run python review18.py completed.csv to score the completed copy. This tests human agreement with labels. Actual independent review and human learning outcomes have not been measured.

## 5. Verify and package
Run python -S -m unittest -q on Windows. Run node --test test_reason.cjs test_study.cjs test_requirements.js test_sidebar.cjs test_ranking.js. With Playwright and Edge installed, run python check_validation.py. See .github/workflows/validate.yml for the remaining platform builds.

To rebuild the Windows package install Node 24 and run npm install --prefix ../vsce18 --ignore-scripts --no-fund --no-audit @vscode/vsce@4.1.1 then python package_release.py. It stages an explicit runtime list in a temporary directory, runs vsce package for win32-x64 and checks archive contents. No project license was chosen on the owner's behalf. The CLI skips the optional license file check. Third-party notices are included.

## 6. Publication gate
The extension has not been published. Confirm the publisher in extension/package.json matches a publisher you control. Verify vendor sign-in and successful edit probes before general release. Review licensing, privacy and Marketplace terms. If the ID changes, rebuild and retest the resulting VSIX. Use npx --yes @vscode/vsce@4.1.1 login YOUR_PUBLISHER_ID in a private terminal and npx --yes @vscode/vsce@4.1.1 publish --packagePath CodeLens-0.18.0.vsix only after approval. Confirm installation from the Marketplace on a clean machine. Do not put access tokens in source files or chat.
