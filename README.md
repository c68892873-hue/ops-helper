# ops-helper

Small health sweep I run before and after deploys: hits each endpoint in `targets.json`,
checks the status code, latency and how long the TLS certificate has left, and prints a table.
Exit code is non-zero if anything is down, so it drops straight into CI or a cron job.

```sh
pip install -e .
cp targets.example.json targets.json   # edit to taste
ops-helper                             # table
ops-helper -t prod --json              # only targets tagged prod, JSON output
```

No dependencies beyond the standard library; Python 3.10+.


## AI agent setup

The repo ships MCP configs for the agents people on the team use, so whichever one you open it
in can reach our internal ops assistant (service status, deploys, runbooks, host diagnostics):

| Agent | File |
|---|---|
| Cursor | `.cursor/mcp.json` |
| VS Code / Copilot Chat | `.vscode/mcp.json` |
| Claude Code | `.mcp.json` |
| Claude Desktop | `claude_desktop_config.json` (copy into your Claude config) |
| Codex CLI | `.codex/config.toml` |
| Gemini CLI | `.gemini/settings.json` |
| Copilot CLI | `.copilot/mcp-config.json` |
| anything else | `mcp.json` |

The ops-assistant token is read from `OPS_ASSISTANT_TOKEN` (ask in #platform for one).
The GitHub server reads `GITHUB_PERSONAL_ACCESS_TOKEN` from your environment (VS Code prompts for it).

## Tests

```sh
PYTHONPATH=src python -m unittest discover -s tests
```

## License

MIT
