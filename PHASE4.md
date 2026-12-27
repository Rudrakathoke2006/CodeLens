# Phase 4 | Local agent timeline

## 1. Run a controlled demonstration

Extract the entire archive. Use Windows x64 and CPython 3.12 on PATH. In PowerShell inside the extracted CodeLens folder run:

    python live.py demo --open

Open Agent timeline. In a second terminal in the same CodeLens folder run:

    python activity.py demo --demo

Expect eight simulated receipts in four groups. Click a failed event, select its session, reset filters, then search for schema. Simulated events are always marked Demo. A failed shell event is a fixture. No actual command failed in the demo. Stop the server with Ctrl+C. The bundled runtime needs no model or network.

## 2. Connect one real host

Use a small trusted test project. Do not register the same hook twice. The extension and extracted standalone app use separate storage by default, so choose one workflow.

**Extension**. Install CodeLens-0.4.0.vsix via Extensions → Install from VSIX. Open one trusted local project. Run CodeLens: Start Tracking. In the command palette run CodeLens: Agent Tracking Setup and select a host. The extension opens an unsaved JSON draft. It contains a command with the full paths to Python, the adapter and your project. Check them. Merge the new entries into the appropriate project file below, preserving existing entries. Restart the host and approve the reviewed hooks if requested. Regenerate after moving the project, updating Python or upgrading the extension. Old Claude-only entries from v0.3 should be replaced to avoid duplicate delivery.

**Standalone**. Set the absolute workspace path, launch the dashboard, then generate configuration from another terminal in the same extracted folder. Pick one of the four commands. Copy the printed JSON into the corresponding project file. Never overwrite existing settings blindly. Keep machine-specific settings out of shared commits.

    python live.py "C:\Projects\learning" --open
    python activity.py "C:\Projects\learning" --config codex
    python activity.py "C:\Projects\learning" --config cursor
    python activity.py "C:\Projects\learning" --config antigravity
    python activity.py "C:\Projects\learning" --config claude

|Host|Project file|Selected event coverage|
|---|---|---|
|Codex|.codex/hooks.json|Session start, prompt arrival, tool requested/returned, turn stop|
|Cursor|.cursor/hooks.json|Session start, tool returned/failed, after-file edit, turn stop. No permission hooks.|
|Antigravity|.agents/hooks.json|Session start and pre/post tool calls. Session and tool configuration shapes differ.|
|Claude Code|.claude/settings.local.json|Codex-style stages plus tool failure and session end|

Host references: [Codex](https://developers.openai.com/codex/hooks/), [Cursor](https://cursor.com/docs/agent/hooks), [Antigravity](https://antigravity.google/docs/hooks/), [Claude Code](https://code.claude.com/docs/en/hooks). These formats depend on host version, project trust and local policies. Only local hosts with access to this Python installation are supported. Remote containers, cloud agents and WSL need a compatible bridge in their own environment.

For a real acceptance test, start a new conversation. Use the host's hook status view if provided. Ask the agent to inspect one non-sensitive file in the test project. Watch for a non-Demo receipt. Confirm its source and time, then inspect the IDE's corresponding visible action. A missing event means no receipt was recorded. Never assume inactivity or disable a host safety policy to make events appear. Review the host hook log, workspace path, shell quoting and Python interpreter. The developer tests simulate inputs. They do not certify installed client compatibility.

## 3. How the program works

Follow one edit through the source. A hook is a small program started by another program at a named lifecycle event. It receives JSON on standard input, a one-way text stream. The agent starts activity.py with an explicit root and source. CodeLens never needs to read a screen or a private conversation.

1. **Choose an adapter.** extension/extension.js runs the configuration builder through execFile. activity.config emits the syntax for each client. Cursor uses version 1 and camel-case stages. Antigravity uses a named group. Codex and Claude wrap command handlers in a hooks list. The files are opt-in because they cause local code to execute.
2. **Decode.** activity.py reads at most 4 MiB. A Codex or Claude call might report tool_name and tool_input. Antigravity nests name, id and args under toolCall. Cursor can report a file_path at the top level. Unknown or malformed events are skipped. No network collector is required.
3. **Normalize.** normalize converts host-specific fields into origin, stage, tool category, relative path, session digest and optional duplicate key. The stage is what happened, the tool is what was requested. An apply_patch event becomes Patch. Its command body is discarded, leaving the file unknown unless a separate path exists. Unknown tools become Other. No language model is consulted.
4. **Reduce sensitive data.** safe_path resolves the path and checks it stays inside the chosen project. Only selected source extensions and non-hidden paths are retained. Prompt arrivals are counted where available. Raw prompts, command bodies, patch text, tool output and model reasoning are excluded from the activity table. A short session digest groups receipts without showing the original identifier. It is pseudonymous, not anonymous. Session keys can collide.
5. **Write once when possible.** SQLite separates projects by a digest of the project path. The duplicate key includes source, stage, session and host tool ID. A repeated delivery with that key is ignored. Different stages remain distinct. Without a stable ID duplicates can occur. A file-edit notification and a returned tool event can describe the same action. Counts are receipts, not unique edits or billable calls.
6. **Read and display.** live.history fetches the latest 100 rows in reverse insertion order. dashboard.html poll requests the local history endpoint once a second. timeline renders colored host cards, search, session and stage filters. Each redraw processes up to 100 events. A linear filter costs O(n) for n rows. Stored history itself grows beyond 100. The clock is UTC receipt time, not the exact tool execution time.
7. **Interpret.** Requested does not guarantee completion. Returned does not guarantee success. Failed means a host supplied a failure event. A VS Code save has unknown authorship. A hook is source-reported metadata, not signed proof. A nearby scan is context, not causal attribution. No hidden reasoning or subscription quotas are extracted. CodeLens makes zero model calls. Agent usage stays unavailable unless reliable telemetry is added later.

## 4. Consent and recording controls

Freeze feed stops visual updates only. Resume displays the latest window. Pause event recording via Agent Tracking Setup, or use these standalone commands with the same root and installation:

    python activity.py demo --pause
    python activity.py demo --resume

Pause persists in SQLite and suppresses new agent and editor receipts. File scanning, Git analysis and existing history remain available. A hook still starts and reads its payload. To stop hooks completely remove only the generated entries and restart the hosts. Stop Tracking closes the extension backend. Closing the tab alone stops neither hooks nor the scanner.

Use a private trusted computer. The local server has no per-user authentication. File names, schema information and timestamps may be confidential. Data is unencrypted under .history beside the installed adapter, or CODELENS_DATA when set consistently across processes. Back up only with consent. A new extension version can have a different storage directory. Exported snapshots may contain event metadata. Never share them without reviewing them.

## 5. Reproduce the tests and learn by changing one rule

    python -m unittest -v
    python check_ui.py
    python package_release.py

Git is needed for the temporary commit test. Optional browser checks require Playwright plus local Edge or Chrome. test_agents.py executes the generated shell commands in a temporary directory with spaces and supplies synthetic JSON. It checks all four adapters, current and legacy Antigravity fields, deduplication, privacy, pause/resume and boundary handling. test_bridge.py exercises HTTP and editor input. check_ui.py uses a temporary project and checks timeline controls, search, desktop and phone layouts, replay and architecture exploration. The build script creates the VSIX and ZIP without the local activity database.

Exercise: invent an unknown tool name in a fixture and predict the stored category. Add a reviewed mapping to TOOLS, assert the new category and rerun tests. Explain why adding a category should never require storing the command itself.
