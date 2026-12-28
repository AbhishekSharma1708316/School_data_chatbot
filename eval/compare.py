"""Before/after table from the two evaluation sheets:  python -m eval.compare"""
import csv
from pathlib import Path

from eval.run_eval import write_report

RESULTS = Path(__file__).parent / "results"


def summary(mode):
    with open(RESULTS / f"sheet_{mode}.csv", newline="", encoding="utf-8-sig") as f:
        rows = list(csv.DictReader(f))
    return write_report(mode, rows, {k: rows[0][k] for k in ("model", "machine", "peak_memory_mb")})


def main():
    before, after = summary("dense"), summary("hybrid")
    lines = ["# One change: dense retrieval -> hybrid (dense + BM25)", "",
             "| Metric | Before (dense) | After (hybrid) |", "|---|---|---|"]
    lines += [f"| {k} | {before[k]} | {after[k]} |" for k in before if k not in ("model", "machine")]
    lines += ["", f"Model: {after['model']}. Machine: {after['machine']}."]
    text = "\n".join(lines) + "\n"
    (RESULTS / "before_after.md").write_text(text, encoding="utf-8")
    print(text)


if __name__ == "__main__":
    main()
