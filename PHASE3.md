# CodeLens 0.3 | Architecture studio

## Start here

Extract the entire ZIP. On Windows x64 use CPython 3.12 and double-click Start-CodeLens.cmd. Or run python live.py demo --open. The native parsers are bundled. No model account is required. The fixture mixes independent examples. It has no functioning authentication, ledger or database. Never use it for transactions.

To use VS Code, install CodeLens-0.3.0.vsix from the Extensions menu using Install from VSIX. Open just the trusted demo folder and run CodeLens: Start Tracking. The extension opens the same local dashboard. Stop tracking before moving the project. Hook users should regenerate settings after an upgrade. See README.md for the standalone and extension data locations. Use only trusted folders. Your own Git root is needed to see real history. This archive intentionally contains no repository metadata.

## Your first investigation

1. Select POST /payments under Architecture. The mint card is a route declaration. The parameter payment is annotated Payment. Trace the blue handler to the two purple function cards and select transfers. The inspector shows the SQL declaration line and the line with the SQL string. A visible line means the analyzer found a reference. It does not prove the program will run.
2. The separate verify_user branch comes from Depends. Open demo/payments.py. The function raises an exception. This is a deliberate counterexample to the claim that a security-looking name proves working access control.
3. Choose Calls and select payments.py. Follow create_payment to book_transfer and write_entry. External calls appear as text on their caller. Choose Classes and follow Receipt to Payment and BaseModel. Explain the difference between calling a function and inheriting a type.
4. Choose ER diagram. Select transfers and read account_id → accounts.id. Follow accounts to customers. A foreign key identifies a referenced row. The arrow alone cannot establish uniqueness or optionality. Look in demo/schema.sql to see exactly which constraints were declared.
5. Select API map and search payments. Trace returns to the corresponding diagram. Review lists possible unused names such as decimal and middleware such as trace_request. Remove the decimal import from your working demo copy, wait for the next scan, then use replay to compare. Restore the line afterward.
6. For a cycle exercise create a.py containing import b and b.py containing import a in a scratch workspace. Review should report one group. Break one import and compare the next scan. Each group lists members alphabetically, not a path.
7. Git history shows recent committed changes in a repository root. It does not stage or modify files. Compare this against Replay, which records saved analysis snapshots whether committed or not.

## Source tour from the first byte to the screen

### Step 1. Input and storage

extension/extension.js uses spawn to launch live.py and passes editor saves through a JSON pipe. The backend also scans disk once per second, so CLI changes are visible. The save feed cannot identify the author. activity.py handles optional Claude events independently. The core works offline.

In live.py scan, pathlib enumerates files under the chosen root. The scanner skips common build directories, symbolic links and files over 500000 bytes. UTF-8 text becomes a content digest and a structured inventory. A digest is a change detector, not a backup. record compares serialized snapshots to avoid inserting repeated states. SQLite stores different snapshots in order. The browser receives the most recent 100. A parse error produces a warning. Do not treat an omitted file as evidence of deletion when a warning is present.

### Step 2. Convert syntax to data

engine.py uses Tree-sitter for five language families and selected symbol, route and import patterns. See PHASE2.md. architecture.py adds Python AST analysis and a separate SQL subset. An AST is a tree where each node represents a syntactic construct. For a call like book_transfer(payment), the Call node contains a function name and arguments. We read those nodes without importing the project. Names, line numbers and type labels are stored instead of executing functions.

### Step 3. Ten features and their decision rules

|Feature|How the code decides|When to be cautious|
|---|---|---|
|1. Call graph|python_detail.function walks statements with a stack. owner is the enclosing function. target is the called expression. The canvas links a unique same-file function name.|No dynamic dispatch, nested functions, cross-file binding or execution counts. Calls inside conditional branches may never run.|
|2. Class graph|ClassDef supplies bases, declared annotations and methods. A subclass points to its named base.|Inherited members are not expanded. Unmatched bases are references only.|
|3. Schema extraction|schema removes common comments and strings, finds simple CREATE TABLE blocks and tracks parentheses so DECIMAL(12,2) stays one field.|Only a teaching subset of SQL. No quoted identifiers, schema-qualified names, ALTER, dialect reconstruction or ORM migrations. Complex DDL may be skipped or misread.|
|4. ER diagram|Column and table-level single-column REFERENCES produce child-to-parent links. The inspector gives column names. A target requires one matching table.|Composite foreign keys, ambiguous names and runtime constraints require manual checking.|
|5. API contracts|For a recognized FastAPI decorator, join on its source line. Pair parameters with annotations. Prefer response_model over a return annotation.|A question mark means unknown. No automatic query/body classification, mounted prefixes, inferred JSON schema or validation guarantee. Express and Spring retain basic route discovery.|
|6. Middleware and access review|Detect Python middleware decorators, top-level add_middleware and selected Depends or Security calls. Inspect dependency implementations.|A name can be misleading. No security certification, registration order analysis, Annotated dependencies or complete policy coverage.|
|7. Circular imports|Build a directed graph using resolved imports. Two depth-first searches identify strongly connected components. A self-edge counts too.|External, ambiguous and dynamic imports can hide cycles. A cycle does not automatically cause a runtime error.|
|8. Unused imports|Compare top-level Python import bindings with loaded Name nodes. Aliases count under their local names.|Review candidates manually. Reflection, exports, side effects and scope shadowing can fool this rule. No package removal is performed.|
|9. Git changes|gitlog uses a read-only Git log with numstat. Parse date, short commit ID and up to 30 file counts per commit for the last 10 commits. Cache for 12 seconds.|No diffs, commit messages, user identity or uncommitted changes. Binary counts can be unavailable. Missing Git, timeouts and empty history appear as unavailable.|
|10. Interactive canvas|dashboard.html studio converts facts to cards and SVG arrows. A visited map prevents recursive calls from expanding forever. Click a node to inspect evidence. Pan by dragging blank space, scroll on touchscreens, zoom or fit.|The canvas lays cards out in alternating rows. Large graphs may overlap. Fit has a minimum zoom. Use small projects.|

The table describes a first implementation. In particular, Python-level semantics do not automatically apply to Kotlin, Java or JavaScript.

### Step 4. Work through the graph algorithm

For edges A → B, B → A and B → C, A and B can each reach the other. C cannot get back. The first traversal records finishing order. Reverse every edge and process vertices in decreasing finish order. Each new traversal isolates one mutually reachable set. Ignore singletons unless they import themselves. Both passes together cost O(V + E) time and space for V files and E local links. This bound describes cycle analysis only. The browser does additional name searches. The current scanner reparses files each scan.

### Step 5. How a payment reaches a table

The static chain is POST /payments → create_payment → book_transfer → write_entry → transfers. The final edge comes from a literal passed to execute containing INSERT INTO transfers. The database variable is deliberately undefined. The analyzer recognizes simple SQL keywords and table names in literal strings. Generated SQL, joins with aliases and unrelated methods called execute can produce missing or misleading matches. A verified runtime trace would require instrumentation and a working service.

### Step 6. Test and package

Run these commands in the extracted folder.

    python -m unittest -v
    python check_ui.py
    python package_release.py

The first command runs regression, real HTTP, simulated agent and architecture checks. The temporary Git fixture requires Git on PATH. The optional browser test uses Playwright and installed Edge or Chrome. Install playwright in your development environment separately. check_ui.py makes a temporary demo, tests interactions, checks two screen widths and writes preview.png. The release script packages the HTML, analyzer, extensions, wheels' installed files, tests and guides. It skips user databases and real repositories. The generated ZIP is placed beside the CodeLens folder.

### Step 7. Privacy and next experiment

Stored metadata can include private file paths, API paths, identifiers, SQL column names and Git change counts. Keep the database and exports private. The server is loopback only, with no per-user authentication. The scanner should run on small trusted local projects. Do not share your exported snapshot without inspection.

Try a second Python endpoint returning Receipt. Predict which cards should appear before saving. Write one test in test_phase3.py for the new request and response. Compare your prediction to the diagram and explain any mismatch using the source lines. Your first independent extension could be handling a simple self.method() call by resolving self to the enclosing class.
