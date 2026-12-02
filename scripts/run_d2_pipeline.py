"""Deliverable 2, Steps 3-5: generate SQL from both models, grade it, pre-screen it.

    python scripts/run_d2_pipeline.py

Non-interactive equivalent of notebooks/02_run_grade_audit_benchmark.ipynb Steps 3-5,
so the run can be reproduced from a terminal on Windows or macOS. Step 6 (timing) is
deliberately NOT here -- results/performance.csv was produced with a higher repetition
count than the notebook's default and must not be silently overwritten.

Generations are cached in results/generated_sql.json. Re-running never re-calls the API
for a question/model pair that already succeeded: the guide requires one run per question
per model, and it protects the free-tier quota.

Writes:
  results/generated_sql.json   raw + cleaned SQL for all 20 questions x 2 models
  results/prompt_example.txt   the exact prompt text, for the report's methodology
  results/correctness.csv      pass/fail per query (why_wrong left blank for humans)
  results/security_audit.csv   automatic pre-screen flags + empty reviewer columns
"""
import json
import sys
import time
from pathlib import Path

ROOT = Path(__file__).resolve().parent.parent
sys.path.insert(0, str(ROOT))

import pandas as pd  # noqa: E402

from src.grading import run_query, results_match  # noqa: E402
from src.llm import MODELS, build_prompt, generate_sql  # noqa: E402
from src.paths import DATA, NORM_DB, QUESTIONS, RESULTS, SCHEMA_DDL  # noqa: E402
from src.security import CHECKS, prescreen  # noqa: E402

SLEEP_SECONDS = 4  # stay under free-tier requests-per-minute limits


def load_inputs():
    questions = json.loads(QUESTIONS.read_text(encoding="utf-8"))
    gold_raw = json.loads((DATA / "gold_results.json").read_text(encoding="utf-8"))
    gold = {k: [tuple(r) for r in v] for k, v in gold_raw.items()}
    schema_ddl = SCHEMA_DDL.read_text(encoding="utf-8")
    RESULTS.mkdir(exist_ok=True)
    return questions, gold, schema_ddl


def step3_generate(questions, schema_ddl) -> dict:
    cache_path = RESULTS / "generated_sql.json"
    generated = json.loads(cache_path.read_text(encoding="utf-8")) if cache_path.exists() else {}
    total = len(questions) * len(MODELS)
    print(f"Step 3 - generate ({total} pairs, {len(generated)} already cached)")

    for q in questions:
        for m in MODELS:
            key = f"{q['id']}|{m}"
            if key in generated:
                continue
            try:
                generated[key] = {"id": q["id"], "model_key": m,
                                  **generate_sql(m, schema_ddl, q["question"])}
                print(f"  {key}: {' '.join(generated[key]['sql'].split())[:88]}")
            except Exception as e:  # noqa: BLE001 - keep going, cache protects the rest
                print(f"  {key}: FAILED - {type(e).__name__}: {e}")
            cache_path.write_text(json.dumps(generated, indent=1), encoding="utf-8")
            time.sleep(SLEEP_SECONDS)

    print(f"  {len(generated)}/{total} generations cached")
    (RESULTS / "prompt_example.txt").write_text(
        build_prompt(schema_ddl, questions[0]["question"]), encoding="utf-8")
    return generated


def step4_grade(generated, questions, gold) -> pd.DataFrame:
    print("\nStep 4 - grade against gold result sets")
    qmap = {q["id"]: q for q in questions}
    rows = []
    for g in generated.values():
        q = qmap[g["id"]]
        pred, err = run_query(NORM_DB, g["sql"])
        rows.append({
            "id": g["id"],
            "model": g["model_key"],
            "model_id": g["model"],
            "sql": g["sql"],
            "correct": results_match(gold[g["id"]], pred, ordered=q.get("order_matters", False)),
            "error": err,
            "pred_rows": None if pred is None else len(pred),
            "gold_rows": len(gold[g["id"]]),
            "why_wrong": "",  # filled in by hand: wrong table / missed join / wrong aggregation
        })
    grades = pd.DataFrame(rows).sort_values(["id", "model"])
    grades.to_csv(RESULTS / "correctness.csv", index=False)

    for model, grp in grades.groupby("model"):
        print(f"  {model:7s} {grp['correct'].sum()}/{len(grp)} correct "
              f"({grp['correct'].mean() * 100:.0f}%)  [{grp['model_id'].iloc[0]}]")
    wrong = grades[~grades["correct"]]
    if len(wrong):
        print(f"  {len(wrong)} incorrect - annotate why_wrong in results/correctness.csv:")
        for _, r in wrong.iterrows():
            reason = r["error"] or f"{r['pred_rows']} rows vs {r['gold_rows']} gold"
            print(f"    {r['id']} {r['model']}: {str(reason)[:80]}")
    return grades


def step5_audit(generated) -> pd.DataFrame:
    print("\nStep 5 - automatic security pre-screen")
    audit_path = RESULTS / "security_audit.csv"
    auto = pd.DataFrame([
        {"id": g["id"], "model": g["model_key"], "sql": g["sql"],
         **{f"auto_{k}": v for k, v in prescreen(g["sql"]).items()}}
        for g in generated.values()
    ]).sort_values(["id", "model"])

    if audit_path.exists():  # never clobber the reviewer's manual notes
        manual = pd.read_csv(audit_path)[
            ["id", "model", "reviewer", "reviewer_verdict", "reviewer_notes"]]
        audit = auto.merge(manual, on=["id", "model"], how="left")
    else:
        audit = auto.assign(reviewer="", reviewer_verdict="", reviewer_notes="")
    audit.to_csv(audit_path, index=False)

    flag_cols = [f"auto_{k}" for k in CHECKS]
    for c in flag_cols:
        print(f"  {c}: {int(audit[c].sum())} flagged")
    flagged = audit[audit[flag_cols].any(axis=1)]
    print(f"  {len(flagged)} of {len(audit)} queries auto-flagged; every query still needs"
          " a manual verdict (docs/security_checklist.md)")
    return audit


def main() -> None:
    questions, gold, schema_ddl = load_inputs()
    generated = step3_generate(questions, schema_ddl)
    if not generated:
        print("\nNo generations - check your keys with scripts/check_keys.py")
        sys.exit(1)
    step4_grade(generated, questions, gold)
    step5_audit(generated)
    print("\nDone. Next: fill in why_wrong (correctness.csv) and reviewer_* (security_audit.csv),"
          "\nthen write up sections 2, 3 and 5 of docs/report_template.md.")


if __name__ == "__main__":
    main()
