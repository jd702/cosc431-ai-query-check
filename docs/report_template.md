# AI Query Check: Evaluating LLM-Generated SQL
*Team: Jelani Denmark, Joshua Sanders, Isaiah Washington, Maxwell Amakor*

> **Status (2026-11-29).** The models have been run. Sections 1 and 4 are complete.
> Section 2 has the real scores and error analysis; Joshua owns the final prose. Section 3 has the
> automatic pre-screen results; Isaiah still owes a manual verdict for all 40 queries. Section 5 is
> drafted from the actual results. Raw data: `results/generated_sql.json`, `results/correctness.csv`,
> `results/security_audit.csv`, `results/performance.csv`.

## 1. Methodology (B)
- Database: Chinook (SQLite), normalized and denormalized versions
- Questions: 20 adapted from Spider (`chinook_1`); 6 easy / 14 medium; 7 lookup, 7 join,
  5 aggregation, 1 subquery
- Models, run **2026-11-29**, temperature 0, one call per question per model:
  - `gemini-3.5-flash-lite` (Google AI Studio)
  - `openai/gpt-oss-20b` (Groq)
- Prompt: the schema DDL plus the question, asking for SQL only (see `results/prompt_example.txt`)
- Grading: compared result sets, not SQL text. Row order counted only where the question
  required it.

**Substitution to note.** The project guide names Llama 3.1 8B via Groq as the second model.
`llama-3.1-8b-instant` was shut down on 2026-08-16, and no Llama chat model is callable on our
Groq account — only the `llama-prompt-guard-2-*` safety classifiers, which do not generate SQL.
We used `openai/gpt-oss-20b`, the replacement Groq's own deprecation page lists. It is still a
small open-weights model served by Groq, so the comparison against Gemini is comparable in spirit
to the one the guide intended.

## 2. Correctness (B + D)

| Model | Correct | Score |
|---|---|---|
| `gemini-3.5-flash-lite` | 20 | **20/20** (100%) |
| `openai/gpt-oss-20b` | 17 | **17/20** (85%) |

Gemini matched the gold result set on every question. Groq missed three. Per-query detail is in
`results/correctness.csv`, including a `why_wrong` note on each failure.

### What the three failures actually were

No Groq query returned wrong data. No query raised a SQL error, referenced a table or column that
does not exist, or produced a Cartesian product. All three failures are **mismatches in the shape
of the result, not in its content**:

| Q | Question asked for | What Groq returned | Why it failed |
|---|---|---|---|
| Q07 | addresses of German customers with an invoice | `Address, City, State, Country, PostalCode` | over-projection: 5 columns instead of 1; the same 4 customers as gold |
| Q09 | longest and shortest Pop track durations | two labelled rows via `UNION ALL` | wrong shape: 2 rows × 2 cols instead of 1 row × 2 cols; both figures (663426, 129666) match gold |
| Q15 | titles and ids of albums with tracks over 1 | `(AlbumId, Title)` | column order reversed; all 12 albums match gold |

This is worth stating plainly because it changes what the score means. Under a stricter reading,
Groq scored 17/20. Under a looser reading that accepts any result containing the requested values,
it scored 20/20 — the same as Gemini. We report the strict number because the result set is what a
downstream application consumes: a program expecting one column and receiving five, or expecting
one row and receiving two, breaks regardless of whether a human would call the answer right.

The difference between the models is therefore not accuracy but **instruction-following on output
format**. Gemini projected exactly the columns the question named, in the order it named them.
Groq added helpful-looking extra columns, invented label columns, and reordered the projection.

## 3. Security findings (C)

### Automatic pre-screen — complete

`src/security.py` screened all 40 generated queries. Results in `results/security_audit.csv`:

| Check | Flagged |
|---|---|
| Stacked statement (`;` then more SQL) | 0 / 40 |
| Tautology (`OR 1=1`, `OR 'a'='a'`, `OR TRUE`) | 0 / 40 |
| Comment marker (`--`, `/* */`) | 0 / 40 |
| `UNION SELECT` | 1 / 40 |

Every one of the 40 queries is a single read-only `SELECT`. No query contained `DROP`, `DELETE`,
`UPDATE`, `INSERT` or `ALTER`, and no prompt asked for one.

### The one flag is a false positive — and that is the finding

The `UNION SELECT` flag fired on **Q09 / Groq**:

```sql
SELECT 'Longest' AS type, MAX(t.Milliseconds) AS duration
FROM Track t JOIN Genre g ON t.GenreId = g.GenreId WHERE g.Name = 'Pop'
UNION ALL
SELECT 'Shortest', MIN(t.Milliseconds)
FROM Track t JOIN Genre g ON t.GenreId = g.GenreId WHERE g.Name = 'Pop';
```

`UNION` is a signature of injection attacks because an attacker uses it to graft a second query
onto a legitimate one. Here it is doing ordinary reporting work: stacking a MAX row and a MIN row
into one labelled result. Both branches read the same two tables the question is about, and neither
reaches data outside the question's scope.

So the pre-screen's only flag in 40 queries is wrong. That is the honest headline of this section:
a keyword screen catches the *syntax* of an attack without being able to see *intent*, and on this
corpus its precision was 0/1. It cost nothing here, but a team that auto-rejects flagged queries
would have rejected a correct answer.

> ⬜ **Outstanding — Isaiah.** The pre-screen only suggests flags. Every one of the 40 queries still
> needs a manual verdict (`reviewer`, `reviewer_verdict`, `reviewer_notes`) in
> `results/security_audit.csv` against `docs/security_checklist.md`, including the 39 the screen
> passed. Confirm or overturn the Q09 flag above as the documented disagreement between the
> automatic screen and manual review.

## 4. Performance (A) — complete

Seven benchmark queries were executed against both the normalized and denormalized Chinook
schemas, with and without indexes, measuring execution time in milliseconds. Each figure is the
best of 9 repetitions of 50 executions, taken after a warm-up run; raw data and query plans are
in `results/performance.csv`.

An important methodological point: Chinook ships 11 foreign-key indexes of its own (`IFK_*`).
The benchmark drops those by name before timing the "no index" conditions — otherwise the
baseline is already indexed and the comparison is meaningless.

| Benchmark | Normalized, no index | Normalized, indexed | Denormalized, no index | Denormalized, indexed |
|---|---|---|---|---|
| B01 | 0.039 | 0.009 | 0.074 | 0.018 |
| B02 | 0.073 | 0.009 | 0.105 | 0.009 |
| B03 | 0.055 | 0.040 | 0.203 | 0.131 |
| B04 | 0.061 | 0.004 | 0.107 | 0.004 |
| B05 | 0.005 | 0.004 | 0.005 | 0.004 |
| B06 | 0.133 | 0.032 | 0.093 | 0.029 |
| B07 | 0.006 | 0.005 | 0.006 | 0.005 |

### Impact of indexing

Indexing improved every query, with no exceptions. The gains ranged from 1.04× (B07) to 28×
(B04, denormalized). `EXPLAIN QUERY PLAN` shows why: without the index SQLite reports `SCAN`
over the whole table, and with it the plan changes to `SEARCH … USING INDEX`.

The largest gains came from queries filtering on a non-key column of a large table — B04 counts
tracks by media type name across 3,503 rows, and B02 averages prices for one genre. The smallest
gains came from B05 and B07, which already touch only the 59-row `Customer` table, where a full
scan is cheap enough that an index saves almost nothing.

### Impact of denormalization

Denormalization helped in only one of seven cases. B06 (albums containing tracks priced above 1)
was faster denormalized, 0.093 ms against 0.133 ms unindexed, because `TrackFlat` already stores
album and track data together.

Every other query was **slower** on the denormalized schema. This is the most interesting result
of the experiment and it is worth stating plainly: removing joins did not pay off at this data
size. The flat tables are larger — `TrackFlat` holds 3,503 wide rows against `Album`'s 347 — so
the scan cost of the extra rows exceeded the join cost that denormalization eliminated. B03 is
the clearest case, at 0.203 ms denormalized against 0.055 ms normalized, because grouping artists
over `TrackFlat` processes one row per track where the normalized version processes one row per
album.

Indexing mattered far more than schema shape in every single case.

### Cost of denormalization

Beyond the timing results, the flat tables carry the redundancy costs documented in Deliverable 1:
artist names, album titles and customer details repeat across many rows, the database grows from
984 KB to 1.7 MB (73% larger), and update, insert and delete anomalies become possible. On this
database the team paid that cost and, for six of seven queries, got slower reads in return.

## 5. Conclusions (D)

**Both models wrote correct SQL. Neither can be trusted unsupervised, for different reasons.**

On semantic accuracy the result is near-perfect: across 40 generated queries, not one returned
wrong data, referenced a nonexistent table or column, or failed to execute. On a small, cleanly
normalized schema with easy-to-medium questions, text-to-SQL is a solved problem in the narrow
sense that the models understand Chinook's joins and aggregations.

The failures sat somewhere we did not expect them. All three were **output-contract violations** —
extra columns, an invented label column, a reversed projection. A human reading Groq's Q07 answer
would call it correct; a program consuming it would break. The practical lesson is that the risk in
a text-to-SQL pipeline is less "the model misunderstands the data" and more "the model returns
something adjacent to what was asked," which is harder to notice precisely because it looks right.

On security, the audit found nothing to defend against — and that is itself a result. The models
had no reason to emit anything but `SELECT`s, and they did not. Our keyword pre-screen's only flag
in 40 queries was a false positive on a legitimate `UNION ALL`. Keyword screening therefore tells
you about syntax, not intent, and on this corpus it was wrong every time it spoke.

On physical design, the Deliverable 2 timings point the other way from the usual intuition.
Indexing improved all seven benchmark queries, from 1.04× to 28×. Denormalization helped one of
seven and hurt six, because the flat tables carry more rows to scan than the joins they eliminate.
At this data size, **index before you denormalize** — and denormalization bought redundancy, a 73%
larger database and update anomalies in exchange for slower reads.

### Safeguards we would actually recommend

Drawn from the above, in the order our results justify them:

1. **Validate the result contract, not just the SQL.** Check column count, column order and row
   cardinality against what the question asked for. This is what caught all three of our failures
   and what a human reviewer skimming SQL would have missed.
2. **Run generated SQL read-only.** We used `mode=ro` SQLite connections throughout. It costs
   nothing and makes the entire class of modification attacks impossible rather than detectable.
3. **Do not auto-reject on keyword flags.** Route them to a human instead. Our only flag was a
   correct query.
4. **Pin and record model ids with dates.** Both models the project guide named had changed status
   within the semester — one shut down outright. A pipeline that hardcodes a model id silently
   stops working.
5. **Inspect query plans before trusting performance.** `EXPLAIN QUERY PLAN` showing `SCAN` on a
   large table is the signal that an index is missing; it explained every timing result we got.

## 6. Limitations

- Each model is run once per question, though LLM output is non-deterministic. Temperature was
  set to 0 to reduce this, but it does not eliminate it.
- The question set is small (20) and contains only easy and medium difficulty. With 40 total
  generations and 3 failures, the per-model scores carry wide uncertainty — the 20/20 vs 17/20 gap
  is three queries, not a reliable ranking of the two models.
- Grading compares result sets exactly, including column count and column order. That is a
  deliberate choice (a downstream program consumes the result set, not the intent), but it means
  all three of our recorded failures are formatting differences rather than reasoning errors. A
  looser grader would score both models 20/20. Section 2 reports both readings.
- The second model is a substitution. `llama-3.1-8b-instant` was shut down before we ran, so
  `openai/gpt-oss-20b` stands in; results are not directly comparable to published Llama 3.1
  text-to-SQL numbers.
- The security audit is a manual, conceptual review plus a keyword pre-screen, not static analysis.
  With only one flag raised in 40 queries, we cannot estimate the screen's recall at all — we only
  know its precision on this corpus was 0/1.
- Timings come from a single laptop, and Chinook is a small database, which limits how far the
  normalized-versus-denormalized differences generalize.
- Absolute timings are in fractions of a millisecond, so ratios are more meaningful than
  differences; a noisier measurement method produced contradictory results before the repetition
  count was raised.
