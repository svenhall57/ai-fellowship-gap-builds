# Gap build 2: test results

Run Dec 3, 2026, by Steve in a new Claude desktop chat. The HPR Stays extension was installed locally, and Steve approved each call. Inputs and outputs below are copied verbatim from that chat.

## Tool list as the client sees it

Claude desktop → Settings → Desktop app → Extensions → "HPR Stays (fictional data)" shows two read-only tools, calculate_alos and lookup_stay, with the descriptions Steve wrote. Evidence: Steve's screenshot of that page.

## Successful calls (3)

| # | Tool | Input | Output (key fields) | Steve's Excel hand check | Match |
|---|---|---|---|---|---|
| 1 | calculate_alos | `{}` | alos_days 3.43, discharged_stays_counted 28, total_days 96, left_out_still_in_hospital 2 | 3.43 over 28 stays | Yes |
| 2 | calculate_alos | `{"unit": "ICU"}` | alos_days 6.25, discharged_stays_counted 4, total_days 25, left_out_still_in_hospital 1 | 6.25 over 4 stays | Yes |
| 3 | lookup_stay | `{"stay_id": "HPR-S005"}` | Med-Surg, admit and discharge 2026-11-03, Home, length_of_stay_days 1 | 1 (same-day rule) | Yes |

## Failure tests (2)

| # | Tool | Input | Returned | Clean error? |
|---|---|---|---|---|
| 4 | calculate_alos | `{"unit": "Cardio"}` | `Error executing tool calculate_alos: Unknown unit: Cardio. Valid units: Med-Surg, Telemetry, ICU, Ortho.` | Yes: flagged as an error, names the bad input, lists the valid values |
| 5 | lookup_stay | `{"stay_id": "HPR-S099"}` | `Error executing tool lookup_stay: No stay found with ID HPR-S099.` | Yes: flagged as an error, names the missing ID |

## What the hand check caught

Steve's first Excel pass gave HPR-S005 a length of stay of 0 (plain subtraction), which put all-unit ALOS at 3.39 and Med-Surg at 3.08. The agreed rule counts a same-day stay as 1 day. After he changed the formula to `MAX(discharge - admit, 1)`, Excel matched the server on every figure.

His pivot table's count column also included the 2 patients still in hospital (30 instead of 28). Switching the count to "Count Numbers" on the LOS column fixed it. Both issues were in the check, not the server, but they show why the edge cases were planted.

## Independent validation

- Steve computed every expected value in Excel before seeing any tool output. Claude withheld its own computed values until then.
- Workbook: `hand_check.xlsx` (Steve's).
- Reconnect from a clean start: done Dec 3. Steve rebuilt the connection from his own notes and got ICU 6.25. See `steve_reconnect_notes.md`.
