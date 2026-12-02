# COSC 431 — Deliverable 2: what to submit

**Due Wednesday 3 December, 12:30 pm.** Late work is not accepted for presentation, and
**there is no credit without presenting.** 7 minutes per team.

Everything below is also copied, ready to upload, into **`~/Downloads/COSC431_D2_Submission/`**.

## Upload these

| # | File | What it is |
|---|---|---|
| 1 | `COSC431_D2_Starter_Notebook_v4.ipynb` | the completed starter notebook, run top to bottom, outputs and Poster Boxes 0–9 included |
| 2 | `generated_sql.json` | all 40 generated queries (20 questions × 2 models, one run each) |
| 3 | `COSC431_AIQueryCheck_CURE_Poster.pptx` | the CURE poster |
| 4 | `COSC431_AIQueryCheck_CURE_Poster.pdf` | the same poster as PDF |

Supporting files included in the folder (not required, but they back up every number):
`ai_security_audit.json`, `part9_summary.json`, `fig_correctness.png`, `fig_timing.png`,
`fig_speedup.png`.

## Before you upload — two things only a person can do

1. **Fill in the names.** The poster has exactly two placeholders: `[TA names]` and
   `Dr. [Instructor Name]` with `[instructor]@bowiestate.edu`. Open the `.pptx`, replace them,
   then re-export the PDF (File → Export → PDF). Nothing else on the poster needs editing.
2. **Read the five required papers.** Yu et al. 2018 (Spider); Rajkumar et al. 2022; Zhong et al.
   2020; Pedro et al. 2025; the PeerJ survey. Every team member is expected to have read them and
   can be asked to explain them during the presentation. Links are in the notebook's reading list.

## Reproducing the run

```bash
cd cosc431-ai-query-check
cp .env.example .env            # then paste in your own Gemini and Groq keys
./.venv/bin/python scripts/check_keys.py
```

Then run the notebook top to bottom. It will **not** re-call the API for anything already in
`generated_sql.json` or `ai_security_audit.json` — the caches exist so that re-running fills gaps
rather than replacing answers, which is what keeps "one run per question per model" true.

## Where the rest of the project lives

| Path | What |
|---|---|
| `data/questions.json` | the 20 questions with verified gold SQL (Deliverable 1) |
| `data/benchmark_queries.json` | the 7 benchmark queries and their denormalized rewrites |
| `sql/` | normalized and denormalized DDL |
| `docs/TEAM_PLAN.md` | task status, what is outstanding, and the 7-minute presentation plan |
| `docs/report_template.md` | the longer written report (not part of the D2 upload) |
| `docs/COSC431_Deliverable1_AIQueryCheck.pdf` | Deliverable 1 |
