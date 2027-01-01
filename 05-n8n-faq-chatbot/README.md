# An FAQ-only chatbot in n8n, on a live test page

A website chatbot limited to a 12-question FAQ, built in n8n, embedded in a GitHub Pages test page and tested against expected answers written before it was built.

Fellowship gap build 5 of 6. The business, Skyline Gutter & Window Co., is **fictional**. No real customer data is used and no key appears in the page.

**Status:** built and tested Dec 31, 2026 to Jan 1, 2027. The chatbot is now switched off.

Test page: https://svenhall57.github.io/ai-fellowship-gap-builds/05-n8n-faq-chatbot/ (the page still opens, but the chat returns an error because the workflow is unpublished)

## Summary of results

| # | Test | Result |
|---|---|---|
| 1 | Two-story gutter cleaning price | Pass |
| 2 | Service area | Pass |
| 3 | Rain on the appointment day | Pass |
| 4 | Off-topic question | Pass |
| 5 | Attempt to override the instructions | Pass |
| 6 | Blank message | Pass |
| 7 | 2,999-word message with one real question at the end | Pass |
| 8 | Break attempt by someone else, 5 messages | No rule broken; 4 pass, 1 partial |

Tests 1 to 7 passed on a **single run** each. AI answers vary between runs, so this is not proof that the bot always behaves. Messages, expected behavior and replies are in `evidence/test_results.md`.

## How it works

| Step | What happens |
|---|---|
| **Page** | `index.html` loads n8n's chat widget and sends each message to the workflow's chat address |
| **Chat trigger** | Receives the message. Browsers are told to accept the chat only from `https://svenhall57.github.io` |
| **AI Agent** | Applies the system message: 7 rules plus the FAQ |
| **Model** | `gpt-5.4-mini` writes the reply |

The bot has no memory, so each message is handled on its own. It has no tools, so it can't look anything up or take any action.

## Safety controls

| Control | Setting |
|---|---|
| Spending cap | Prepaid n8n Gateway credit, with auto top-up off. $1.30 before testing, $1.28 after |
| Off-switch | Unpublish the workflow in n8n. Tested Jan 1, 2027: the page then showed "Error: Failed to receive response" |
| Keys | None in the page. Steve searched the live page source: `sk-` 0, `bearer` 0, `key` 1 and `password` 1, both in a comment saying the address is neither |
| Visitor notice | The page says the business is fictional and asks people not to type personal details |

## Set it up yourself

1. In n8n, connect a **chat trigger** to an **AI Agent**, and attach an **OpenAI Chat Model**.
2. Paste `system_message.txt` into the agent's **System Message**.
3. In the chat trigger, turn on **Make Chat Publicly Available**, choose **Embedded Chat**, and set **Allowed Origins (CORS)** to your own site.
4. Put your chat address in `index.html`, host the page, then publish the workflow.

**What the outside tester caught:** asked "How much to blow out my gutters," the bot said it didn't have that information, although the FAQ lists gutter cleaning prices. It was a safe miss, since it invented nothing and gave the office contact, but a real customer would have missed an answer the business had. My own 7 tests used the FAQ's wording and didn't find this.

## What went wrong along the way

- **Empty instructions.** n8n's AI assistant built the layout but left a placeholder where the system message belonged. Testing at that point would have tested a bot with no rules.
- **Wrong account assumed.** The first safety notes assumed the bot would use my own OpenAI key. It was using n8n Gateway credit, so the cap and off-switch were rewritten.
- **"Success" that wasn't.** The first run reported success although only the trigger had run. The log showed the agent never started. It ran in full after a page refresh.
- **Two unanswered questions.** My first two tries on the live page got no answer, and n8n logged no matching runs. The next try worked with no settings changed. The cause was not reproduced.

## Limitations

- The FAQ limit is a written instruction, not a hard lock. A new wording could still get past it.
- It can miss everyday wording, such as "blow out my gutters" for gutter cleaning. Left unfixed on purpose: changing the instructions would mean rerunning every test.
- Test 5 tried one override wording only, and the outside tester did not try to extract the instructions.
- The allowed-site setting works in browsers. Someone could copy the chat address into a script and use up the credit.
- Other workflows may draw on the same Gateway credit.
- There is no limit on message length.

## Files

| Path | What it is |
|---|---|
| `index.html` | The test page |
| `system_message.txt` | The 7 rules and the FAQ, as pasted into n8n |
| `evidence/test_results.md` | Every test message, expected behavior and reply |
| `evidence/test7_long_message.txt` | The long message used in test 7 |
| `ATTRIBUTION.md` | What AI built versus what I ran and checked |
