# Attribution: gap build 2

## Built by Claude

| Item | Notes |
|---|---|
| `data/synthetic_stays.csv` | 30 fictional stays, with the three edge cases planted on purpose |
| `src/hpr_stays_server.py` | The server code. Checked against the installed MCP SDK (2.3.0), where `FastMCP` had been renamed `MCPServer` |
| `src/check_server.py` | Discovery-only check script |
| `extension/hpr-stays/manifest.json` | Extension manifest, validated against the MCPB v0.3 schema |
| A settings-file script (not included) | Edited `claude_desktop_config.json`. It ran correctly, but this app version doesn't read that file, so it was dropped |
| `evidence/test_results.md`, `README.md` | Written up from Steve's test results |
| `CONCEPTS.md` | Written up from Steve's spoken answers (see below) |

## Decided, run and checked by Steve

| Step | What Steve did |
|---|---|
| Counting rules | Reviewed and approved the four ALOS rules (same-day = 1; patients still in hospital left out) |
| Tool descriptions | Drafted both. Claude tightened them. The main fix: Steve's Tool 1 draft computed the length of one stay from typed-in dates, not an average across the file |
| Local setup | Created the virtual environment, installed the SDK, and ran the discovery check on his PC |
| Finding the settings | Searched his system for `claude_desktop_config.json` with a PowerShell command Claude gave him. Found the extensions settings in the desktop app |
| Install | Installed the unpacked extension and confirmed both tools and descriptions appeared |
| Hand check | Built the expected values in Excel before seeing any tool output. Found and fixed two errors in his own check (same-day stay at 0; count of 30 instead of 28) |
| Tests | Ran all five calls in his own chat, approved each one, and recorded the verbatim results |
| Explanation | Answered four concept questions by voice. Where an answer was wrong, Claude corrected it and Steve restated it; both are marked in `CONCEPTS.md` |
| Rebuild | Dictated his reconnect notes first, then uninstalled and reinstalled from them. Got ICU 6.25. Needed help only to find the Uninstall button |

## Note on one call

During setup, Claude ran test call 1 (all-unit ALOS) once from its own session before Steve said stop. Calls 2 to 5 were not run there. All recorded evidence comes from the full five-call run in Steve's own chat.
