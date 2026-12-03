"""Harbor Point stays MCP server (gap build 2).

A minimal local MCP server with two read-only tools over FICTIONAL data:
  - calculate_alos: average length of stay, optionally for one unit
  - lookup_stay:    one stay by its ID

No credentials, no network, no write actions. Data: data/synthetic_stays.csv.
Tool descriptions were drafted by Steve and tightened by Claude (see ATTRIBUTION.md).
"""

import csv
import re
from datetime import date
from pathlib import Path

from mcp.server.mcpserver import MCPServer
from mcp.server.mcpserver.exceptions import ToolError
from mcp.types import ToolAnnotations

DATA_FILE = Path(__file__).resolve().parent.parent / "data" / "synthetic_stays.csv"
VALID_UNITS = ["Med-Surg", "Telemetry", "ICU", "Ortho"]
STAY_ID_PATTERN = re.compile(r"^HPR-S\d{3}$")
READ_ONLY = ToolAnnotations(readOnlyHint=True, destructiveHint=False, idempotentHint=True, openWorldHint=False)

server = MCPServer(
    name="hpr-stays",
    instructions="Read-only tools over a FICTIONAL Harbor Point Regional Hospital stay file. No real patient data.",
)


def load_stays() -> list[dict]:
    """Read the CSV fresh on every call, so edits to the file show up without a restart."""
    with DATA_FILE.open(newline="", encoding="utf-8") as f:
        return list(csv.DictReader(f))


def length_of_stay(stay: dict) -> int | None:
    """Discharge minus admit, in days. Same-day stay = 1. Still in hospital = None."""
    if not stay["discharge_date"]:
        return None
    days = (date.fromisoformat(stay["discharge_date"]) - date.fromisoformat(stay["admit_date"])).days
    return max(days, 1)


@server.tool(
    annotations=READ_ONLY,
    description=(
        "Calculates average length of stay (ALOS) from the Harbor Point synthetic stay file. Read-only. "
        "Rules: length of stay = discharge date minus admit date, in days; a same-day stay counts as 1 day; "
        "stays with no discharge date (still in hospital) are left out. "
        "Input: unit (optional): Med-Surg, Telemetry, ICU or Ortho; leave blank for all units. "
        "Returns: ALOS rounded to 2 decimals, number of discharged stays counted, total days, and number of "
        "stays left out because the patient is still in hospital. "
        "Errors: a unit not in the list returns 'Unknown unit' and the valid units."
    ),
)
def calculate_alos(unit: str = "") -> dict:
    unit = unit.strip()
    if unit and unit not in VALID_UNITS:
        raise ToolError(f"Unknown unit: {unit}. Valid units: {', '.join(VALID_UNITS)}.")
    stays = [s for s in load_stays() if not unit or s["unit"] == unit]
    lengths = [length_of_stay(s) for s in stays]
    counted = [n for n in lengths if n is not None]
    if not counted:
        raise ToolError(f"No discharged stays found for {unit or 'all units'}.")
    return {
        "unit": unit or "All units",
        "alos_days": round(sum(counted) / len(counted), 2),
        "discharged_stays_counted": len(counted),
        "total_days": sum(counted),
        "left_out_still_in_hospital": len(lengths) - len(counted),
    }


@server.tool(
    annotations=READ_ONLY,
    description=(
        "Returns one stay from the Harbor Point synthetic stay file by its stay ID. Read-only. "
        "Input: stay_id (required): format HPR-S plus 3 digits, such as HPR-S001. "
        "Returns: stay_id, unit, admit_date, discharge_date (blank if still in hospital), disposition, and "
        "length of stay in days (same rules as calculate_alos; blank if still in hospital). "
        "Errors: wrong format returns 'Invalid stay ID'; an ID not in the file returns 'No stay found'."
    ),
)
def lookup_stay(stay_id: str) -> dict:
    stay_id = stay_id.strip().upper()
    if not STAY_ID_PATTERN.match(stay_id):
        raise ToolError(f"Invalid stay ID: {stay_id}. Expected format HPR-S001.")
    for stay in load_stays():
        if stay["stay_id"] == stay_id:
            los = length_of_stay(stay)
            return {**stay, "length_of_stay_days": "" if los is None else los}
    raise ToolError(f"No stay found with ID {stay_id}.")


if __name__ == "__main__":
    server.run()  # stdio: Claude desktop starts this script and talks to it over stdin/stdout
