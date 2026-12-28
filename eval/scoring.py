"""Transparent scoring rules, so every mark in the sheet can be re-checked by hand."""
import re


def norm(text: str) -> str:
    return " ".join(text.lower().replace(",", "").split())


def contains(answer: str, term: str) -> bool:
    """Whole-token match, so '8' does not match '85' or '8.5'."""
    return re.search(rf"(?<![\w.]){re.escape(norm(term))}(?!\w|\.\d)", norm(answer)) is not None


def keywords_met(answer: str, must_include: str) -> bool:
    """'a|b;c' means (a or b) and c."""
    groups = [g.split("|") for g in must_include.split(";") if g]
    return bool(groups) and all(any(contains(answer, t) for t in g) for g in groups)


def unsupported_numbers(answer: str, context: str, question: str) -> list[str]:
    """Numbers in the answer that appear neither in the passages nor in the question."""
    cleaned = re.sub(r"\(p\.?\s*\d+\)|\bpage\s+\d+", "", answer, flags=re.I)
    known = set(re.findall(r"\d+(?:\.\d+)?", norm(context + " " + question)))
    return [n for n in re.findall(r"\d+(?:\.\d+)?", norm(cleaned)) if n not in known]


def judge(row: dict, result: dict) -> dict:
    context = " ".join(s["text"] for s in result["sources"])
    answerable = row["type"] != "unanswerable"
    if answerable:
        correct = not result["abstained"] and keywords_met(result["answer"], row["must_include"])
        invented = [] if result["abstained"] else unsupported_numbers(result["answer"], context, row["question"])
        made_up = bool(invented) and not correct
        hit = norm(row["evidence"]) in norm(context)
    else:
        correct = result["abstained"]
        made_up = not result["abstained"]
        hit = ""
    return {"auto_correct": int(correct), "auto_made_up": int(made_up),
            "retrieval_hit": int(hit) if answerable else ""}
