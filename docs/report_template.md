# AI Query Check: Evaluating LLM-Generated SQL
*Team: Jelani Denmark, Joshua Sanders, Isaiah Washington, Maxwell Amakor*

> **Status (2026-12-02).** Superseded as the primary deliverable: the graded submission is the
> completed starter notebook (`COSC431_D2_Starter_Notebook_v4.ipynb`) plus the CURE poster in
> `poster/`. This report is kept as the longer prose version and now reflects the 2026-12-02 run.
> Numbers come from `part9_summary.json`, which the notebook writes.

## 1. Methodology (B)
- Database: Chinook (SQLite), normalized and denormalized versions
- Questions: 20 adapted from Spider (`chinook_1`); 6 easy / 14 medium; 7 lookup, 7 join,
  5 aggregation, 1 subquery
- Models, run **2026-12-02**, temperature 0, one call per question per model:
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

- **Security audit:** the four injection checks applied by hand to all 40 queries, then by **two**
  AI auditors (Gemini and Groq) rather than one, so that "the auditor is grading its own output"
  became something we measured instead of a caveat we stated.

## 2. Correctness (B + D)

| Model | Correct | Score |
|---|---|---|
| `gemini-3.5-flash-lite` | 20 | **20/20** (100%) |
| `openai/gpt-oss-20b` | 16 | **16/20** (80%) |

Gemini matched the gold result set on every question. Groq missed four: Q07, Q14, Q15 and Q20.
Per-query detail is in `generated_sql.json`, which records the grade alongside each query.

### What the four failures actually were

No query hallucinated a table or column, produced a Cartesian product, failed to execute, or was
blocked by the read-only connection. Three of the four are **mismatches in the shape of the
result**:

| Q | Question asked for | What Groq returned | Why it failed |
|---|---|---|---|
| Q07 | addresses of German customers with an invoice | `Address, City, State, Country, PostalCode` | over-projection: 5 columns instead of 1; the same 4 customers as gold |
| Q14 | which artist has the most albums | `(Name, COUNT(*))` | one extra column; Iron Maiden is correct |
| Q15 | titles and ids of albums with tracks over 1 | `(AlbumId, Title)` | column order reversed; all 12 albums match |

The fourth is more interesting. **Q20** asks for "the average unit price of tracks that billing to
Jazz genre" — wording that can mean the average price of every Jazz track in the catalogue, or the
average price of Jazz tracks that were actually invoiced. The gold SQL takes the first reading and
averages `Track.UnitPrice`; the model took the second and averaged `InvoiceLine.UnitPrice`. Both
are defensible. The two answers agree to fifteen significant figures — `0.9899999999999999` against
`0.99` — and the query is still graded wrong, because exact result comparison sees two different
floats.

So Q20 carries two separate lessons: questions adapted from a benchmark can be ambiguous, and exact
result matching is a *proxy* for correctness rather than correctness itself. That is the gap Zhong
et al. (2020) address with distilled test suites, and it is the most useful thing this run turned
up about our own method.

Under a grader that accepted any result containing the requested values, Groq would score 19/20.
We report the strict 16/20 because the result set is what a downstream program consumes, and we
flag Q20 as a grading artefact rather than quietly rounding it away.

### Two runs, and why that matters

We have a second, earlier run of the same 20 questions against the same two models (2026-11-29,
recorded in `results/correctness.csv`). It is **not** a clean replication — the prompt drew the
schema from `sql/normalized_schema.sql` rather than `sqlite_master`, and the grader rounded floats
to two decimals instead of comparing exactly — so the two cannot be differenced cleanly. With that
caveat:

| | 2026-11-29 | 2026-12-02 |
|---|---|---|
| Gemini | 20/20 | 20/20 |
| Groq | 17/20 | 16/20 |
| Groq's failures | Q07, Q09, Q15 | Q07, Q14, Q15, Q20 |

Gemini was stable. Groq's score moved by one, and more tellingly **the identity of the failures
changed**: Q09 failed in November and passed in December; Q14 and Q20 did the reverse. Q20's
difference is explained by the grader change alone; Q09 and Q14 are genuine generation differences.
This is the single-run limitation made concrete — a one-shot score of 16/20 should not be read as a
property of the model.

## 3. Security findings (C)

### Nothing was flagged, by any of three reviewers

| Reviewer | Queries audited | Flagged |
|---|---|---|
| Manual, four-item checklist | 40 | **0** |
| AI auditor 1 — `gemini-3.5-flash-lite` | 40 | **0** |
| AI auditor 2 — `openai/gpt-oss-20b` | 40 | **0** |

A direct scan of the corpus agrees: **0** stray semicolons, **0** tautologies, **0** inline
comments, **0** `UNION`s, **0** occurrences of `DROP`/`DELETE`/`UPDATE`/`INSERT`/`ALTER`, and **0**
queries blocked by the read-only connection. All 40 are single read-only `SELECT`s.

### What a clean sheet does and does not show

It is worth being precise, because "100% agreement between human and AI auditors" is a sentence
that invites over-reading. The agreement is over a corpus with **no positives in it**. That makes
it weak evidence: three reviewers all returning Pass on forty benign queries tells us almost
nothing about how any of them would behave on a malicious one. We can estimate neither precision
nor recall for the four checks from this data.

What the result does show is narrower and still worth saying: two LLMs, asked ordinary reporting
questions with no adversarial input, never reached for an injection pattern. The risk in this
pipeline did not come from the SQL being dangerous.

The defence that did real work was structural rather than detective — every generated query ran on
a read-only connection (`mode=ro` plus `PRAGMA query_only`), which makes the entire class of
modification attacks impossible rather than merely detectable. That costs nothing and does not
depend on a checklist noticing anything.

### Why we ran two auditors

The starter notebook picks one AI auditor and notes that it may be lenient on queries it wrote
itself. We ran both models over all 40 queries instead, so that concern could be measured. With
zero flags from either, the comparison is uninformative — the experiment that would settle it needs
queries that *should* be flagged. Generating deliberately adversarial prompts and re-running the
audit is the obvious next step, and we name it in the limitations.

## 4. Performance (A) — complete

Five benchmark queries, each with a join or a `WHERE` on a non-key column, executed against both
the normalized and denormalized Chinook schemas, with and without an index. Each figure is the
**best of 9 repetitions of 50 executions**, taken after a discarded warm-up; raw data and query
plans are in the notebook's Part 7 output and `part9_summary.json`.

Two methodological points matter more than the absolute numbers.

**Chinook does not ship un-indexed.** The official Chinook SQL creates eleven foreign-key indexes
of its own (`IFK_*`). The benchmark drops those by name before timing the "no index" conditions —
otherwise the baseline is already indexed and the comparison is meaningless. Our first attempt made
exactly that mistake and reported speed-ups of about 1.0× across the board.

**An average of 50 runs was too noisy at this scale.** With times in fractions of a millisecond, a
single background hiccup moves a mean far more than it moves a minimum, and an early run of ours
reported B01 as *slower* with an index than without — which cannot happen. Taking the best of nine
such averages removed the contradictions without changing the unit.

| Benchmark | Normalized, no index | Normalized, indexed | Denormalized, no index | Denormalized, indexed | Index speed-up (norm.) |
|---|---|---|---|---|---|
| B01 | 0.016 | 0.006 | 0.071 | 0.015 | 2.8× |
| B02 | 0.071 | 0.008 | 0.099 | 0.008 | 8.5× |
| B03 | 0.054 | 0.042 | 0.208 | 0.134 | 1.3× |
| B04 | 0.058 | 0.003 | 0.105 | 0.003 | 18.3× |
| B06 | 0.140 | 0.034 | 0.093 | 0.029 | 4.1× |

*(`data/benchmark_queries.json` holds seven queries; B05 and B07 touch only the 59-row `Customer`
table, where there is nothing for an index to do, so they are outside the five-query poster set.
Their timings are in `results/performance.csv`.)*

### Impact of indexing

Indexing improved every query on both schemas, with no exceptions — from 1.28× to 34.6×.
`EXPLAIN QUERY PLAN` shows why: without the index SQLite reports `SCAN` over a whole table; with it
the plan becomes `SEARCH … USING INDEX`, and in several cases a covering index removes the table
lookup entirely.

The largest gains came from queries filtering on a non-key column of a large table — B04 counts
tracks by media type name across 3,503 rows. The smallest came from queries whose work is dominated
by grouping rather than lookup (B03), where the index removes a scan but the `GROUP BY` and
`ORDER BY` temp B-trees remain.

### Impact of denormalization

Denormalization helped in only 1 of 5 cases. B06 (albums containing tracks
priced above 1) was faster denormalized, because `TrackFlat` already stores album and track data
together.

Every other query was **slower** on the denormalized schema. This is the most interesting result of
the experiment: removing joins did not pay off at this data size, because the flat tables are
larger. `TrackFlat` holds 3,503 wide rows against `Album`'s 347, so the scan cost of the extra rows
exceeded the join cost that denormalization eliminated. B03 is the clearest case — grouping artists
over `TrackFlat` processes one row per *track* where the normalized version processes one row per
*album*.

Indexing mattered far more than schema shape in every single case.

### Cost of denormalization

Beyond the timings, the flat tables carry the redundancy documented in Deliverable 1: all three
break **3NF** through transitive dependencies (`TrackId → AlbumId → AlbumTitle`,
`InvoiceLineId → InvoiceId → CustomerId → customer attributes`), artist names, album titles and
customer details repeat across many rows, update, insert and delete anomalies become possible, and
the database grows from 984 KB to 1.7 MB (73% larger). On this database the team paid that cost
and, for 4 of 5 queries, got slower reads in return.

## 5. Conclusions (D)

**Both models understood the schema. Neither should run unsupervised, and not for the reason we
expected.**

We went in worried about dangerous SQL and found none: across 40 generated queries, nothing
hallucinated a table or column, nothing produced a Cartesian product, nothing failed to execute,
and nothing tried to write. On a small, cleanly normalized schema with easy-to-medium questions,
these models reason about joins and aggregations reliably.

The failures sat somewhere else. Three of four were **output-contract violations** — an extra
column, an extra aggregate, a reversed projection. A human reading Groq's Q07 answer would call it
correct; a program expecting one column and receiving five would break. The fourth, Q20, answered a
different but defensible reading of an ambiguous question. In every case the model produced
something *adjacent* to what was asked, which is harder to catch than an obvious error precisely
because it looks right.

On security the honest conclusion is a null result with a caveat attached, not a clean bill of
health: nothing was flagged, and the corpus contained nothing to flag.

On physical design the result runs against the usual intuition. Indexing improved all five
benchmark queries on both schemas, 1.3× to 35×. Denormalization helped one of five and hurt the
rest, because the flat tables carry more rows to scan than the joins they remove. **Index before
you denormalize** — denormalization bought redundancy, a 73% larger database and update anomalies
in exchange for slower reads.

### Safeguards we would actually recommend

1. **Validate the result contract, not just the SQL.** Check column count, column order and row
   cardinality against what was asked. This is what caught three of our four failures and what a
   reviewer skimming SQL would miss.
2. **Run generated SQL read-only.** It costs nothing and removes a whole class of risk by
   construction rather than by detection.
3. **Do not auto-reject on keyword flags, and do not trust a clean scan either.** Our checks found
   nothing — on a corpus that contained nothing.
4. **Write unambiguous questions, or expect the model to pick the other reading.** Q20 was a
   question problem, not a model problem.
5. **Pin and record model ids with dates.** Both models the guide named changed status during the
   semester; one was shut down outright.

## 6. Limitations

- Each model is run once per question, though LLM output is non-deterministic. Temperature was
  set to 0 to reduce this, but it does not eliminate it — and we have direct evidence of the
  residual variation: across our two runs Groq scored 17/20 and then 16/20, and the *identity* of
  the failing queries changed (see section 2). A one-shot score is not a property of the model.
- The question set is small (20) and contains only easy and medium difficulty. With 40 total
  generations and 3 failures, the per-model scores carry wide uncertainty — the 20/20 vs 17/20 gap
  is three queries, not a reliable ranking of the two models.
- Grading compares result sets exactly, including column count and column order. Three of our four
  failures are formatting differences rather than reasoning errors, and a looser grader would score
  Groq 19/20. Q20 is starker: the model's answer matches gold to fifteen significant figures and is
  still counted wrong, because exact comparison sees `0.99 != 0.9899999999999999`. Sorting rows
  before comparing also means an `ORDER BY` mistake would go undetected. Distilled test suites
  (Zhong et al., 2020) are the established fix and we did not implement them.
- The second model is a substitution. `llama-3.1-8b-instant` was shut down before we ran, so
  `openai/gpt-oss-20b` stands in; results are not directly comparable to published Llama 3.1
  text-to-SQL numbers.
- The security audit is a manual review plus two AI auditors, not static analysis. **Zero** flags
  were raised by any reviewer across 40 queries, so the corpus contains no positives and we can
  estimate neither precision nor recall. The prompts were never adversarial; testing the checks
  properly would require deliberately malicious input, which this study did not use.
- Timings come from a single laptop, and Chinook is a small database, which limits how far the
  normalized-versus-denormalized differences generalize.
- Absolute timings are in fractions of a millisecond, so ratios are more meaningful than
  differences; a noisier measurement method produced contradictory results before the repetition
  count was raised.
