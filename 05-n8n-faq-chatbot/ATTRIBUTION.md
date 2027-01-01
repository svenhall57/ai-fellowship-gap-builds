# Attribution: gap build 5

## Built by Claude

| Item | Notes |
|---|---|
| The FAQ and `system_message.txt` | Drafted by Claude. Steve reviewed and approved the FAQ |
| `index.html` | Written by Claude and tried in a browser with a stand-in reply before Steve deployed it |
| Test messages, including `test7_long_message.txt` | Written by Claude |
| `README.md`, `evidence/test_results.md` | Written up by Claude from Steve's screenshots and answers |

## Built by n8n's AI assistant

| Item | Notes |
|---|---|
| Workflow layout | Placed and connected the trigger, agent and model. Left a placeholder in the System Message, which Steve replaced |

## Decided, run and checked by Steve

| Step | What Steve did |
|---|---|
| Expected behavior | Wrote what each of the 7 tests should do on Dec 3, before the workflow or page existed. After Claude's review he changed test 4, added to test 5, and chose to have no length limit for test 7 |
| n8n setup | Pasted the system message, set the chat to embedded, set the allowed site, and published the workflow, guided step by step by Claude |
| Spending cap | Opened the credit page, which showed auto top-up off |
| Page | Committed `index.html` and turned on GitHub Pages |
| Key check | Searched the live page source himself |
| Off-switch | Unpublished the workflow on Jan 1, 2027 and confirmed from the live page that the chat stopped answering |
| Tests | Ran all 7 on the live page. Claude proposed pass on tests 1, 2, 3 and 7 and Steve agreed; Steve graded 4, 5 and 6 "as expected" |

## Checked by someone else

Someone other than Steve sent 5 messages to the live page on Dec 31, 2026. Steve pulled the messages and replies from n8n's run history. Claude proposed the grades.

## Note on one run

On Dec 31 at 11:34 AM, Claude sent one question ("Do you take credit cards?") from a separate browser to diagnose a missing reply. It is not one of the 7 tests.
