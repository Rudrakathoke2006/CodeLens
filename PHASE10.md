# Phase 10 | Study studio

## Your first session

1. Extract the whole ZIP. Open Phase10-demo.html for offline practice with the banking example. To study a live folder on Windows x64 with Python 3.12, use PowerShell in CodeLens.

       python live.py demo --port 8765 --open

   Replace demo with a quoted project path when ready. Keep the terminal running. Check the printed address. Use the same browser profile, host and port on future days to keep browser progress available. If the port is occupied the server may choose another. The extension installer is CodeLens-0.10.0.vsix.
2. Choose Study studio in the workspace sidebar. Open a step under My path. Find that file and line in your editor. Describe what the declaration does before looking at its callers.
3. Choose Test this step. For an endpoint type the method, one space and the route when asked for recall. After grading, choose Quiz again to repeat the same card or Next question to switch.
4. Try Viva. Write your answer, reveal the rubric, tick only criteria you met and continue through three rounds. Try Compare and Explain. Export before closing the dialog if you want to keep your written answers.

## How evidence becomes a lesson

The scanner records a snapshot of files. Each file has a path, revision and detected language, along with arrays of imports, symbols, tables and routes. Open studio/model.ts to see these shapes. The button in studio/main.tsx sends the viva-open event. study.html takes the latest snapshot when the dialog opens, even if the architecture replay is paused earlier. This keeps questions stable during an edit. Close and reopen to refresh.

study.js implements the learning rules separately from the interface. Start with deck, then read record, path and stats. A card is an object with a topic, source reference, expected answer, prompt, study hint and comparison category. The ID combines path, revision, topic, line and answer. An edit changes the revision, so even a comment can restart that file’s cards. Other files retain their history. To limit repetition, each file contributes at most five entries per declaration category plus its language. The scanner can miss dynamic behavior. Verify ambiguous evidence in the actual source.

## Twelve features, step by step

1. **Personal path.** Sort cards by scheduled review, unseen evidence and upcoming review. Within a group prefer the earliest due time. Show the first five. This is a repeatable scheduling rule. It does not claim to predict a student's ability.
2. **Interview question generation.** Insert actual file paths and line numbers into topic-specific questions. For example, a route record yields a question asking which endpoint is declared at that location. The expected answer comes from the scan. No cloud model or API key is required.
3. **Interactive walkthrough.** Follow the numbered source steps. A resolved import points toward a file. A table lists detected fields. The final step asks you to predict consequences and verify them with callers or tests. Keep the editor open because the walkthrough shows metadata rather than complete file contents.
4. **Architecture viva.** Explain the selected component, analyze a failure, then defend an alternative under heavier demand. The selected evidence anchors all three prompts. The interviewer uses fixed prompts so another student can repeat the exercise.
5. **Adaptive quiz.** Start with recognition when other distinct answers of the same topic are available. After a correct response the same card switches to typed recall. A miss resets its streak. If no distractor exists, type the answer from the start. Matching is case-sensitive after trimming outside spaces. Exact spelling can penalize equivalent answers.
6. **Gap detection.** A card with an incorrect last attempt is a gap. A later correct response clears that flag. Progress shows topic totals and a shortcut to practice gaps. An unseen item is unknown. If there are no gaps the shortcut selects normal practice.
7. **Spaced repetition.** Each miss schedules review in ten minutes. Consecutive successes schedule 1, 3, 7, 14 and then 30 days. Due time equals the current time plus interval in days multiplied by 86,400,000 milliseconds. Manual practice remains available early and changes the next due date. There are no background notifications.
8. **Technology comparisons.** Five scenarios cover REST and GraphQL, PostgreSQL and SQLite, libraries and services, test boundaries and language tooling. Choose an option and inspect the trade-off. The initial exercise follows the selected topic. These are hypothetical scenarios, independent of the agent’s actual choice.
9. **Explain your code.** State the purpose, mechanism and verification method. Read the evidence hint. Award one point each for a specific source reference, mechanism or trade-off and a test or measurement. Free text is self-assessed. CodeLens does not certify its correctness.
10. **Understanding score.** Quiz accuracy is rounded 100 × correct attempts / graded attempts. Three correct answers out of four give 75%. No attempts gives an ungraded state. Repeating a card affects accuracy. Pair it with coverage before drawing conclusions. Written ratings stay separate.
11. **Analytics.** Coverage equals distinct current cards attempted divided by current cards. Progress groups accuracy, gaps and coverage by topic and shows recent self-ratings. The browser stores up to 100 self-ratings for the project. This is a study aid, not an employability rating.
12. **Viva report.** Export viva-preparation.txt for the current score, source references, questions, answers, hints, comparison exercises, review dates, self-ratings and submitted written responses from this opening of the dialog. Treat it as private project material.

## Storage and privacy

The browser saves quiz records and ratings under a key based on the project folder name. Projects with identical names on the same origin can share records. Use distinct folder names or browser profiles. Clearing site data removes progress. Local file storage policies vary. If storage is blocked, the current page keeps progress in memory. The text export is a study document, not a restorable backup. Submitted writing is held in memory for the open session. No training dataset or external AI tokens are used.

## Practical exercise

Try a wrong answer on purpose. Observe the gap and review time. Correct it, inspect the new date and compare accuracy with coverage. Edit a comment in a copy of the source file, wait for the scan, reopen Study studio and explain why the old score is excluded. For your viva, explain how this prevents credit for stale code and why finer-grained symbol revisions could improve it.

## Build and test

See PHASE8.md for npm and browser prerequisites. The ZIP already includes the built frontend. The Python presentation module embeds study.html and study.js at page generation time. Rebuild the TypeScript bundle when changing the sidebar. Regenerate the demo and ZIP after edits.

    npm.cmd --prefix studio ci
    npm.cmd --prefix studio run build
    python -S -m unittest -q
    node --test test_study.cjs test_requirements.js test_ranking.js test_sidebar.cjs
    python check_study.py
    python check_studio.py
    python check_lab.py
    python check_ui.py
    python package_release.py

The Node tests exercise card identity, ordering, scoring and future dates with controlled timestamps. Browser tests use a temporary demo and verify navigation, grading, self-ratings, mobile width, reload persistence and the exported file. An elapsed month is simulated in the scheduling tests. No long-term human learning study has been performed.
