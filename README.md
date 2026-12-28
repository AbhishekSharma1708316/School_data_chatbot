# DocuMind: a document assistant that never leaves your laptop

Ask questions about a university regulations document. A 1.5 billion parameter model running on your own
machine answers, shows the exact page with the passage highlighted, and says "Not found" when the document
does not contain the answer. No API key, no cloud model.

**Document:** [B.Tech AI & Data Science Regulations, Nitte (Deemed to be University)](https://nitte.edu.in/nmamit/department-AI&DS.php) (public, 412 pages, included as `data/document.pdf`)

## Run it (about 10 minutes, mostly model download)
Needs Python 3.10+, about 4 GB free RAM and [Ollama](https://ollama.com/download).

```bash
git clone https://github.com/AbhishekSharma1708316/documind-ondevice.git && cd documind-ondevice
python -m venv .venv && source .venv/bin/activate      # Windows: .venv\Scripts\activate
pip install -r requirements.txt
ollama pull qwen2.5:1.5b          # about 1 GB
ollama pull nomic-embed-text      # about 275 MB
python get_document.py            # checks the included PDF
uvicorn app.server:app            # open http://127.0.0.1:8000
```
After setup you can turn Wi-Fi off; it still works.

## Results (25 questions, 16 GB Windows laptop)
| | Dense | Hybrid |
|---|---|---|
| Accuracy | 80% | 76% |
| Made up | 20% | 16% |
| Retrieval hit | 85% | 100% |
| Average time | 8.4 s | 7.3 s |

Details: [before and after](eval/results/before_after.md), [worst failures](eval/results/failures.md).

## How it works
`PDF -> chunks (never crossing a page) -> local embeddings -> dense + BM25 retrieval -> similarity gate -> Qwen2.5 1.5B -> answer + page`

| Choice | Why |
|---|---|
| Qwen2.5 1.5B via Ollama | Under 4B parameters, Apache 2.0, runs on a CPU laptop |
| One page per chunk | A citation is always one exact page |
| Hybrid retrieval | Regulations are full of exact terms (CIE, MOOCs, grade "I") that embeddings can miss |
| Two refusal layers | Weak matches never reach the model; the prompt also demands NOT_FOUND |
| NumPy index | A single document needs no vector database, so there is less to install |

## Safeguards for institutional data
- Starts only if the model server address is local.
- Binds to 127.0.0.1 and the page's security policy blocks outside requests.
- Every question is written to a local audit log (`data/audit.jsonl`) with the pages used.

## Measure it
```bash
python -m eval.run_eval --check            # evidence phrases exist in your PDF
python -m eval.run_eval --retrieval dense  # before
python -m eval.run_eval --retrieval hybrid # after
python -m eval.compare                     # eval/results/before_after.md
```
Outputs: `eval/results/sheet_*.csv` (all 25 questions, answers, scores, time) and `report_*.md` (failures).

**Scoring rules.** Correct = all required facts present, or a refusal for the 5 unanswerable questions.
Made up = an answer to an unanswerable question, or a wrong answer containing a number that is not in the
retrieved passages. Automatic scoring is keyword based, so read every answer, set `manual_correct` /
`manual_made_up` (0 or 1) where you disagree, then run `python -m eval.run_eval --retrieval hybrid --rescore`
(same for dense) and `python -m eval.compare`. Memory = this app plus Ollama processes, sampled every 0.5 s.

## University scoring
`python universities/score.py` writes `universities/university_scoring.xlsx`. Method: [docs/UNIVERSITY_SCORING.md](docs/UNIVERSITY_SCORING.md).

## Tests
`python -m pytest -q` (20 tests, no Ollama needed; also run by GitHub Actions).

## Limits
Text PDFs only (no OCR). Tables are read as text, so questions on the semester tables are harder.
One document at a time. English only.
