# How MCP discovery and tool calls work (in Steve's words)

Written up by Claude from Steve's spoken answers in a voice review on Dec 3, 2026. Steve's phrasing is kept where it was accurate. Where his first answer was off, Claude corrected it during the review, and Steve restated the corrected version. Those corrections are noted under each answer.

## 1. Discovery: how Claude knew the tools existed

When the app starts, it launches my server and asks what tools it has. The server answers with the tool names and my descriptions. So Claude knows about calculate_alos and lookup_stay before I ask anything. My prompt only helps Claude pick which one to use.

*Correction during review:* my first answer was that Claude found them because I mentioned them in my prompt, or that it searched for them. It doesn't. It asks the server at startup, and I could see the list on the Extensions settings page before I'd typed a question.

## 2. A tool call: from "ICU ALOS" to 6.25

1. The app starts and gets the tool list from my server.
2. Claude chooses the tool whose description matches my question, calculate_alos, and fills in the input: unit = ICU.
3. The app waits for my approval. The tools are set to "Needs approval," so nothing runs on my computer until I click Allow.
4. I approve.
5. My server reads its own copy of the stays file, works out each length of stay from the dates, picks out the ICU stays and averages them.
6. The server sends the answer back, and Claude shows it to me.

*Corrections during review:* Claude never pulls or sees the data. Only the server has the file. The server doesn't read my Excel sheet; it reads its own file and calculates every time, so nothing is precalculated. ICU is the input, not the tool.

## 3. Why the description mattered: my first draft of Tool 1

My first draft took one admit date and one discharge date and returned the difference. That's the length of one stay, not an average. It had no unit input and couldn't read the file, so it couldn't gather all the stays, filter them to ICU, count them, or average them. To get an ICU average, someone would have had to type in the dates for every ICU stay by hand. The fixed version reads the whole file itself and takes only a unit name.

*Correction during review:* I first answered with the same-day stay rule. That was a real catch, but it came from my Excel hand check, not from this question.

## 4. What makes the error messages clean

Cardio isn't on the list of units, and HPR-S099 isn't in the file, so both calls failed, and each failure was handled well:
- **It names exactly what was wrong:** "Unknown unit: Cardio", "No stay found with ID HPR-S099".
- **It shows how to fix it:** the Cardio error lists the valid units.
- **It fails safely:** no guessed or made-up number, it's clearly marked as an error, and the server keeps running for the next call.
