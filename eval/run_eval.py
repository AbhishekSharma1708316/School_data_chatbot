"""Run the 25 questions.  python -m eval.run_eval --retrieval dense|hybrid
--check only verifies that each evidence phrase really is in your copy of the PDF."""
import argparse
import csv
import os
import platform
import statistics
import threading
import time
from pathlib import Path

import psutil

from app import config
from app.ingest import extract_pages
from app.llm import Ollama
from app.rag import Assistant
from eval.scoring import judge, norm

HERE = Path(__file__).parent


def load_questions():
    with open(HERE / "questions.csv", newline="", encoding="utf-8") as f:
        return list(csv.DictReader(f))


def memory_mb() -> float:
    """Resident memory of this program plus every Ollama process."""
    total = psutil.Process().memory_info().rss
    for p in psutil.process_iter(["name", "memory_info", "pid"]):
        name = (p.info["name"] or "").lower()
        if p.info["pid"] != os.getpid() and ("ollama" in name or "llama" in name) and p.info["memory_info"]:
            total += p.info["memory_info"].rss
    return total / 1024 ** 2


class PeakMemory(threading.Thread):
    def __init__(self):
        super().__init__(daemon=True)
        self.peak, self.done = 0.0, threading.Event()

    def run(self):
        while not self.done.is_set():
            self.peak = max(self.peak, memory_mb())
            time.sleep(0.5)


def check(questions) -> int:
    pages = [norm(p) for p in extract_pages(config.PDF_PATH)]
    bad = 0
    for q in questions:
        if q["type"] == "unanswerable":
            continue
        found = [i for i, p in enumerate(pages, 1) if norm(q["evidence"]) in p]
        bad += not found
        print(f"{q['id']:>3} {'PDF page(s) ' + str(found) if found else 'EVIDENCE NOT FOUND: ' + q['evidence']}")
    print(f"{bad} problem(s). Also search the PDF by hand to confirm the unanswerable questions are absent.")
    return bad


def write_report(mode: str, rows: list[dict], extra: dict) -> dict:
    """Manual verdicts (manual_correct / manual_made_up = 0 or 1) override the automatic ones."""
    def final(r, key):
        manual = str(r.get(f"manual_{key}", "")).strip()
        return int(manual if manual else r[f"auto_{key}"])

    hits = [int(r["retrieval_hit"]) for r in rows if str(r["retrieval_hit"]) != ""]
    summary = {"accuracy_pct": round(100 * sum(final(r, "correct") for r in rows) / len(rows), 1),
               "made_up_pct": round(100 * sum(final(r, "made_up") for r in rows) / len(rows), 1),
               "retrieval_hit_pct": round(100 * sum(hits) / max(len(hits), 1), 1),
               "avg_seconds": round(statistics.mean(float(r["seconds"]) for r in rows), 2),
               "median_seconds": round(statistics.median(float(r["seconds"]) for r in rows), 2), **extra}
    for t in ("easy", "hard", "unanswerable"):
        group = [r for r in rows if r["type"] == t]
        summary[f"{t}_correct"] = f"{sum(final(r, 'correct') for r in group)}/{len(group)}"
    lines = [f"# Results: {mode}", "", "| Metric | Value |", "|---|---|"]
    lines += [f"| {k} | {v} |" for k, v in summary.items()]
    lines += ["", "## Failures (made-up answers first, then wrong)"]
    failed = sorted((r for r in rows if not final(r, "correct")),
                    key=lambda r: (-final(r, "made_up"), r["type"] != "easy"))
    lines += [f"- **Q{r['id']}** ({r['type']}): {r['question']}\n  - got: {r['answer']}\n"
              f"  - expected: {r['expected_answer']}\n  - evidence retrieved: {r['retrieval_hit']}" for r in failed]
    (HERE / "results" / f"report_{mode}.md").write_text("\n".join(lines) + "\n", encoding="utf-8")
    return summary


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("--retrieval", choices=["dense", "hybrid"], default=config.RETRIEVAL)
    ap.add_argument("--check", action="store_true")
    ap.add_argument("--rescore", action="store_true", help="rebuild the report after manual review")
    args = ap.parse_args()
    questions = load_questions()
    if args.check:
        raise SystemExit(check(questions) and 1)
    out = HERE / "results"
    out.mkdir(exist_ok=True)
    sheet = out / f"sheet_{args.retrieval}.csv"
    extra = {"model": config.LLM_MODEL, "machine": f"{platform.system()} {platform.machine()}, "
             f"{psutil.virtual_memory().total / 1024 ** 3:.0f} GB RAM"}
    if args.rescore:
        with open(sheet, newline="", encoding="utf-8-sig") as f:
            rows = list(csv.DictReader(f))
        extra = {k: rows[0][k] for k in ("model", "machine", "peak_memory_mb")}
        print(write_report(args.retrieval, rows, extra))
        return
    assistant = Assistant(Ollama(), retrieval=args.retrieval)
    assistant.ask("What is the B.Tech program?")  # warm-up, not timed
    sampler = PeakMemory()
    sampler.start()
    rows = []
    for q in questions:
        result = assistant.ask(q["question"])
        rows.append({**q, "answer": result["answer"], "pages_used": " ".join(str(s["page"]) for s in result["sources"]),
                     "seconds": result["seconds"], **judge(q, result), "manual_correct": "", "manual_made_up": ""})
        print(f"Q{q['id']:>2} {'ok ' if rows[-1]['auto_correct'] else 'BAD'} {result['seconds']:>6}s {result['answer'][:80]}")
    sampler.done.set()
    sampler.join()
    extra["peak_memory_mb"] = round(sampler.peak)
    for r in rows:
        r.update(extra)
    with open(sheet, "w", newline="", encoding="utf-8-sig") as f:
        w = csv.DictWriter(f, fieldnames=list(rows[0]))
        w.writeheader()
        w.writerows(rows)
    print(write_report(args.retrieval, rows, extra))


if __name__ == "__main__":
    main()
