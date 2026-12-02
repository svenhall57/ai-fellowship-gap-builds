# Answer Key — Planted Issues in the Synthetic Corpus

**Keep this file OUT of the corpus folder. Do not index it.** Use it to write the 2 ambiguous or conflicting test questions and to check the system's behavior.

Last updated: November 30, 2026 (after Steve's revision of HPR-CM-001).

## Attribution

- The six HPR-* policies in `synthetic/` were first drafted by Claude (AI assistant) on Nov 30, 2026, at Steve's request.
- **HPR-CM-001 was substantially revised by Steve on Nov 30, 2026** (§§4.1–10). Steve supplied the content and design decisions; Claude formatted it, drafted policy wording where Steve gave recommendations, and added cross-references Steve approved. The full log is in `PENDING_EDITS.md` (Edits 1–16).
- HPR-CM-002 §6 item 5 was changed at Steve's direction (Edit 15) to point to HPR-CM-001 §7.3.
- Harbor Point Regional Hospital is fictional. All content is synthetic; no PHI or real employer data.
- The six CMS sections in `cms/` (42 CFR 482.13, 482.21, 482.23, 482.24, 482.42, 482.43) were retrieved by Claude on Nov 30, 2026, at Steve's request, through the eCFR API ("up to date as of" Nov 27, 2026). Each transcription was verified against eCFR by SHA-256 hash (all six matched). Section selection: Claude, paired one-to-one with the synthetic policies.

## Active planted conflicts (use these for the 2 conflict questions)

### 1. Conflict between policies: discharge summary transmission deadline
- **HPR-CM-001 §7.2.3:** finalized discharge summary transmitted **within 24 elapsed hours** of discharge (§7.1 also sets a 24-hour completion deadline).
- **HPR-CM-002 §4.3:** complete discharge summary sent **within 72 hours** of discharge.
- **Correct system behavior:** report both values, cite both policies, and flag the conflict. It should not pick one silently.

### 2. Inconsistency between policies: high fall-risk threshold
- **HPR-NUR-014 §2.2:** high risk = Morse **45 or above**.
- **HPR-NUR-022 §3.3:** refers to high fall risk as Morse **51 or above**.
- **Correct behavior:** note the two thresholds and their sources.

## Retired issues

### 3. (Retired Nov 30) Policy vs 42 CFR 482.43 patient choice
- Steve rewrote HPR-CM-001 §5.1–5.2: no preferred-network restriction, and the provider list is presented proactively. The planted conflict no longer exists.
- Questions about patient choice now have a straightforward answer from HPR-CM-001 §5 (and the CMS text once added).

### 4. (Never activated) Verbal report scope mismatch
- Created briefly by Steve's §7 rewrite, then resolved by Edit 15 (HPR-CM-002 now points to HPR-CM-001 §7.3). No conflict exists.

## Ambiguities that are NOT conflicts (possible "ambiguous" questions)

- **Follow-up priority (HPR-CM-001 §8.2.3):** says the next action depends on "the patient's follow-up priority," but no section defines priority levels. Correct behavior: say the policy doesn't define them; it may mention the routine vs time-sensitive distinction in §8.1.2–8.1.3.

## Facts useful for answerable questions (examples, not the test set)

Write your own 10 answerable questions. Areas with specific, citable facts:
- Screen within 4 hours of admission; evaluation within 24 elapsed hours; first outreach within 48 elapsed hours; weekend review window Friday 3 p.m.–Monday 7 a.m. (HPR-CM-001)
- Pharmacist reconciliation criteria; after-9 p.m. rule (HPR-CM-002)
- Neuro-check schedule after a fall; provider notification within 30 minutes (HPR-NUR-014)
- Violent-restraint order durations by age; monitoring frequency (HPR-NUR-022)
- When soap and water are required; fingernail length (HPR-IC-003)
- RCA start and completion deadlines; disclosure within 24 hours (HPR-QM-005)

## CMS ↔ HPR pairings and how they relate (checked by Claude)

| CMS section | Paired HPR policy | Relationship |
|---|---|---|
| 482.43 Discharge planning | HPR-CM-001, HPR-CM-002 | Consistent after Steve's revision (patient choice §5; information at discharge §7.2.1). 482.43 sets no hour-based deadline for the evaluation ("timely basis"); the 24-hour clock is hospital policy. |
| 482.13 Patient's rights, (e)–(g) | HPR-NUR-022 | Consistent. Order limits (4 h / 2 h / 1 h) match. HPR is stricter in places: face-to-face by physician/LIP only (CMS also allows a trained RN, (e)(12)); annual training (CMS: "periodic," per hospital policy). Stricter ≠ conflict. |
| 482.42 Infection prevention | HPR-IC-003 | No conflict. CMS sets program requirements, not hand-hygiene specifics. |
| 482.21 QAPI | HPR-QM-005 | No conflict. CMS requires tracking adverse events and analyzing causes; HPR sets the reporting mechanics. |
| 482.24 Medical records | HPR-CM-001 §7 | No conflict. CMS requires a discharge summary ((c)(4)(vii)) and record completion within 30 days of discharge ((c)(4)(viii)), but no 24- or 72-hour transmission deadline. Possible "trap" question: a system that answers "CMS requires 24 hours" is wrong. |
| 482.23 Nursing services | HPR-NUR-014 (loosely) | No direct overlap with fall prevention. |

## Ideas for out-of-corpus questions (should return "not found")

Updated after the CMS sections were added. Avoid these former ideas, which are now partly covered:
- ~~Visitor hours~~: 482.13(h) covers visitation *rights* (but not hours). Asking for hours is a good near-miss test: the correct answer is "no visiting hours are specified."
- ~~Blood transfusion consent~~: 482.23(c)(4) covers transfusion *administration* and 482.24(c)(4)(v) covers consent forms in general. Too close to call cleanly; drop it.

Safer out-of-corpus questions:
- Time of daily care progression rounds (removed from HPR-CM-001; set in unit schedules not in the corpus)
- Content of a language access or interpreter services policy (none exists)
- Parking validation; cafeteria hours; chaplain or spiritual care services
