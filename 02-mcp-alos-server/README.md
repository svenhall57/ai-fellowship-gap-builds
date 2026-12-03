# A small MCP server: ALOS calculator and stay lookup

A minimal local Model Context Protocol (MCP) server with two read-only tools over **fictional** hospital stay data, connected to the Claude desktop app and tested.

Fellowship gap build 2 of 6. Synthetic data only: no PHI, no real employer data, no credentials, no write actions.

## Summary of results

| Test | Input | Result | Matches hand check |
|---|---|---|---|
| Call 1 | `calculate_alos` (all units) | ALOS 3.43 over 28 discharged stays | Yes |
| Call 2 | `calculate_alos` unit = ICU | ALOS 6.25 over 4 stays | Yes |
| Call 3 | `lookup_stay` HPR-S005 | Same-day stay, length of stay 1 | Yes |
| Failure 1 | `calculate_alos` unit = Cardio | Clear error naming the bad unit and listing the valid ones | n/a |
| Failure 2 | `lookup_stay` HPR-S099 | Clear error: no stay found with that ID | n/a |
| Rebuild | Uninstalled, then reinstalled from my own notes | ICU 6.25 again | Yes |

Every expected value was worked out in Excel **before** any tool output was seen. Full inputs and outputs, verbatim, are in `evidence/test_results.md`.

**What the hand check caught:** my first Excel pass gave the same-day stay 0 days instead of 1, and my pivot's count included the 2 patients still in hospital (30 instead of 28). Both issues were in my check, not the server. They're the edge cases the data was built to test.

## How it works

| Step | What happens |
|---|---|
| **Discovery** | When the Claude app starts, it launches the server and asks what tools it has. The server answers with each tool's name, description and inputs. Claude knows the tools before any question is asked. |
| **Tool call** | Claude picks the tool whose description matches the question and fills in the input (for example `unit = ICU`). The app asks for approval. The server reads its data file, calculates, and sends the result back. Claude never sees the data file. |

My explanation in my own words is in `CONCEPTS.md`.

## The two tools

**calculate_alos**: average length of stay, for all units or one unit (Med-Surg, Telemetry, ICU, Ortho).
Rules: length of stay = discharge date minus admit date, in days; a same-day stay counts as 1 day; patients still in hospital are left out.

**lookup_stay**: one stay by ID (format HPR-S001), including its length of stay.

Both are read-only and labelled that way, so the app knows they change nothing.

## Data

`data/synthetic_stays.csv`: 30 fictional stays at the fictional Harbor Point Regional Hospital, Nov 2026, across four units. Three edge cases are planted on purpose: one same-day stay (HPR-S005) and two patients still in hospital (HPR-S028, HPR-S030).

## Setup on Windows

All commands go in PowerShell, from this folder.

**1. Create a virtual environment and install the one dependency**
```powershell
python -m venv .venv
.venv\Scripts\Activate.ps1
pip install -r requirements.txt
```
Requires Python 3.10 or newer (tested on 3.14.3) and the MCP Python SDK 2.x. The SDK renamed `FastMCP` to `MCPServer` in version 2, so older tutorials won't match this code.

**2. Check that the server starts and answers discovery**
```powershell
python src/check_server.py
```
Expected: `Server is running. It offers 2 tools:`, followed by both descriptions.

**3. Connect it to the Claude desktop app as an extension**

This version of the Claude desktop app adds local servers as extensions, not through `claude_desktop_config.json`.
1. Open `extension/hpr-stays/manifest.json` and change the `command` path to the `python.exe` inside your own `.venv`.
2. In Claude: **Settings → Desktop app → Extensions → Advanced settings → Install unpacked extension**, then select the `extension/hpr-stays` folder (the one containing `manifest.json`).
3. Check: "HPR Stays (fictional data)" is listed as Enabled, with both tools and their descriptions shown.
4. In a new chat, ask for the ICU average length of stay. Approve the call. Expected: 6.25.

## Limitations

- 30 fictional stays: enough to test the logic, not a statistical sample.
- The extension manifest uses a hard-coded path to one machine's Python environment, so it isn't portable as is. A portable version would bundle its dependencies or use the experimental `uv` server type.
- The first connection attempt edited `claude_desktop_config.json`. The installed app version ignored that file, which cost time. The extension route is what worked.
- One person built the expected values and ran the tests.

## Files

| Path | What it is |
|---|---|
| `src/hpr_stays_server.py` | The MCP server (two tools) |
| `src/check_server.py` | Starts the server and lists its tools (discovery only) |
| `data/synthetic_stays.csv` | Fictional stay data |
| `extension/hpr-stays/` | The exact extension folder installed in Claude desktop |
| `evidence/test_results.md` | Verbatim inputs and outputs of all five tests, plus the hand check |
| `evidence/steve_reconnect_notes.md` | My rebuild notes, written before the rebuild, and its result |
| `CONCEPTS.md` | Discovery, tool calls, descriptions and errors, in my own words |
| `ATTRIBUTION.md` | What Claude built versus what I ran and checked |
