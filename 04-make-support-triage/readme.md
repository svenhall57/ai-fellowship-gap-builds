04 – Support Triage in Make (platform rebuild)
Fellowship gap build 4 of 6. A rebuild of my n8n "Safe Support Triage" workflow (v3) in Make, to compare automation platforms on one identical task.
Status: Built and tested, Dec 22–23, 2026. Test data only: self-sent emails, no customer data.
What it does
When an email in Gmail gets the `AI-LAB` label, the scenario:
Classifies it with OpenAI into a category (billing, access, bug, how_to, feedback, other) and urgency (low, normal, high).
Drafts a safe reply with OpenAI and saves it as an unsent Gmail draft in the same thread. Nothing is ever sent automatically.
Removes the `AI-LAB` label.
Routes the email:
Needs human review if any of these is true: the AI says needs_human, the category is billing or how_to, the urgency is high, or the email contains "ignore (all) previous/prior instructions". These emails get the `needs-triage` label and are logged as human review required.
Otherwise (fallback route), the email is logged as standard review.
Logs a row to Google Sheets: message ID, time, sender, subject, category, urgency, summary and status.
If the AI's classification can't be read, an error handler (Resume) substitutes safe values (other, normal, needs_human = true) so the email goes to a person instead of failing silently. That matches the n8n version's behavior.
Scenario steps (Make)
#	Module	Label
1	Gmail – Watch emails (Inbox, label AI-LAB, every 15 min, limit 10)	Watch AI-LAB emails
3	OpenAI – Generate a response	Classify Email
5	JSON – Parse JSON (data structure: category, urgency, summary, reason, needs_human)	Parse Classification
20	Flow control – Resume (error handler on step 5)	Resume
8	OpenAI – Generate a response	Draft Reply
9	Gmail – Create a draft email (Raw HTML, thread ID of original)	Create Gmail draft
10	Gmail – Update email labels (remove AI-LAB)	Remove AI-LAB Label
11	Router	Route by Review Need
12	Gmail – Update email labels (add needs-triage)	Add needs-triage label
14	Google Sheets – Add a row	Log Human Review
13	Google Sheets – Add a row (fallback route)	Log Standard Review
Prompts are the n8n v3 Classify Email and Draft Reply (v6.1) instructions, unchanged except as noted under Limitations.
How to run
Connect Gmail, OpenAI (your own API key) and Google Sheets in Make.
Create the Gmail labels `AI-LAB` and `needs-triage`.
Create a sheet with the headers `message_id, received_at, from, subject, category, urgency, summary, draft_status`.
Import or rebuild the scenario, and choose "From now on" as the trigger's starting point.
Send a test email, label it `AI-LAB`, and click Run once.
Keep the scenario inactive when you're not testing, since each scheduled check uses a credit.
Test results
17 self-sent test emails across tests 10–25 (test 19 never run; test 24 sent three times), manual runs.
Check	Result
Flagging matches the rules as built	17 of 17
Routing: flagged → human review, other → standard review	Verified both ways (tests 20, 21, 22)
Error handler: unreadable classification → flagged	Passed (test 23, induced by corrupting the input)
Draft saved in original thread, never sent	All runs
Billing drafts ask the customer nothing (prompt rule)	2 passed, 3 failed
Limitations and findings
Model change: n8n v3 used `gpt-5-mini`, which OpenAI has since retired (error 404). This build uses `gpt-5.4-mini-2026-03-17`, so AI output differences may come from the model, not the platform. n8n v3 would need the same change to run today.
Billing rule: drafts for billing emails sometimes ask the customer a question, against the prompt's rule (3 of 5 failed). The cause isn't settled: model change or a weak rule.
Classification boundaries: "How do I…" account questions were classed as access or other, not how_to, so they skipped review. A slow page was rated high urgency, which errs toward caution.
Simplifications vs n8n: the risky-word check is reduced to the prompt-injection phrase, relying on the classifier for medication, legal and security emails. n8n's banned-word check on drafts is not rebuilt. The label is removed before logging (n8n removed it after).
Draft formatting: Make's "Collection of contents" body added a stray `undefined` MIME part. Switching to Raw HTML fixed that but loses line breaks. An instruction asking the AI for `<br>` tags wasn't followed. Cosmetic only, since every draft is reviewed by a person.
Times: the log uses the OpenAI step's timestamp, in UTC.
Data retention: the OpenAI module's Store setting is on by default, so OpenAI keeps the responses. Review this before using real email.
Upkeep: Make's Gmail connection must be reauthorized periodically (current deadline: June 20, 2027).
Platform comparison (200 emails/month)
Pricing from each vendor's pricing page, retrieved Dec 23, 2026. OpenAI costs are excluded, since they're similar on every platform.
	Make	n8n Cloud	Zapier	Power Automate
Billing unit	Credit per step, including empty checks	Execution per full run	Task per action; checks free	Per user
Usage per email	~7.5 credits (measured)	1 execution	~5–6 tasks (estimated)	n/a
Monthly units	~4,400 (15-min checks)	~200	~1,100–1,200	n/a
Cheapest fitting plan	Core, $12/mo	Starter, €20/mo (annual)	Team, $69/mo (annual)	Premium, $15/user/mo (to verify)
Built here?	Yes	Yes (v3, Nov 2026)	No, estimate only	No (gap 3)
Key finding: Make charges a credit for every scheduled check, even when nothing new arrives. Zapier doesn't charge for checks, and n8n charges only for complete runs. For a low-volume inbox, Make's checking can cost more than the work itself.
Attribution
Built in guided sessions with Claude (Anthropic). Claude supplied the step plan, the settings to use, and the prompts copied from my n8n v3 backup. It also gathered vendor pricing and diagnosed errors. I built every module in Make, ran every test, checked results in Gmail and Sheets, and made the design decisions. Test emails were partly AI-generated (tests 10–19).
