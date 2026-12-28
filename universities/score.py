"""Fit score (0-100) for an AI enabled campus.  python universities/score.py
Data: NIRF 2026 lists as republished at SOURCE (re-check against nirfindia.org)."""
import csv
import random
from pathlib import Path

from openpyxl import Workbook
from openpyxl.styles import Alignment, Font

HERE = Path(__file__).parent
SOURCE = "https://distanceeducationschool.com/blog/nirf-ranking-list-top-universities/"
PARTNERS = "https://codingpro.online/bca/"
NEAR = {"Gujarat", "Haryana", "Madhya Pradesh", "Rajasthan", "Uttar Pradesh", "Odisha"}
NORTH = {"Punjab", "Uttarakhand", "Himachal Pradesh", "Delhi"}
FEATURES = {
    "headroom": (30, "Room to climb and reason to buy. NIRF university rank 41-100 = 30, unranked = 22, 21-40 = 20, 1-20 = 10 (likely to build in-house)."),
    "engineering": (25, "Engineering students use AI exams and interviews most. NIRF engineering 31-100 = 25, 1-30 = 18, not listed = 8."),
    "reach": (20, "Ease of serving. State where CodingPro already has partner campuses = 20, rest of north India = 14, elsewhere = 6."),
    "credibility": (15, "NIRF university score scaled: score / 70 x 15. Unranked = 7."),
    "breadth": (10, "Also in NIRF management top 100 = 10, else 4: more programmes, more users."),
}
INCUMBENT_PENALTY = 15  # a publicly announced AI campus partner is already in place


def features(u: dict) -> dict:
    rank = int(u["nirf_univ_rank_2026"] or 0)
    engg = int(u["nirf_engg_rank_2026"] or 0)
    return {"headroom": 22 if not rank else 10 if rank <= 20 else 20 if rank <= 40 else 30,
            "engineering": 8 if not engg else 18 if engg <= 30 else 25,
            "reach": 20 if u["state"] in NEAR else 14 if u["state"] in NORTH else 6,
            "credibility": round(min(float(u["nirf_univ_score_2026"]) / 70, 1) * 15, 1) if rank else 7,
            "breadth": 10 if u["nirf_mgmt_rank_2026"] else 4}


def total(u, weights):
    f = features(u)
    score = sum(f[k] / FEATURES[k][0] * w for k, w in weights.items()) * 100 / sum(weights.values())
    return score - (INCUMBENT_PENALTY if "campus announced" in u["note"] else 0)


def rank_all(rows, weights=None):
    weights = weights or {k: v[0] for k, v in FEATURES.items()}
    return sorted(rows, key=lambda u: (-total(u, weights), u["name"]))


def stability(rows, trials=2000, seed=1) -> dict:
    """How often each university stays in the top 5 when every weight moves by up to 50%."""
    rng, counts = random.Random(seed), {u["name"]: 0 for u in rows}
    for _ in range(trials):
        weights = {k: v[0] * rng.uniform(0.5, 1.5) for k, v in FEATURES.items()}
        for u in rank_all(rows, weights)[:5]:
            counts[u["name"]] += 1
    return {name: round(100 * c / trials) for name, c in counts.items()}


def load():
    with open(HERE / "input.csv", newline="", encoding="utf-8") as f:
        return list(csv.DictReader(f))


def main():
    rows = load()
    base = {k: v[0] for k, v in FEATURES.items()}
    stable = stability(rows)
    top = rank_all(rows)[:25]
    wb = Workbook()
    ws = wb.active
    ws.title = "Top 25"
    ws.append(["Rank", "University", "State", "Fit score", *[f"{k} /{v[0]}" for k, v in FEATURES.items()],
               "In top 5 (% of weight trials)", "NIRF univ rank", "NIRF engg rank", "NIRF mgmt rank", "Note"])
    for i, u in enumerate(top, 1):
        f = features(u)
        ws.append([i, u["name"], u["state"], round(total(u, base), 1), *[f[k] for k in FEATURES], stable[u["name"]],
                   u["nirf_univ_rank_2026"], u["nirf_engg_rank_2026"], u["nirf_mgmt_rank_2026"], u["note"]])
        print(f"{i:>2} {total(u, base):5.1f} {stable[u['name']]:>3}% {u['name']}")
    how = wb.create_sheet("Method")
    for name, (points, text) in FEATURES.items():
        how.append([name, points, text])
    how.append(["penalty", -INCUMBENT_PENALTY, "Publicly announced AI campus partner already in place."])
    how.append(["excluded", "", f"Existing CodingPro partner campuses ({PARTNERS}) and health-science-led universities."])
    how.append(["source", "", SOURCE])
    how.append(["limits", "", "No fees, enrolment or decision-maker data. Verify NIRF figures on nirfindia.org."])
    for sheet, widths in ((ws, {"B": 52, "C": 18}), (how, {"A": 14, "C": 120})):
        for col, width in widths.items():
            sheet.column_dimensions[col].width = width
        for cell in sheet[1]:
            cell.font = Font(bold=True)
        for row in sheet.iter_rows():
            for cell in row:
                cell.alignment = Alignment(vertical="top", wrap_text=True)
    ws.freeze_panes = "C2"
    wb.save(HERE / "university_scoring.xlsx")


if __name__ == "__main__":
    main()
