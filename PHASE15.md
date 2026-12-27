# CodeLens 0.15.0 | Native tracking and cited answers

## 1. Start here

Extract the entire ZIP. Open Phase15-demo.html → Validation lab → Local AI to inspect the ten saved answers without a model or network. For live use on Windows x64 with Python 3.12 run Start-CodeLens.cmd or run python live.py demo --open in the extracted folder. For VS Code install CodeLens-0.15.0.vsix and run CodeLens: Start Tracking in one trusted local folder.

The Git sources require the dependencies in requirements.txt and a frontend build. See .github/workflows/validate.yml. The ZIP includes Windows parser binaries. For Linux or macOS install the Python requirements in a Python 3.12 environment. The CI matrix includes a standard Intel macOS runner. A passing job confirms the tested CLI and backend paths, not Apple Silicon, Safari or interactive editor behavior.

## 2. Capture a native session

In VS Code select CodeLens: Native Stream Setup for PowerShell examples using the installed extension's receiver. Start your terminal in the same trusted project the agent should edit. For standalone use launch the live server against that project and pipe exactly one fresh agent invocation into native15.py from the same installation. The examples below assume CodeLens is extracted at C:\Tools\CodeLens. Replace the path as needed.

    codex exec --json "Explain the project layout without editing" | python C:\Tools\CodeLens\native15.py . codex
    claude -p --verbose --output-format stream-json "Explain the project layout" | python C:\Tools\CodeLens\native15.py . claude
    cursor-agent -p --output-format stream-json "Explain the project layout" | python C:\Tools\CodeLens\native15.py . cursor

Each command invokes the named provider and can consume the signed-in account's usage. Normal approval and trust settings apply. Piping standard output sends the JSON stream to CodeLens. The terminal shows a short capture summary instead of the agent's full reply. Use one capture method per task to avoid double counting independent hook, stream and MCP receipts. For resumed sessions use hooks, since sequential turn numbering in this adapter starts over with each process. Set CODELENS_DATA to the same private directory in every process when using different installations.

## 3. Understand the native event algorithm

Read native15.py, activity.py, live.py and pulse.html in that order. A thread start supplies a session identifier. The adapter stores a short digest. Turn start records a marker without copying prompt text. The marker indicates a turn began, not that the user's words are available. The adapter handles file changes one path at a time. It checks scope under the workspace root, separates requests, successes and failures and keeps a unique key for each item, turn and path. Shell command contents and assistant prose stay out of activity storage.

A completed turn can provide token counts. Input plus output is the reported total. Adding cached input or reasoning subsets again would overstate it. One real Codex run reported 29,319 input and 65 output tokens. These figures describe that isolated invocation only. The successful test required a matching native receipt, a prompt link, the expected file content and exit code zero. MCP was not used. This validates the native CLI event stream. It does not certify automatic Codex hooks in every editor.

The Claude adapter pairs tool_use with tool_result using the ID. The Cursor adapter reads tool_call records and requires explicit success or failure for completions. Unexpected formats do not count as edits. Agent Pulse labels native events. Raw provider messages may contain sensitive information so avoid saving the input stream. As before, captured paths and exported reports can reveal internal filenames.

## 4. Test each actual client

Use disposable workspaces and signed-in clients. From the CodeLens folder run one command at a time.

    python native15.py --probe
    python host_probe.py codex
    python host_probe.py antigravity
    python host_probe.py claude
    python host_probe.py cursor

The first uses the native Codex JSON stream. The second checks explicit Codex MCP reporting. The last three exercise project hooks. For a manually configured workspace use accept_host.py as described in PHASE13.md. Sign in to Claude Code with its interactive /login command and to the Cursor Agent CLI with cursor-agent login before retrying. A signed-in desktop editor may have a different session. No account information is bundled.

Real Codex native and MCP edits and Antigravity native edits were observed in the release series. Claude's real session, prompt and end hooks were observed, but its client reported it was signed out. Cursor Agent required authentication. Both stream parsers have synthetic tests. Do not claim a real Claude or Cursor edit until a successful receipt and file check have been observed.

## 5. Run local AI

Use the standalone Python environment with sufficient RAM and storage. Weights and Python ML dependencies are excluded from the release. Setup downloads about 1 GB for Qwen plus MiniLM and dependencies. The setup script checks the Qwen files against the pinned revision and digests.

    python -m pip install torch transformers sentence-transformers
    python model_setup.py --qwen
    python -X utf8 measure15.py
    python live.py demo --open

Open Ask CodeLens and select MiniLM retrieval and Qwen · cited selection. If no model is installed the built-in search still runs. After setup, model loading and evaluation use local files only. The older python model_setup.py command installs the separate SmolLM2 baseline. The two generation methods have different goals.

## 6. How accuracy improved

The earlier small generator often supplied unsupported free-form statements. Phase 15 treats source lookup as a selection problem. MiniLM retrieves candidate evidence. Exact package names, route strings and identifiers narrow the set when possible. The Qwen CPU model scores the permitted record numbers in a single forward pass. The highest score selects one record. A plural table question returns the matching table records. The renderer copies the retrieved text with original file, line and reference. No model-generated source code is executed. When the check fails the existing evidence fallback can appear. A correct citation does not guarantee the chosen record is relevant. The method supports source lookup, not unconstrained reasoning.

Each measure15.py case passes only when MiniLM and Qwen actually ran, the answer includes its labeled file and all expected terms, and every line exactly matches retrieved evidence. The initial run passed 9/10. For the JWT question Qwen chose Express. Adding exact import matching improved the same suite to 10/10. This is a tuned regression suite. No unseen accuracy or general improvement in language generation is claimed. The sample questions and outputs are in accuracy15.json. Do not combine these numbers with the earlier model's unrelated free-form rejection rate.

## 7. Reproduce release checks

    python -m unittest -q
    node --test test_reason.cjs test_study.cjs test_requirements.js test_sidebar.cjs test_ranking.js
    python check_validation.py
    python check_studio.py
    python check_pulse.py
    python check_lab.py
    python check_study.py
    python check_reason.py
    python check_ui.py
    python package_release.py

Browser scripts require Python Playwright and a local Edge or Chrome installation. The workflow performs cross-platform backend checks and a Linux Docker smoke test. Windows builds the extension and ZIP and uploads an artifact. Local Windows WSL was left unchanged. Research and study materials from earlier phases remain in the archive.
