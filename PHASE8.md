# Phase 8 | Learn the architecture workspace

## Start with one question

Where does a request enter the banking app, and which files might a change affect? Start with the map. Select an endpoint, follow its source, then look at dependencies. Keep the source file open beside the map so you can verify each claim.

1. Extract the whole ZIP. Double-click Phase8-demo.html for a standalone demonstration. No server, npm, model or API key is required. The five stages illustrate one possible build order. They were assembled from the demo files, so they cannot establish who wrote the code or why.
2. For live tracking on Windows x64 with CPython 3.12, run Start-CodeLens.cmd or open PowerShell in the extracted CodeLens folder and run the command below. Keep that terminal running. Use the URL the terminal prints. Stop with Ctrl+C.
   
       python live.py demo --open

3. To observe your own project, replace demo with its quoted folder path. Work on a trusted project. Treat snapshots and exported reports as private because they can reveal project information. If an offline page stays unchanged after edits, switch to the live URL.
4. For VS Code, choose Extensions, the three-dot menu, Install from VSIX, then CodeLens-0.8.0.vsix. Open a trusted project and expand CodeLens in Explorer. Start tracking from there. You can use this instead of starting a separate terminal server.

## Follow the data from scratch

A scan is one observation of a folder. The scanner identifies files, declarations, imports, routes and SQL tables. See engine.py and architecture.py, then PHASE2.md for the parsing rules. The live service stores observations in SQLite. The dashboard reads up to 100 recent observations from /history, normally polling about once per second. Edits between scans can be missed. A recorded agent event or decision note can add evidence. A diagram alone cannot reveal private agent reasoning.

Open dashboard.html and find studioData. This bridge passes the dashboard data into the React workspace. In studio/model.ts start with the types. A Scan describes a snapshot, a Source describes a file, an Item represents a visible object and a Link connects two objects. The graph function transforms the selected data into items and links. React displays the result. Selecting a card changes the interface without editing your project. This separation lets the 2D and 3D views share the same evidence.

## The 18 features and their business rules

1. **React and TypeScript workspace.** Read studio/main.tsx. React components are functions that describe the screen for the current state. State includes your mode, filters, selected item and replay position. TypeScript checks the expected shapes during development. The earlier dashboard tools remain available through navigation. Use the Workspace button to return.
2. **Design system.** In studio/style.css find the shared colors, borders, spacing and card styles. The navigation chooses the task, the canvas shows relationships and the inspector explains one object. Change a shared color once and rebuild to study the effect across components.
3. **Light and dark themes.** Switch themes while inspecting the same item. The palette changes independently of the scan. The earlier tools retain their own styles.
4. **System diagram.** React Flow positions custom cards and draws connections. When declarations exist, the system view focuses on route files. Read a row from route to declaring file to import summary. Expand the summary for details. Without routes it can show ordinary files. A declaration is evidence of a possible endpoint. It cannot prove a request succeeded.
5. **Dependencies.** The importer points to its resolved target. A target must match a visible file to receive a direct connection. Other imports are grouped. Before assuming a package is missing, clear filters and check the source. Dynamic imports and runtime wiring may escape static analysis.
6. **Spatial view.** In studio/space.tsx Three.js maps canvas coordinates into scene units using x/62 and −y/50. A sine function adds visual depth. Depth carries no performance or risk score. Arrowheads convey direction. Orbit, zoom, click a node or double-click to reset. A ray projected through the pointer identifies the clicked mesh. Cleanup releases graphics resources.
7. **Animated replay.** Compare consecutive file maps by path. A new path means added, a missing path means removed and a changed revision means edited. A rename may appear as removal plus addition. Replay advances at 1200 milliseconds divided by speed, so 2× takes 600 milliseconds per step. These are presentation intervals. The sample adds account.py, then audit.js and gateway.ts, Accounts.java and Ledger.kt, schema.sql and finally payments.py.
8. **Expandable clusters.** Group by first directory, falling back to language for root files. Expand a group to see its members. Use this to navigate large projects. Confirm actual service boundaries with deployment configuration.
9. **Database view.** Inspect parsed tables, primary keys and foreign keys. A primary key identifies a row. A foreign key references another table. A connection requires an unambiguous target. Cards preview up to five entries. Use the inspector for the full parsed list. Dragging adjusts the diagram only. This is a read-only schema explorer with no database migrations.
10. **Resizable inspector.** Drag the divider or focus it and use arrow keys. Give long names more room. Narrow screens stack content and collapse navigation to keep the map usable.
11. **Command palette.** Press Ctrl+K, type a tool name and press Enter to open a match. Escape closes the dialog. This also provides a route to earlier features including requirements and local Q&A.
12. **VS Code sidebar.** extension/package.json declares the view. extension/sidebar.js requests a small summary from live.py over loopback about every three seconds while visible. It presents scan counts, tracking controls and access to agent setup. The summary avoids sending whole files to render counts.
13. **Search and filters.** Search paths, imports, routes, symbols or tables. The language constraint also has to match. The graph takes at most the first 150 matching files to limit rendering work. Narrow the search to find files beyond that window.
14. **Map navigation.** Pan to follow relationships, zoom to read labels and fit the graph to recover the overview. The minimap provides orientation on larger screens. On compact screens it yields space to the graph.
15. **Accessible interaction.** Use Tab to locate controls, follow focus outlines and use keyboard alternatives where provided. Reduced-motion preferences limit interface transitions. Prefer the 2D inspector for reading details. The spatial experience still relies on pointer interaction.
16. **Recovery states.** Wait for the first scan before drawing conclusions. For empty matches clear search and language restrictions. If WebGL2 is unavailable use the 2D map. For a disconnected service check the terminal and reopen the printed URL.
17. **Overview.** Check the selected scan and counts before inspecting individual nodes. A single file can declare several routes. Filtering and clustering also change card counts. Counting cards is therefore an unreliable measure of codebase size.
18. **Guided learning.** Follow the workspace tour and inspect a node. Explain the relationship in your own words, then open the source and check it. Use earlier decision notes to distinguish a stated reason from an inference.

## Rebuild and verify

The release already contains workspace.js and workspace.css. To modify the frontend, install Node with npm, edit the studio sources and run these commands in CodeLens. npm ci restores locked dependencies. The build checks types and bundles the frontend. presentation.py embeds the assets for the browser. package_release.py regenerates the sample, extension and ZIP. Rebuild before packaging any source changes.

    npm.cmd --prefix studio ci
    npm.cmd --prefix studio run build
    python -S -m unittest -q
    node --test test_requirements.js test_ranking.js test_sidebar.cjs
    python -m pip install playwright
    python check_studio.py
    python check_ui.py
    python package_release.py

The browser checks require a compatible local browser. The sidebar test simulates the VS Code API. Manually verify the installed extension in your own editor as well. Automated checks cannot certify every GPU, editor, accessibility configuration or project layout.

For a viva exercise, copy demo, start a live scan on that copy, add a comment to payments.py and save. Wait for the next scan. Predict an edited path with unchanged route structure. Now rename the file and compare the two observations. Explain why snapshots can detect changes yet cannot identify the developer's intent. This distinction is central to trustworthy build explanations.
