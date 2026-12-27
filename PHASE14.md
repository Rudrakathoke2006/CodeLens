# Phase 14 | Integration and release checks

Extract the ZIP. For an offline tour open Phase14-demo.html → Validation lab. For a live workspace use Windows x64 Python 3.12 and run python live.py demo --open. Install CodeLens-0.14.0.vsix from the VS Code Extensions menu. The Git checkout needs Python requirements and a frontend build. See the workflow for a clean build recipe.

## What changed

1. The scanner hashes source content and keeps up to 2,000 parsed results for files smaller than 20,000 characters. Hits are deep-copied and linked again so a new dependency can resolve without reparsing its callers. Each scan still walks and reads the project. The local pilot median for 1,000 synthetic files was 1,705 ms versus 3,491 ms in the previous run. Filesystem caching and background load were uncontrolled. The first scan still took 16,576 ms.
2. The evidence checker now flags new content words absent from cited records. This catches the unsupported blockchain claim and can reject legitimate paraphrases. The check cannot establish factual truth or reasoning quality. validation13.json preserves the previous pilot. RESEARCH.md describes the earlier baseline.
3. The optional local provider loads safetensors on CPU, never executes downloaded model code, limits generated replies to 64 tokens and uses evidence fallback. Run the commands below in an isolated Python environment. Model downloads require network and are kept out of Git and the ZIP.

       python -m pip install torch transformers sentence-transformers
       python model_setup.py
       python verify_ai.py
       python live.py demo --open

   Select Ask CodeLens, MiniLM and SmolLM2 CPU. Restart after installing. The tested Windows environment used Python 3.12.6, torch 2.13.0+cpu, transformers 5.14.1 and sentence-transformers 5.6.1. verify_ai.py writes ai-results.json separately. The packaged validation.json embeds the measured run for offline review.

4. The retrieval test asks four predefined questions. A hit means the expected source appeared in the first three results. All four hit. Each generation was rejected by the answer gate, returning extractive evidence. Three standalone draft trials also failed citation checks. This is a functioning inference pipeline with an unreliable small model. The prompt-only compression experiment used the SmolLM2 tokenizer without special tokens. It counted 499 versus 15 tokens for highly repetitive input, not general subscription savings.
5. Use python host_probe.py codex or replace codex with claude, antigravity or cursor. This intentionally calls a real CLI under your account and may consume usage. A new temporary Git folder contains only the hook configuration and synthetic test file. There are no persistent editor changes. A passing test requires the exact new file plus either its corresponding hook or a Codex MCP receipt. Explicit self-report is not automatic interception. The earlier accept_host.py remains available for a configured editor UI. Choose a separate disposable project. Avoid using private repositories for tests.
6. The local Codex edit and MCP receipt passed. Native hooks did not report the edit. Claude sent session and prompt markers but lacked authentication. Antigravity completed the edit with SessionStart, PreToolUse and PostToolUse receipts after switching to an explicit write request. Cursor Agent reported an authentication error. Sign in locally to Cursor Agent and Claude Code before retrying. See PHASE12.md for installing reviewed hooks manually.
7. Docker uses a non-root offline export container with network disabled at runtime. The compose job needs an out folder writable by UID 65532. Run docker compose config --quiet then docker compose run --build --rm snapshot. Inspect out/report.html. Local Docker Desktop failed its WSL version check with Wsl/CallMsi/ERROR_FILE_NOT_FOUND. The GitHub Ubuntu runner built the image and verified the generated report. A runner-side smoke test and local Windows engine readiness are distinct.
8. GitHub Actions runs Python, Node and repository benchmarks on three operating systems plus a Linux container smoke test. Windows assembles the downloadable release including its platform-specific dependencies. CI produces artifacts without deploying a public service. Use the run logs to verify status.

## Local verification

    python -m unittest -q
    node --test test_reason.cjs test_study.cjs test_requirements.js test_sidebar.cjs test_ranking.js
    python check_validation.py
    python check_studio.py
    python check_pulse.py
    python check_reason.py
    python check_study.py
    python check_lab.py
    python check_ui.py
    python package_release.py

For the browser checks install Playwright and Edge or Chrome. For recovery, retention and the proposed student study see PHASE13.md and RESEARCH.md. No participant results are claimed.

