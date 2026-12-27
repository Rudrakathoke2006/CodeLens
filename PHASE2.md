# CodeLens 0.2 | Learn by tracing a dependency

Extract the ZIP first. Use CPython 3.12 on Windows x64. Double-click Start-CodeLens.cmd or run python live.py demo --open. The demo is a set of unrelated analysis fixtures. It does not run a bank. Offline Tree-sitter packages live in vendor. For another Python ABI or platform, use a clean source copy without vendor and install compatible packages with python -m pip install -r requirements.txt. The shipped extension targets the bundled Windows runtime only.

## First five minutes

1. Start on Accounts.java. The green destination Ledger.kt is another file in this folder. The gray Spring import has no unique match here. Click Ledger.kt to reverse perspective. You should now see Accounts.java as an importer. An arrow means imports, never executes.
2. Open API map and type POST. The transfer declaration links to gateway.ts line 4. Click the file. Follow the local dependency to audit.js. TypeScript and JavaScript can reference one another.
3. Open Code map and search count. Inspect its file and line. In the editor rename count to total, save and wait two seconds. Search total. Move Replay back one scan and search count again. Latest scan resumes live views. Activity always shows recent events.
4. Install the 0.2 VSIX using the README instructions. Start Tracking opens the same dashboard for the trusted workspace. Use a small project first. Recreate Claude hooks after upgrading because the extension path changes.

## Follow one file through the code

1. live.py scan walks a directory and ignores dependency folders, links and oversized files. Each accepted extension selects a grammar in engine.LANG. Source is decoded as UTF-8. A digest identifies changed text. The scanner rereads files each second. Only grammar instances are cached. This is full parsing, not incremental parsing.
2. engine.parser loads a native grammar. A grammar describes legal syntax. Parser.parse consumes bytes and returns a tree. A node has a type, a range and children. walk uses an explicit stack and pushes children in reverse order to visit source order. Tree-sitter rows start at zero, editor lines start at one. A broken parse produces a warning and omits the file from that scan.
3. inventory produces one dictionary per file. Imports describe module names. Symbols describe selected named classes, functions and methods. Routes describe a verb and a declared path. No project modules are executed. Python uses the built-in AST alongside Tree-sitter to follow FastAPI constructor aliases. Express checks a simple default import or require, app construction, then a method call with a static string and handler. Java and Kotlin use selected Spring mapping annotations with a Spring web import. This is heuristic evidence.
4. link runs only after all files are known. For ./audit from gateway.ts, normalize the folder and try extensions and index files. For Python try module.py or module/__init__.py. For Java and Kotlin compare the qualified import against package and symbol names. Only one candidate produces a local link. No candidates or several candidates stay unresolved. Package aliases, wildcard imports, build systems and runtime loading can change actual resolution.
5. The graph is directed. Each file is a vertex, each import an edge. For A importing B, A is upstream of B. draw filters edges touching the selected vertex and paints SVG curves from button coordinates. Only one hop appears, so cycles cannot cause infinite recursion. Looking through E edges costs O(E) per focus change, plus the file list and screen rendering. On compact screens columns stack.
6. record serializes files and errors into SQLite. /history returns the latest 100 snapshots and events. dashboard.html uses fetch every second. The API and code maps filter the selected snapshot. Incoming text uses textContent. Exported HTML and history can contain project paths, symbols and route strings. Keep them private.
7. Route discovery does not resolve class prefixes, router mounting, dynamic paths, deployment or authentication. A declaration is not proof that a server runs. Nested aliases and custom frameworks may be missed. Python teaching notes still come from observe.py. Other languages show structural evidence only. Scale estimates are illustrative.

## Verify and extend

Run python -m unittest -v for the backend regression suite. For browser checks install playwright in a development environment and use installed Edge or Chrome, then python check_ui.py. It opens a temporary copy, checks the three routes, follows graph links, checks layouts at two widths and tests replay. python package_release.py rebuilds the VSIX and ZIP. The preview image is a real dashboard capture.

Exercises: replace app.post with cache.get in gateway.ts. The transfer entry should vanish. Create audit.ts next to audit.js and watch the ambiguous dependency become gray. Remove your extra file to restore it. Try an invalid Python function and observe the warning. Explain why a missing file during a broken parse cannot prove a deleted service.
