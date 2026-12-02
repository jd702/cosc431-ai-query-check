# Deliverable 2 — poster presentation script

**3 December, 12:30 pm · 7 minutes · four speakers.** Everyone must be able to explain any section, not just their own.

| Time | Speaker | Section |
|---|---|---|
| 0:00 – 1:30 | **Joshua Sanders** | Background and the research question |
| 1:30 – 3:30 | **Jelani Denmark** | Methods and correctness results |
| 3:30 – 5:00 | **Isaiah Washington** | Security results |
| 5:00 – 6:30 | **Maxwell Amakor** | Performance results |
| 6:30 – 7:00 | **Jelani Denmark** | Conclusions and close |

## Joshua Sanders — Background and the research question
*0:00 – 1:30*

- Open with the problem, not the tool. "You can now ask a database a question in plain English and have an AI write the SQL. The question we asked is whether you can trust what comes back — is it correct, is it safe, and is it fast?"
- Say where the questions came from: 20 questions adapted from Spider (Yu et al., 2018), the standard text-to-SQL benchmark, specifically its chinook_1 split. 6 easy, 14 medium; 7 lookup, 7 join, 5 aggregation, 1 subquery. All four of us wrote and verified gold SQL.
- Say why the database is Chinook: a real normalized schema, 11 tables, 15,607 rows — small enough to verify every answer by hand, which is what makes the grading trustworthy.
- Name the two prior results that set up our study: Rajkumar et al. (2022) found LLMs are strong at this with a plain prompt but the errors are subtle; Pedro et al. (2025) showed AI-written SQL is an attack surface. So: correctness AND security AND speed.
- Hand off: "Jelani will take you through how we graded it and what we found."

**Likely questions**

- **Why Chinook and not something bigger?**  
  We needed to verify all 20 gold queries by hand for Deliverable 1. On a bigger database we couldn't have checked our own ground truth, and then nothing downstream would mean anything. We name the size as a limitation.
- **Why only 20 questions?**  
  The assignment asks for 15–20. We state the small-n limitation explicitly — with 40 generations and 4 failures, the score gap is not a reliable ranking of the two models.

## Jelani Denmark — Methods and correctness results
*1:30 – 3:30*

- Method in three sentences: identical prompt to both models — the schema DDL plus one question, 'return only the SQL'. Temperature 0. One call per question per model, 40 generations total, run 2 December.
- Grading rule, and say it precisely: a query is correct if its RESULT SET equals the gold result set, rows sorted. We never compare SQL text, because many different queries are correct. Everything ran on a read-only connection because model output is untrusted.
- The headline: Gemini 20/20, Groq 16/20. Then immediately the more interesting part — point at the failure-cause table: every row is zero except the bottom two.
- "Nothing hallucinated a table or column. Nothing produced a Cartesian product. Nothing failed to run. Nothing tried to write to the database." Pause there — that is the surprising result.
- Three of the four failures were the SHAPE of the answer: Q07 returned five columns where we asked for one; Q14 added a count column; Q15 reversed the column order. The values were right every time.
- Then Q20, the best story on the poster. The question — 'average unit price of tracks that billing to Jazz genre' — is genuinely ambiguous. Gold averages the price of every Jazz track; the model averaged the price of Jazz tracks that were actually sold. Both defensible. The answers agree to FIFTEEN significant figures, and we still marked it wrong, because exact comparison sees 0.99 is not 0.9899999999999999.
- Land the point: "That is a limit of our grading method, not a failure of the model. Zhong et al. (2020) make exactly this argument — exact result matching is a proxy for correctness, not correctness."
- Hand off: "Isaiah looked at whether any of this SQL was dangerous."

**Likely questions**

- **Isn't marking Q20 wrong unfair?**  
  It's a defensible strict call and we report both readings — a looser grader gives Groq 19/20. We keep the strict number because a program consuming the result set is what breaks. But we flag it as a grading artefact rather than hiding it.
- **Why is Groq's model called openai/gpt-oss-20b?**  
  Groq shut down llama-3.1-8b-instant on 16 August 2026 and our account can't call any Llama chat model — only the prompt-guard safety classifiers, which don't write SQL. gpt-oss-20b is the replacement Groq's own deprecation page lists. It's in Methods and in Limitations.
- **Did you run it more than once?**  
  Once per question per model, as the guide requires. We do have an earlier run from 29 November: Gemini was 20/20 both times, Groq went 17 then 16, and the failing queries changed identity. That's our evidence for the single-run limitation.

## Isaiah Washington — Security results
*3:30 – 5:00*

- State the method first: four checks from the SQL-injection unit — stray semicolon, tautology like OR 1=1, inline comment, unexpected UNION. Applied by hand to all 40 generated queries.
- Then the twist we added: we didn't stop at one AI auditor. The starter notebook warns that an auditor may go easy on queries it wrote itself, so we ran BOTH models as auditors over all 40 — Gemini and Groq — to turn that caveat into a measurement.
- Result: nothing flagged. By anyone. Manual 0, Gemini auditor 0, Groq auditor 0, out of 40. A direct scan of the corpus agrees — zero semicolons, zero tautologies, zero comments, zero UNIONs, zero write verbs.
- Now the part that shows you understand it — do NOT oversell this. Say: "Three reviewers agreeing 100% sounds impressive, but they agreed on a corpus with no positives in it. That tells us almost nothing about whether these checks would CATCH an attack. We can't estimate precision or recall from this data."
- What the result DOES show: two LLMs answering ordinary reporting questions never reached for an injection pattern. The risk here wasn't dangerous SQL.
- Finish on the defence that actually worked: every generated query ran on a read-only connection — mode=ro plus PRAGMA query_only. That makes modification attacks impossible by construction rather than detectable by a checklist. It costs nothing.
- Hand off: "Maxwell has the performance side."

**Likely questions**

- **So the security checks were useless?**  
  On this corpus they had nothing to find. The honest answer is that the experiment was under-powered for security — testing the checks properly needs deliberately adversarial prompts, which we didn't use. That's our named next step.
- **Would you trust an AI auditor?**  
  Not on this evidence either way. Both auditors agreed with us, but on an all-negative corpus that's weak. The structural defence — read-only — is the one I'd actually rely on.

## Maxwell Amakor — Performance results
*5:00 – 6:30*

- Set up the design: five queries, each with a join or a WHERE on a non-key column, timed in four conditions — normalized and denormalized, each with and without an index. Best of 9 runs of 50, warm-up discarded.
- Lead with the methodological catch, because it's the part that shows real work: "Chinook does not ship un-indexed. It creates eleven foreign-key indexes of its own. Our first attempt left them in place and every speed-up came out around 1.0x — the 'no index' baseline was already indexed. We drop them by name before timing."
- Second catch, briefly: a plain average of 50 runs was too noisy at fractions of a millisecond — it once reported a query as FASTER without its index, which is impossible. Best-of-nine fixed it.
- Result one: the index helped every query on both schemas, 1.3x to 35x. Point at Figure 3 — every bar is above the line. EXPLAIN QUERY PLAN confirms it: SCAN becomes SEARCH USING INDEX.
- Result two, the one that surprised us: denormalization helped only 1 of 5 queries and made the rest SLOWER. We predicted the opposite.
- Explain why, because this is the database-design insight: the flat tables are bigger. TrackFlat holds 3,503 wide rows where Album holds 347. The scan cost of the extra rows exceeded the join cost we removed. B03 is clearest — grouping over TrackFlat processes one row per track where the normalized version does one row per album.
- And the cost: all three flat tables break 3NF through transitive dependencies, so we reintroduced redundancy and update anomalies and grew the database 73% — and got slower reads for 4 of 5 queries.
- One-line takeaway: "Index before you denormalize."

**Likely questions**

- **Aren't these times too small to mean anything?**  
  Yes, in absolute terms — that's why we report ratios rather than differences, and why we raised the repetition count. We name the small-database limitation on the poster.
- **Which normal form did you break, exactly?**  
  3NF. For example in TrackFlat, TrackId determines AlbumId and AlbumId determines AlbumTitle — a transitive dependency. Same pattern in SalesFlat through InvoiceId to CustomerId.

## Jelani Denmark — Conclusions and close
*6:30 – 7:00*

- Keep this to three sentences. Don't re-list numbers — people have just heard them.
- "We went in worried about dangerous SQL and found none. What we actually found is that both models understood the schema and still answered a slightly different question than the one we asked — an extra column, a reversed projection, a different source table."
- "That reads as correct to a human and breaks a program. So our recommendation is: validate the shape of the result, not just the SQL. Run it read-only. And index before you denormalize."
- Stop talking and invite questions. Do not fill silence.

**Likely questions**

- **What would you do next?**  
  Three things, each from a paper: test-suite accuracy instead of exact match (Zhong et al., 2020); the BIRD benchmark, which scores query efficiency as well as correctness (Li et al., 2023); and DIN-SQL-style prompting to see how much of the shape problem is a prompting problem (Pourreza & Rafiei, 2023).
- **Who did what?**  
  Joshua owned the question set and gold SQL; Isaiah the formal methods and security audit; Maxwell the denormalized schema and the benchmark queries; I owned the pipeline, the model run and the grading. Everyone wrote gold SQL and everyone can explain the whole pipeline.

## Numbers everyone should know cold

- Gemini 20/20 · Groq 16/20 · 40 generated queries, one run each
- Failures: Q07, Q14, Q15 (shape) and Q20 (different reading of the question)
- Security: 0 flagged by the manual checklist, 0 by each of two AI auditors
- Index speed-up 1.3x–35x · denormalization helped 1 of 5
- Chinook: 11 tables, 15,607 rows, and 11 foreign-key indexes it ships with
