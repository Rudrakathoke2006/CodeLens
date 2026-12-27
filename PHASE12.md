# Phase 12 | Agent pulse

## Start with a controlled build

Extract the entire folder. Open Phase12-demo.html, choose Agent pulse and inspect Timeline. All four sources in this example are simulated. They illustrate the event format. No real agent subscription is used. For a live practice run use Windows x64 with Python 3.12. In PowerShell inside CodeLens run

    python live.py demo --open

Leave it running. In another PowerShell window in the same directory run

    python activity.py demo --pulse-demo

Watch the timeline update. The sample creates a prompt marker, an edit attempt and a reported outcome for each adapter. Compare the Decisions and Collaboration views. Usage stays unknown because simulated receipts are excluded. Stop the server with Ctrl+C.

## Connect an editor

Use one trusted local test project. For the extension install CodeLens-0.12.0.vsix using Extensions → Install from VSIX. Use CodeLens Start Tracking and Agent Tracking Setup. The setup creates a draft. Review paths, merge only the desired hooks into your existing configuration and follow the editor's approval flow. To use standalone mode instead, start live.py with the project folder and generate a draft using one of these commands.

    python activity.py "C:\Projects\Bank" --config codex
    python activity.py "C:\Projects\Bank" --config claude
    python activity.py "C:\Projects\Bank" --config cursor
    python activity.py "C:\Projects\Bank" --config antigravity

See PHASE4.md for hook examples. The default storage directory is next to activity.py. If combining standalone and extension installations, set CODELENS_DATA to the same private absolute directory in every host environment before starting them. On PowerShell you can set it for a terminal and its child processes with the following command.

    $env:CODELENS_DATA = "$HOME\CodeLensData"

Use the same resolved project path. Restart editors from the configured environment. Verify with a harmless edit in a test file. Do not install a duplicate hook. Recreate drafts when moving the project or updating the extension. The ZIP does not change your editor settings.

## Follow the 18 features through the code

1. **Unified event format.** activity.py validates host payloads and converts them to an origin, event stage, normalized tool, scoped path, short session digest and optional deduplication key. Capture writes the activity and telemetry rows together in one SQLite transaction. Previously captured events still appear with missing fields.
2. **Claude Code.** The .claude/settings.local.json draft covers prompt submission, tool events, failure and lifecycle signals. It stores a prompt marker, never the raw prompt.
3. **Codex.** The .codex/hooks.json draft handles lifecycle and tool receipts. An apply_patch event may have no structured path. The adapter deliberately avoids parsing arbitrary command text.
4. **Cursor.** The .cursor/hooks.json draft includes afterFileEdit and tool events. The generated subset has no prompt hook. Use explicit MCP markers if your integration can supply them.
5. **Antigravity.** The .agents/hooks.json draft uses the native toolCall structure. Session start and pre/post tool events are supported. Client versions and permissions affect delivery. See the limitations below.
6. **MCP server.** agent_mcp.py exposes record_event and project_brief over newline-delimited JSON-RPC on standard input/output. No extra listening port is required. See the setup below.
7. **Cross-editor synchronization.** The database filename is derived from the canonical project root. Multiple editors using the same root and storage directory write to the same file. The dashboard polls /history about once a second. This is same-machine sharing. It does not synchronize computers.
8. **Prompt-to-code links.** For a session with an ID, find the most recent earlier prompt, start or end marker for the same source and session. Only a prompt creates a link. Stop and session boundaries break it. Check the referenced path against the latest scan. This sequence is evidence of timing, not proof of authorship. Links may reference an event outside the last 100 displayed.
9. **Tool timeline.** Filter by source. PreToolUse is an attempt. PostToolUse is a returned tool call. A failure event has its own stage. A missing post event cannot prove failure or success.
10. **Decision capture.** A structured receipt records one choice and one reason from the allowed vocabularies in activity.py. Unknown choices are not interpreted as evidence. To expand the catalog update CHOICES and REASONS and add tests.
11. **Model and token analytics.** Only explicit incremental receipts contribute. Group by source and model family. Total = sum of input plus output over unique non-demo receipts in the current UTC month. A receipt ID must be unique within its origin. Send provider data only, never inferred counts, overlapping totals or cumulative session snapshots. Cached or reasoning tokens are not separately tracked. Ordinary hook calls may provide no usage at all.
12. **Monthly estimate.** Multiply month-to-date reported tokens by calendar days in this UTC month and divide by today's day number. On day 10 of a 30-day month, 4,000 reported tokens gives 12,000 projected. Missing days and partial reporting bias this estimate. It cannot reveal subscription balances, reset times, price or availability.
13. **Local inference fallback.** Context brief always builds a rule-based digest. Summarize locally tries a suitable installed model through the existing Ollama loopback adapter. It sends at most 1,600 characters of the digest. Model output is labeled as inference. Offline files, unavailable models and errors leave the digest usable. No paid cloud provider is called by Agent pulse. Local models still consume compute.
14. **Context compression.** Group repeated origin, stage, tool, file and decision combinations and count occurrences. Keep the 12 newest distinct groups. Export the brief as text. Grouping loses timing, session boundaries and older groups. It is not a lossless history or a measured token saving.
15. **Provenance.** Reported choices are agent assertions. Inferred candidates use routes, tables or selected imports in the current scan. The first 150 matching files are inspected in this view. Inferences do not disclose private model reasoning.
16. **Live architecture.** Counts, path-to-symbol details and the existing Overview graph update from observed snapshots. Save files to disk and wait for the next scan. Unsaved buffers and very short intermediate states may be missed.
17. **Privacy.** Raw prompt text, tool bodies, shell commands and whole responses are not persisted by these adapters. The activity database retains names, relative paths, timestamps, session digests and selected metadata. Digests are pseudonyms. Paths, local snapshots and exported briefs can still contain sensitive information. Use private storage. Pause activity with python activity.py demo --pause and resume using --resume, substituting the project folder. Pause affects event receipts, not the separate source scanner. Stop the live server to stop scanning.
18. **Multi-agent collaboration.** The sidebar displays the share of recent events per source. Collaboration groups events by shared path and includes other sources touching the selected source's paths. Reads, requests, failures and returns are all included. Overlap alone cannot identify a handoff or conflict.

## Try MCP locally

Use a client that supports stdio tools. Adapt this example to its configuration format. Replace all paths with absolute paths. Run only against a trusted project. The project_brief tool can return path metadata to the calling client. If the client uses a cloud model, that client may transmit tool results externally.

    {
      "mcpServers": {
        "codelens": {
          "command": "C:/Python312/python.exe",
          "args": ["-I", "C:/Tools/CodeLens/agent_mcp.py", "C:/Projects/Bank"]
        }
      }
    }

After initialization, list tools. Call record_event with separate arguments like these for a test folder only. The last example contains illustrative numbers. Using it on a real project would distort its totals.

    {"host":"codex","session":"trial","id":"p1","kind":"prompt"}
    {"host":"codex","session":"trial","id":"e1","kind":"edit","path":"payments.py"}
    {"host":"codex","session":"trial","id":"d1","kind":"decision","choice":"PostgreSQL","reason":"Transactions"}
    {"host":"codex","session":"trial","id":"u1","kind":"usage","model":"GPT","input":120,"output":48}

Use a distinct event ID for each submission. Retries should reuse the same ID. A session must match the original hook session to link across transports. Use project_brief with an empty object to retrieve bounded evidence. MCP does not automatically intercept prompts or billing. Host and model labels are supplied by the caller and are not independently authenticated.

## Verification and viva

Run from the extracted directory with the browser prerequisites in PHASE8.md. The frontend is prebuilt. Rebuild via npm.cmd --prefix studio ci and npm.cmd --prefix studio run build after TypeScript edits.

    python -S -m unittest -q
    node --test test_reason.cjs test_study.cjs test_requirements.js test_sidebar.cjs test_ranking.js
    python check_pulse.py
    python check_studio.py
    python check_lab.py
    python check_study.py
    python check_reason.py
    python check_ui.py
    python package_release.py

test_agents.py sends representative payloads through actual hook commands. test_pulse.py starts the stdio server, checks deduplication and isolation and exercises invalid inputs. check_pulse.py tests the live browser, simulated sources, download, narrow layout and missing and mocked model responses. Each real editor still requires a local acceptance run. Explain in your viva why grouping by path cannot prove authorship, why unreported tokens remain unknown and why repeated IDs should not increase totals.

## Integration references

[Claude hooks](https://code.claude.com/docs/en/hooks) · [Codex hooks](https://developers.openai.com/codex/hooks/) · [Cursor hooks](https://cursor.com/docs/agent/hooks) · [Antigravity hooks](https://antigravity.google/docs/hooks/) · [MCP architecture](https://modelcontextprotocol.io/docs/learn/architecture)
