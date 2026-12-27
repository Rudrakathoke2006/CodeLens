# Phase 25 - Windows x64

[Installation, evidence and agent setup](PHASE25.md). Open Phase25-demo.html in the ZIP. Marketplace listing and signed-in agent edits remain unverified.

# Phase 24 - Windows x64

[Installation, test results and agent setup](PHASE24.md). Open Phase24-demo.html in the ZIP for the offline dashboard. Marketplace listing and authenticated provider edits remain unverified.

# CodeLens 0.23.0 | Search and agent diagnostics

[Phase 23 guide](PHASE23.md). Previous releases follow.

# CodeLens 0.22.0 | Everyday language and agent receipts

[Start here](PHASE22.md). Earlier releases follow.

# CodeLens 0.21.0 | Editor verification and local ranking

[Start here](PHASE21.md). Previous release notes follow.

# CodeLens 0.20.0 | Semantic retrieval and editor hooks

Read [Phase 20](PHASE20.md) first. Previous version notes follow.

# CodeLens 0.19.0 | Local description search

Start with [Phase 19](PHASE19.md). Earlier version notes follow.

# CodeLens 0.18.0 | Windows x64 release candidate

[Phase 18 setup and verification](PHASE18.md) · [Extension guide](extension/README.md). Earlier sections describe historical releases.

# CodeLens 0.17.0 | Local build explorer

Read [Start here](PHASE17.md) for the VS Code extension, agent login, larger project results and limits. Use the release ZIP on Windows x64 with Python 3.12. The previous sections below document older releases.

# CodeLens 0.16.0 | Agent checks and external evaluation

Start with [PHASE16.md](PHASE16.md) and the [project report](CodeLens-Report.pdf). The ZIP includes Phase16-demo.html and CodeLens-0.16.0.vsix. Earlier instructions below refer to historical releases.

# CodeLens 0.15.0 | Native tracking and cited answers

Read [PHASE15.md](PHASE15.md) for setup and limitations. Open Phase15-demo.html in the ZIP or use Start-CodeLens.cmd. Install CodeLens-0.15.0.vsix in VS Code.

## Earlier releases

# CodeLens 0.14.0 | Integration validation

Read [PHASE14.md](PHASE14.md) for results and limitations. In a release ZIP open Phase14-demo.html or run Start-CodeLens.cmd. To work from Git install Python 3.12 requirements, Node 24 and run npm ci --prefix studio followed by npm --prefix studio run build. See .github/workflows/validate.yml for packaging.

## Historical release notes

# CodeLens 0.13.0 | Validation lab

Open [PHASE13.md](PHASE13.md) for setup and the engineering guide. Start with Phase13-demo.html or Start-CodeLens.cmd. See [RESEARCH.md](RESEARCH.md) and [VIVA.md](VIVA.md). Extension installer: CodeLens-0.13.0.vsix.

## Earlier release notes

# CodeLens 0.12.0 | Agent pulse

Read [PHASE12.md](PHASE12.md). Open Phase12-demo.html or run Start-CodeLens.cmd and select Agent pulse. The VS Code installer is CodeLens-0.12.0.vsix.

## Previous releases

# CodeLens 0.11.0 | Decision lab

Start with [PHASE11.md](PHASE11.md). Open Phase11-demo.html or run Start-CodeLens.cmd and select Decision lab. Install CodeLens-0.11.0.vsix in VS Code.

## Historical notes

# CodeLens 0.10.0 | Study studio

Read [PHASE10.md](PHASE10.md) first. Open Phase10-demo.html or run Start-CodeLens.cmd and choose Study studio. Install CodeLens-0.10.0.vsix in VS Code.

## Previous releases

# CodeLens 0.9.0 | Performance lab

Read [PHASE9.md](PHASE9.md). Run Start-CodeLens.cmd for actual measurements or open Phase9-demo.html for examples. Install CodeLens-0.9.0.vsix for VS Code.

# CodeLens 0.8.0 | Architecture workspace

Read [PHASE8.md](PHASE8.md) first. Open Phase9-demo.html offline or run Start-CodeLens.cmd for live tracking. Use Ctrl+K to find earlier tools.

## Historical guides

# CodeLens 0.7 | Read PHASE7.md first

Run Start-CodeLens.cmd for the full local Q&A workspace. Phase9-demo.html provides lightweight snapshot search. See benchmark-example.json for the measured retrieval experiment. Older instructions below cover earlier workspaces.

# CodeLens Phase 6

Read PHASE6.md first. Open Phase9-demo.html for the offline requirements workspace. See example-SRS.txt for a sample export.

# Phase 5 - Read PHASE5.md first. Bundled runtime requires Windows x64 CPython 3.12.

# CodeLens 0.6 | Start here

Use Python 3.12 on Windows with python on PATH. No pip install, account or model needed. Extract the whole ZIP before running. GUIDE.md contains the wider research plan and the earlier observe.py lab. This README covers the current implementation.

## 1. Prove the live loop

Double-click Start-CodeLens.cmd. Keep its console open. The launcher checks Python and runs python -E -s live.py demo --open. The flags ignore Python environment overrides and user site packages. Ctrl+C stops the service. To inspect a different small trusted folder run the following from this extracted directory.

    python live.py "C:\path to project" --open

Use the address printed on this run. Port 0 means Windows picks an available port. launch() binds only IPv4 loopback, starts a threaded HTTP server and reads / and /history before opening a browser. Both localhost and 127.0.0.1 are accepted with the actual port. If the browser fails, copy the printed 127.0.0.1 URL. A new run may change it. python export.py demo creates a private, non-live snapshot.html.

## 2. Read the code as data moves

Open demo/account.py. It is an incomplete fixture. Never run it as a banking service. Predict what removing import redis will do. Save, wait two seconds, inspect the decision tree and scrub Replay. Restore the line and save again.

1. live.py scan() walks saved Python files up to 500000 bytes each, skipping common dependency folders. It reads text without executing it. analyze() builds a syntax tree. A dictionary maps local names to imported packages. A set remembers FastAPI instances so an unrelated .get decorator does not automatically count. It handles common top-level declarations only. Unused imports, shadowed names and dynamic code can mislead it.
2. Each successful file contributes a relative path, a digest of normalized source and first matching lines. Digest changes trigger history records even when technologies stay the same. No stored source means old lines cannot reconstruct a previous file. A parse failure produces an error, so a missing node during an error is inconclusive.
3. record() serializes this state and compares it with the last SQLite row. Equal scans are skipped. This makes replay possible across restarts. Changes within a one-second scan interval may merge. The scanner rereads files, so start with small projects.
4. history() reads up to 100 recent scans and 100 recent activities. dashboard.html poll() requests JSON each second. draw() builds buttons for matching rules and uses textContent for filenames. Clicking a node reads its benefit, comparison and test from observe.py rules. These are authored templates. No agent intent is inferred as a fact.
5. Scale report multiplies requests per second by an assumed 0.15 second mean response time. At 200 requests/s this predicts 30 requests in flight if stable. It is a classroom estimate. No benchmark ran.

## 3. Agent timeline

Follow PHASE4.md for Codex, Cursor, Antigravity and Claude Code. The demo uses python activity.py demo --demo in a second terminal while the standalone demo runs. Live hooks are opt-in. Use CodeLens: Agent Tracking Setup to generate project-specific JSON or pause and resume event recording. Remove generated hooks from the project to stop the adapters.

## 4. Connect an agent or simulate one

For a simulation while the standalone demo is running, open another terminal in the extracted folder and run:

    python activity.py demo --demo

Activity should show two Demo entries. This does not edit code. For real Claude Code events, use the extension dashboard. Run CodeLens: Agent Tracking Setup. Review the generated JSON, merge its hooks into the project's .claude/settings.local.json without overwriting existing settings, then start a fresh Claude Code session in that folder. Confirm registration in /hooks. Ask Claude to read account.py. Check for Read requested and returned events. If absent, check Python on the agent PATH, local hook permissions and the absolute paths generated by the command. Regenerate after moving the project or updating the extension. See https://code.claude.com/docs/en/hooks

activity.py reads one hook payload from standard input. It accepts selected stages, maps unknown tools to Other, keeps only allowed workspace-relative code paths, and hashes session identifiers. Tool IDs plus stage deduplicate repeated deliveries. SQL parameters keep values separate from SQL syntax. A request may fail. A returned tool call does not prove a later save was caused by that tool. Activity is independent of replay, ordered by receipt. Prompt, command body, file contents, responses and private reasoning are excluded. Payloads over 4 MiB may fail. See PHASE4.md for all four agents.

Important: hooks run independently while the dashboard is closed. Remove the added hook entries and restart Claude to stop them. History lives in .history beside live.py, including inside the installed extension directory, or in CODELENS_DATA when set consistently for both processes. Paths and timestamps may be sensitive. Use a private machine. Other local processes can read the loopback dashboard while running. Storage is not encrypted or automatically pruned. Close processes before archiving or clearing history. Do not share snapshots without checking them.

## 5. Test, change, explain

    python -m unittest -v
    python package_release.py

test_live.py checks aliases, false positives, repeated scans and broken syntax. test_bridge.py starts an isolated backend, simulates save and hook input, edits a file and checks the real HTTP result. It does not launch the VS Code UI or a paid agent. package_release.py builds the VSIX and ../CodeLens-Phase2.zip from an explicit list, excluding databases and local settings.

For your first independent change add sqlite3 to the analyzer import list and add a matching four-part rule in observe.py. Write a test for import sqlite3 as db and a comment containing import sqlite3. Explain why a detected package cannot prove a live connection. Keep a notebook with prediction, actual evidence, counterexample and test result.







