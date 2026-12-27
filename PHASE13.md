# CodeLens 0.13.0 | Production readiness and validation

## Run it

Extract the whole ZIP. Open Phase13-demo.html in a browser and choose Validation lab. This is the fastest offline path. For live tracking use Python 3.12 on Windows x64 and run Start-CodeLens.cmd or the following from PowerShell inside CodeLens.

    python live.py demo --open

Use the address printed in the terminal and keep the server running. Install CodeLens-0.13.0.vsix using Extensions → Install from VSIX for VS Code. Earlier guides document the corresponding features and refer to historical filenames. Use the Phase 13 files supplied here.

The Validation lab reads bundled measurements, not the visitor's computer performance. Readiness queries the currently running local service. Download data exports the embedded JSON and an optional aggregate study result. No hosted service, external AI key or new Python dependency is required for the Windows demonstration.

## Trace the business logic

Start with the button in studio/main.tsx. It dispatches proof-open. presentation.py reads validation.json and embeds it in proof.html. The browser renders the dashboard. The live Readiness tab fetches /readiness from live.py. The server counts retained hook receipts and reports schema version, activity pause and path suppression. No project edit is required to inspect the report.

### 1. Real agent acceptance harness

Use a disposable test directory. Install the correct hook using PHASE12.md, enable path capture for this test and use the same CODELENS_DATA location for the CLI and editor. Run one command at a time and follow its prompt in the named agent.

    python accept_host.py "C:\Projects\BankTest" codex
    python accept_host.py "C:\Projects\BankTest" cursor
    python accept_host.py "C:\Projects\BankTest" claude
    python accept_host.py "C:\Projects\BankTest" antigravity

The harness generates a unique filename, observes new hook-originated edit receipts and checks that the source contains the requested line. Simulated and MCP-only events do not qualify. After 180 seconds without both signals it reports an inconclusive result. An editor may lack structured paths. This test cannot authenticate the caller. No external agent was asked to spend subscription credits during packaging. Host version detection and simulated payloads do not count as acceptance.

### 2. Cross-platform execution

The bundled parser binaries target Windows x64 CPython 3.12. On Linux or macOS use a Python 3.12 virtual environment and install the pinned requirements. Native wheel availability varies. Run python -m unittest -q without -S there. engine.py selects vendor on Windows Python 3.12 only. The CI matrix targets three operating systems. Non-Windows results require actual runs.

### 3–5. Model, repository and concurrency benchmarks

Use Python 3.12 and Node 24 in the extracted folder.

    python validate13.py --files 1000 --output new-run.json
    python validate13.py --files 1000 --local-model --output model-run.json

Three scans of a temporary synthetic project produce the median. The maximum selectable size is 10,000 files. Eight worker threads replay 240 unique receipts twice. A database transaction checks pause status, inserts the unique activity and writes matching telemetry. SQLite serializes writes. The retry timeout is eight seconds. The harness checks joined row counts and duplicates. A timeout is a failed run.

Optional local inference uses the existing loopback adapter and a suitable installed generation model. Three synthetic questions produce output, timing, citation flags and token counts when provided. Review generated text manually. The adapter can return no usable model. This release has no real inference measurements. Avoid replacing validation.json until you have reviewed a run. The live page embeds validation.json on reload. Repackage to refresh the offline demo.

### 6–8. Schema, recovery, retention and privacy

Schema version 13 adds an indexed receipt identity table for future hook-only observations. Existing Phase 12 activity remains available. Old events are not relabeled as verified hooks. Startup refuses unknown future schema versions. First work on a copy and stop all writers before maintenance. Use trusted CodeLens databases only.

    python maintenance.py demo --backup history-before.sqlite
    python maintenance.py demo --days 30
    python maintenance.py demo --days 30 --apply --backup history-retention.sqlite
    python maintenance.py demo --recover-from history-before.sqlite --into recovered-state

The second command previews counts. The third explicitly deletes records and requires a new verified backup. It removes expired activity, linked metadata and old snapshots, clears stale prompt references and invalidates the vector cache. The latest scan is preserved even when old. A shorter retention period can reduce month-to-date usage totals. Backup files and browser storage have independent lifetimes. This is logical deletion, not secure media erasure. No real project records were purged by this release.

Recovery creates a separate directory. To inspect the recovered state for the same project in a new PowerShell terminal run

    $env:CODELENS_DATA = (Resolve-Path recovered-state).Path
    python live.py demo --open

Set the following environment variable before starting any activity writers to omit relative paths in new activity records.

    $env:CODELENS_HIDE_PATHS = '1'

Use python activity.py demo --pause and --resume for capture control. These controls leave previous history untouched. The source scanner still retains paths for architecture mapping. Stop the server to stop scans. Existing exports, backups and browser storage can disclose project metadata. Use a private directory. The Readiness tab shows the server's environment, not the configuration of every external editor process.

### 9–11. CI, distribution and integration environments

.github/workflows/validate.yml defines tests on Windows, macOS and Linux, a Windows ZIP artifact and a Docker smoke job. Place the extracted CodeLens contents at your repository root if using the workflow. It has not been pushed or triggered. The workflow publishes build artifacts to the workflow run, with no public deployment.

The Dockerfile and compose.yaml define a network-disabled, non-root snapshot job. It writes a demo report instead of exposing the live server. The Docker engine needs to be running. Use an empty out directory writable by container UID 65532.

    docker compose config --quiet
    docker compose run --build --rm snapshot

Check out/report.html. Dependency installation requires network during the image build. The runtime disallows network access. The Windows host validated the Compose configuration but Docker Desktop could not start. Image execution is pending.

### 12–14. Recommendation, hallucination and compression evaluation

Read eval_rank.cjs and validate13.py. A recommendation matches when the sole winner equals the predefined answer. Match rate equals matching cases divided by the total. Citation checking compares seven labeled outputs with rag.grade. Compute missed unsupported statements divided by all unsupported statements. The results include a deliberate semantic blind spot. Bytes saved equal 100 times one minus grouped bytes divided by original bytes. Token savings require two actual tokenizer or model counts for the same model and settings. See RESEARCH.md for data and interpretation.

### 15. Student learning study

Validation lab → Learning study accepts one pre,post pair per line from 0 to 100. For each pair calculate post minus pre. Mean change is the sum divided by n. Sample standard deviation equals the square root of the sum of squared deviations from the mean divided by n minus one. It is undefined for one pair. The download contains aggregate statistics only. Closing the dialog clears entries. Do not enter names. No student outcome data has been collected.

### 16–18. Research, engineering documentation and viva

RESEARCH.md is a working paper with the engineering pilot, a participant study plan and limitations. This file is the operational and business logic guide. Read PHASE2.md through PHASE12.md for earlier module design. VIVA.md provides a seven-minute demo, examiner questions and an offline fallback.

## Rebuild and verify

Use Node 24, npm and Python 3.12. Install the Playwright Python package and have Edge or Chrome available for browser checks. The packaged frontend is already built.

    npm.cmd --prefix studio ci
    npm.cmd --prefix studio run build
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

The packager checks both archives. Run it from a development copy, since it regenerates release files. The evidence describes a local engineering prototype. Hosted CI, external clients, target platforms, representative production workloads and a properly approved student study require separate acceptance.
