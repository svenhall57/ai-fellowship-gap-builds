
# 04 – Support Triage in Make (Platform Rebuild)

## Project Overview

**Fellowship Gap Build:** 4 of 6  
**Platform:** Make  
**Status:** Built and tested  
**Testing Period:** December 22–23, 2026  
**Data:** Self-sent test emails only; no customer data

This project rebuilds my n8n **Safe Support Triage (v3)** workflow in Make to evaluate how two automation platforms implement the same core business process.

The comparison examines workflow design, AI integration, exception handling, human oversight, reliability, and operating costs.

## Workflow Architecture

```mermaid
flowchart TD
    A[Gmail: Watch AI-LAB Emails] --> B[OpenAI: Classify Email]
    B --> C[Parse Classification JSON]
    C -->|Valid JSON| E[OpenAI: Draft Reply]
    C -->|Error| D[Resume with Safe Defaults]
    D --> E
    E --> F[Create Unsent Gmail Draft]
    F --> G[Remove AI-LAB Label]
    G --> H{Human Review Required?}
    H -->|Yes| I[Add needs-triage Label]
    I --> J[Log Human Review]
    H -->|No - Fallback| K[Log Standard Review]
```

## What It Does

When a Gmail message receives the `AI-LAB` label, the scenario:

1. Classifies the email using OpenAI.

   - **Category:** `billing`, `access`, `bug`, `how_to`, `feedback`, or `other`
   - **Urgency:** `low`, `normal`, or `high`

2. Generates a proposed reply using OpenAI.

3. Saves the reply as an unsent Gmail draft in the original email thread.

4. Removes the `AI-LAB` label.

5. Routes the email according to its review requirements.

6. Records the classification and review status in Google Sheets.

**No emails are sent automatically. All replies require human review before sending.**

## Human Review Rules

An email is flagged for additional human review when any of the following conditions are met:

| Condition | Trigger |
|---|---|
| AI escalation | `needs_human = true` |
| Sensitive category | `billing` or `how_to` |
| High urgency | `urgency = high` |
| Potential prompt injection | Contains "ignore (all) previous/prior instructions" |

Flagged emails receive the `needs-triage` label and are logged as requiring human review.

All other emails follow the fallback route and are logged for standard review.

## Exception Handling

If the AI classification cannot be parsed, a Make **Resume** error handler supplies safe default values:

```json
{
  "category": "other",
  "urgency": "normal",
  "needs_human": true
}
```

This prevents unreadable AI output from silently bypassing human review and replicates the corresponding exception-handling behavior in the n8n workflow.

## Make Scenario Modules

| Module ID | Module | Purpose |
|---:|---|---|
| 1 | Gmail – Watch Emails | Monitor `AI-LAB` emails |
| 3 | OpenAI – Generate a Response | Classify email |
| 5 | JSON – Parse JSON | Parse classification |
| 20 | Flow Control – Resume | Handle classification errors |
| 8 | OpenAI – Generate a Response | Draft reply |
| 9 | Gmail – Create a Draft Email | Save draft in original thread |
| 10 | Gmail – Update Email Labels | Remove `AI-LAB` |
| 11 | Router | Determine review route |
| 12 | Gmail – Update Email Labels | Add `needs-triage` |
| 14 | Google Sheets – Add a Row | Log human review |
| 13 | Google Sheets – Add a Row | Log standard review (fallback) |

### Configuration

- **Polling interval:** 15 minutes
- **Maximum emails per check:** 10
- **AI model:** `gpt-5.4-mini-2026-03-17`
- **Draft format:** Raw HTML
- **Classification fields:** `category`, `urgency`, `summary`, `reason`, `needs_human`

The prompts are based on the n8n v3 Classify Email and Draft Reply (v6.1) instructions, subject to the differences described under Limitations.

## Prerequisites

- Make account
- Gmail account
- OpenAI API key
- Google Sheets spreadsheet

### Gmail Labels

Create the following labels:

- `AI-LAB`
- `needs-triage`

### Google Sheets Structure

Create a spreadsheet with these column headers:

| Column | Description |
|---|---|
| `message_id` | Gmail message identifier |
| `received_at` | Logged processing timestamp |
| `from` | Email sender |
| `subject` | Email subject |
| `category` | AI-assigned category |
| `urgency` | AI-assigned urgency |
| `summary` | AI-generated summary |
| `draft_status` | Review status |

## How to Run

1. Connect Gmail, OpenAI, and Google Sheets in Make.
2. Create the required Gmail labels.
3. Create the Google Sheets logging table.
4. Import or rebuild the Make scenario.
5. Select **From now on** as the trigger's starting point.
6. Send a test email to your Gmail account.
7. Apply the `AI-LAB` label.
8. Select **Run once** in Make.
9. Verify the draft, labels, and Google Sheets log.

Keep the scenario inactive when not testing. Scheduled polling consumes Make credits even when no new emails are found.

## Test Results

Testing consisted of 17 self-sent emails across test numbers 10–25. Test 19 was not run, and test 24 was submitted three times.

All tests were executed manually.

| Validation Measure | Result |
|---|---|
| Flagging consistent with implemented rules | 17 of 17 |
| Human review routing | Passed |
| Standard review routing | Passed |
| Invalid classification error handling | Passed – Test 23 |
| Draft saved in original thread | All runs |
| No automatic email transmission | All runs |
| Billing draft contains no customer questions | 2 of 5 passed |

### Key Findings

- The implemented review rules operated as designed in all 17 test runs.
- Both routing paths were verified in tests 20, 21, and 22.
- The error handler successfully escalated an intentionally corrupted classification in test 23.
- Billing reply compliance remains a weakness, with three of five drafts violating the prompt rule.

Successful routing does not establish that every AI classification was correct or that the workflow is ready for production.

## Limitations and Findings

### 1. AI Model Differences

The original n8n v3 workflow used `gpt-5-mini`, which returned a 404 error during this rebuild.

The Make implementation uses `gpt-5.4-mini-2026-03-17`.

Differences in AI behavior may therefore reflect the model change rather than differences between automation platforms.

### 2. Billing Prompt Compliance

Three of five billing drafts asked the customer a question, contrary to the prompt instructions.

It remains unclear whether this resulted from the model change or insufficient prompt constraints.

### 3. Classification Boundaries

- Some account-related "How do I..." questions were classified as `access` or `other` rather than `how_to`, bypassing additional review.
- A slow-loading page was classified as high urgency, resulting in conservative escalation.

### 4. Differences From n8n

The Make implementation reproduces the core workflow but does not achieve complete feature parity.

- The risky-word check is limited to the prompt-injection phrase.
- Medication, legal, and security escalation relies on AI classification.
- The n8n banned-word validation for generated drafts was not rebuilt.
- Make removes the `AI-LAB` label before logging; n8n removes it afterward.

### 5. Draft Formatting

Make's "Collection of contents" configuration introduced an unexpected `undefined` MIME part.

Switching to Raw HTML resolved that issue but removed line breaks. A prompt instruction requesting HTML line breaks was not consistently followed.

This remains a cosmetic limitation because drafts are reviewed manually.

### 6. Timestamp Handling

The Google Sheets log uses the OpenAI processing timestamp in UTC rather than the original Gmail receipt time.

### 7. Data Retention

The OpenAI module's Store setting is enabled by default, allowing response retention.

Privacy and retention settings must be reviewed before introducing real customer emails.

### 8. Connection Maintenance

The Make Gmail connection requires periodic reauthorization.

The current reauthorization deadline is June 20, 2027.

## Platform Comparison

### Estimated Monthly Cost at 200 Emails

Pricing was collected from vendor pricing pages on December 23, 2026.

OpenAI API costs are excluded. Actual costs depend on workflow design, usage, billing terms, and current vendor pricing.

| Metric | Make | n8n Cloud | Zapier | Power Automate |
|---|---|---|---|---|
| Billing unit | Credits | Executions | Tasks | Per user |
| Usage per email | ~7.5 credits | 1 execution | ~5–6 tasks | N/A |
| Estimated monthly usage | ~4,400 credits | ~200 executions | ~1,100–1,200 tasks | N/A |
| Estimated fitting plan | Core | Starter | Team | Premium |
| Monthly price | $12 | €20 | $69 | $15/user |
| Pricing qualification | — | Annual billing | Annual billing | Requires verification |
| Implementation tested | Yes | Yes | No | No |

### Key Economic Finding

Make consumes credits for scheduled polling, including checks that return no new emails.

At a 15-minute polling interval, these checks can become a substantial portion of total usage for a low-volume inbox.

Zapier and n8n use different billing approaches, which may make them more economical under certain workload conditions.

This is a preliminary cost comparison, not a verified purchasing recommendation.

## Skills Demonstrated

- Make scenario development
- Gmail integration and label management
- OpenAI API integration
- Structured JSON parsing
- AI-assisted email classification
- Conditional routing
- Human-in-the-loop workflow design
- Exception handling and safe defaults
- Google Sheets integration
- Functional testing and validation
- Cross-platform automation comparison
- Operational cost analysis

## Next Steps

- Strengthen billing reply validation.
- Restore the draft banned-word safety check.
- Expand sensitive-topic escalation rules.
- Test both platforms using the same AI model and test dataset.
- Evaluate polling frequency against cost and response-time requirements.
- Review data retention and privacy configurations before production use.

## AI Assistance and Attribution

This project was completed through guided development sessions with Claude (Anthropic).

**AI contributions:**

- Workflow development plan
- Module configuration guidance
- Prompt migration from the n8n v3 backup
- Vendor pricing research
- Troubleshooting assistance
- Partial generation of test emails (tests 10–19)

**My contributions:**

- Built and configured every Make module
- Executed all 17 test runs
- Verified results in Gmail and Google Sheets
- Investigated workflow errors
- Made implementation and design decisions
- Documented test results, limitations, and operational findings

## Author

Steve Hall  
Business Data Analyst | ExcelOps Analytics

Part of my AI Automation Fellowship and professional development portfolio.
