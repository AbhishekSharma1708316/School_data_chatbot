from collections import Counter

from eval.run_eval import load_questions
from eval.scoring import judge, keywords_met, unsupported_numbers
from universities.score import load, rank_all, stability


def test_question_mix_matches_the_brief():
    qs = load_questions()
    assert Counter(q["type"] for q in qs) == {"easy": 10, "hard": 10, "unanswerable": 5}
    for q in qs:
        if q["type"] != "unanswerable":
            assert q["evidence"] and keywords_met(q["expected_answer"], q["must_include"]), q["id"]


def test_numbers_match_whole_tokens_only():
    assert keywords_met("It is 85%.", "85") and not keywords_met("It is 85%.", "8")
    assert not keywords_met("CGPA 7.5", "5")


def test_invented_number_is_detected_and_page_ref_ignored():
    assert unsupported_numbers("The fee is 90000 (p. 3)", "no fee here", "fee?") == ["90000"]


def test_answering_an_unanswerable_question_counts_as_made_up():
    row = {"type": "unanswerable", "question": "fee?"}
    assert judge(row, {"abstained": False, "answer": "90000", "sources": []})["auto_made_up"] == 1


def test_university_list():
    rows = load()
    assert len(rows) >= 25 and len({u["name"] for u in rows}) == len(rows)
    assert len(rank_all(rows)[:25]) == 25
    assert sum(stability(rows, trials=50).values()) == 500
