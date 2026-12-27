# CodeLens • Local Build Explorer

Follow changes to a project and explore its architecture, API routes, dependencies and agent activity in a browser dashboard.

## Start on Windows x64
Install 64-bit Python 3.12 and make python available on PATH. Open one trusted local project folder. Expand CodeLens in Explorer and choose Start tracking. Stop tracking ends the local server.

## Connect an agent
Use Connect Agent to select Claude Code or Cursor Agent. Install the vendor CLI separately. Check connection, sign in with the provider and verify an edit in a temporary folder. Use the CodeLens user settings for a custom absolute CLI path. For Cursor on Windows you can select its official index.js next to the bundled node.exe. Use only trusted vendor installations.

Running tasks or probes may consume account credit. Review changes in version control. Authentication and permissions depend on the vendor. Signed-in editing has not been verified for this build. Native Stream Setup includes instructions for Codex.

## Data and limitations
The server listens on loopback. File metadata, symbols and activity are stored locally. Local history can contain sensitive information. Avoid shared machines. No bundled hosted service or model weights. Provider tasks send prompts to the selected provider. Optional cloud answers require configuration. Local search can miss symbols and infer incorrect explanations. Review the linked code. A large initial scan may take minutes.

[Project source](https://github.com/Rudrakathoke2006/CodeLens/tree/codex/phase-23) • [Report an issue](https://github.com/Rudrakathoke2006/CodeLens/issues)

## Description search
New Python scans include compact word fingerprints from documentation. Treat stored history as sensitive. For best results verify each path and line. See Validation lab for measured accuracy.

## Local semantic search
Choose MiniLM in the live question panel after caching all-MiniLM-L6-v2 and installing sentence-transformers in your Python environment. Set buildExplorer.pythonPath in user settings and reload. No model weights are bundled. New Python documentation excerpts stay in a bounded in-memory cache. Never treat a guessed match as proof.

## IDE hooks
In Agent Tracking Setup select Claude or Cursor, review the generated JSON and choose Create hooks to write missing settings. Existing files require a manual merge. Hooks contain local paths, invoke Python even after closing VS Code and may need refreshing after upgrading the extension. Keep settings local. Remove only the generated entries to disconnect.

## Verify a connected editor
After creating hooks and restarting the provider, choose Connect Agent > Verify an IDE edit. Follow the prompt in the same project. The check waits three minutes for a new edit hook and the expected temporary file. Remove the generated check file after review. A match confirms local event flow only. Signed-in provider testing remains pending.

## Version upgrades
Agent tracking setup can refresh a versioned path in an otherwise unchanged generated settings file. Review the preview first. A backup is written next to the settings file. Keep both files out of Git. Customized settings still require a manual merge. Sidebar receipts show the last recorded event for each provider. They do not establish current sign-in status.

The sidebar checks hook settings separately from recorded events. A configured hook does not establish sign-in. Verify a real edit after changing settings.
