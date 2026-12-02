# Team Plan (4 people)

Fill in names on day one. Each role has one **owner** and one **backup**. The backup reviews the owner's work, so everyone learns the whole pipeline before the presentation.

| Role | Name | Backup | Owns |
|---|---|---|---|
| **A. Schema & Performance lead** | Maxwell Amakor | (C) | Chinook setup, denormalized schema + write-up, D2 Step 6 timing |
| **B. Question-set lead** | | (D) | Picking 15–20 Spider questions, gold SQL, notebook 01 |
| **C. Formal Methods & Security lead** | | (A) | Relational algebra/calculus (3–5 queries), D2 Step 5 security audit |
| **D. Pipeline lead** | Jelani Denmark | (B) | `.env`/API setup, notebook 02 Steps 3–4, correctness analysis |

## Status (as of 2026-09-17)

**Done — project scaffolding (Jelani, D):**
- Repo structure, `.gitignore`, `.env.example`, `requirements.txt`, setup instructions (README)
- `scripts/setup_db.py` (builds both SQLite DBs — not yet run against real Chinook)
- Shared code in `src/`: LLM calls, result-set grading, security pre-screen, timing helpers + offline tests (passing)
- Notebook 01 (run/verify gold SQL) and notebook 02 (generate → grade → audit → time) — code written, not yet run on real data
- Empty templates in `docs/` for the write-up, relational algebra, security checklist, report

**Starter examples only — the owner must replace/finish:**
- `data/questions.json` — 2 example questions (need 15–20 real ones) → B + all
- `sql/denormalized_schema.sql` — a sample SalesFlat/TrackFlat design → A
- `data/benchmark_queries.json` — 2 example timing queries → A

**Not started — open for teammates:** everything else in the checklists below
(Spider question selection, gold SQL, relational algebra, D1 write-up, security audit, timing
analysis, report sections, slides).

Everyone writes gold SQL: B picks the questions and splits them across all four people, about 5 each. Everyone also contributes to the report and presentation.

---

## Deliverable 1: start right after the normalization unit

| # | Task | Who | Done |
|---|---|---|---|
| 1 | Everyone: clone the repo, run setup, confirm `python -m unittest discover tests` passes | All | ☐ |
| 2 | Confirm the team uses Chinook (default) | All | ☐ |
| 3 | Shortlist ~25 easy/medium Spider questions from `chinook_1`/`store_1`, then cut to 15–20 with a mix: single-table, 2–3 table joins, aggregation, ≥1 subquery | B | ☐ |
| 4 | Split questions across 4 people. Each person writes gold SQL in `data/questions.json` and fills in `owner` | All | ☐ |
| 5 | Run notebook 01. Each result is checked by someone **other than** its author (peer review log) | B + all | ☐ |
| 6 | Write 3–5 queries in relational algebra/calculus and compare them to the SQL → `docs/relational_algebra.md` | C | ☐ |
| 7 | Finalize `sql/denormalized_schema.sql` and explain each change in NF terms | A | ☐ |
| 8 | Write-up: schema choice, question sources, adaptations → `docs/deliverable1_writeup.md` | A + B | ☐ |
| 9 | Final check against the D1 submission checklist (below) | C | ☐ |

**D1 submission checklist**
- ☐ Normalized DDL: `sql/normalized_schema.sql`
- ☐ Denormalized DDL + explanation: `sql/denormalized_schema.sql`, `docs/deliverable1_writeup.md`
- ☐ 15–20 questions + verified gold SQL + results: `data/questions.json`, `data/gold_results.json`
- ☐ 3–5 RA/RC queries + comparison: `docs/relational_algebra.md`
- ☐ Brief write-up: `docs/deliverable1_writeup.md`

---

## Deliverable 2 — **due Wednesday 3 December, 12:30 pm**

> **Hard deadline.** Everything (notebook + poster) must be submitted **before class starts at
> 12:30 pm on 3 December**. Late work is not accepted for presentation, and **there is no credit
> without presenting** — a team that does not present receives a zero. 7 minutes per team.

The assignment changed shape when the starter notebook came out: the deliverable is now the
**completed starter notebook** plus a **CURE research poster**, not the Markdown report. Two things
the original plan did not include: an **AI security auditor** (Part 6B) to compare against the
manual audit, and a **manual-vs-AI time/score table** (Part 9).

### What we submit

| # | Item | Where it is | Status |
|---|---|---|---|
| 1 | Completed starter notebook, run top to bottom with outputs | `COSC431_D2_Starter_Notebook_v4.ipynb` | ☑ |
| 2 | `generated_sql.json` — all 40 generations | repo root | ☑ |
| 3 | Poster Boxes 0–9 filled in | inside the notebook | ☑ |
| 4 | CURE poster, `.pptx` **and** PDF | `poster/` | ☑ |
| 5 | Poster presented in class, 3 Dec | — | ☐ |

Supporting files the notebook also produces: `ai_security_audit.json` (both auditors),
`part9_summary.json` (every poster number, machine-readable), `fig_correctness.png`,
`fig_timing.png`, `fig_speedup.png`.

### Task status

| # | Task | Who | Done |
|---|---|---|---|
| 1 | Own Gemini + Groq keys in own `.env` | All | ◐ Jelani done; others need theirs only to re-run locally |
| 2 | Confirm current model names and rate limits | D | ☑ `scripts/check_keys.py` |
| 3 | Part 4 — run every question through both models, **once each** | D | ☑ 40/40 |
| 4 | Part 5 — grade, and write `why_wrong` for each failure | D + B | ☑ |
| 5 | Part 6A — manual security audit of all 40 | C | ☑ filled in the notebook; **Isaiah to review and sign off** |
| 6 | Part 6B/6C — AI auditor, and manual-vs-AI comparison | C + D | ☑ both auditors run |
| 7 | Part 7 — benchmark 5 queries × 4 conditions | A | ☑ |
| 8 | Part 9 — manual vs AI time/score table | All | ☑ estimates in, measured side automatic |
| 9 | Required reading — **every member reads all 5 required papers** | All | ☐ **outstanding for everyone** |
| 10 | Poster built from the Poster Boxes | All | ☑ draft in `poster/`; needs TA + instructor names |
| 11 | Each member proofreads one section; one verifies every number | All | ☐ |
| 12 | Dry run — everyone explains a section that is not theirs | All | ☐ |

### Two things only a human can finish

1. **The reading.** Five required papers (Yu 2018 Spider; Rajkumar 2022; Zhong 2020; Pedro 2025;
   the PeerJ survey). Any teammate can be asked to explain them during the presentation, and they
   are cited in Boxes 1 and 8. The notebook's reading log has a one-sentence takeaway per paper to
   check your understanding against — read the papers, don't just copy the log.
2. **One e-mail address.** Authors are in — Isaiah Washington, Jelani Denmark, Joshua Sanders,
   Maxwell Amakor, Dr. Md Kamruzzaman Sarker\*. The corresponding-author address still reads
   `[confirm]@bowiestate.edu`; the department directory pattern suggests `msarker@bowiestate.edu`,
   but confirm it before printing. Then re-export the PDF.

### Presentation plan — 7 minutes, everyone speaks

| Time | Who | Section | The one thing to land |
|---|---|---|---|
| 0:00–1:30 | Joshua Sanders (B) | Background + research question | Where the 20 questions came from (Spider) and why Chinook — small enough to verify every gold answer by hand |
| 1:30–3:30 | Jelani Denmark (D) | Methods + correctness | Both models understood the schema; 3 of 4 failures were the *shape* of the answer, and Q20 was the question's fault |
| 3:30–5:00 | Isaiah Washington (C) | Security | 40 read-only SELECTs, zero flags from three reviewers — and why that is weak evidence, not a clean bill of health |
| 5:00–6:30 | Maxwell Amakor (A) | Performance | Index beat denormalization 5/5; Chinook's own `IFK_*` indexes had to be dropped first or the baseline is fake |
| 6:30–7:00 | Jelani Denmark (D) | Conclusions | Validate the shape of the result, not just the SQL |

**Full script, per person, with likely questions and answers:**
[`docs/presentation_script.md`](presentation_script.md). The same script is in the notes pane of
`poster/COSC431_AIQueryCheck_CURE_Poster.pptx`, and `poster/COSC431_D2_Speaker_Notes.pptx` is a
rehearsal deck with one slide per presenter.

Everyone must be able to answer questions about **any** section, not just their own.

---

## Working agreements
- **Git:** pull before you start. Commit small changes with clear messages. Only one person edits `questions.json` at a time, so say so in the chat before you do.
- **Weekly check-in** (15 min): what's done, what's blocked, what's next.
- **Never** paste API keys in chat or commit `.env`.
- If you're stuck for more than 30 minutes, ask your backup.
