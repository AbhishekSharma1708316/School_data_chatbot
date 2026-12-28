# One page note

**Results (hybrid):** 76% accuracy, 16% made up, 100% retrieval hit, 7.3 s average, about 2.2 GB memory.

**Built:** an on-device question answering assistant with page citations, an evaluation harness, a 25 university
fit score and a pitch.

**Tools:** Ollama, Qwen2.5 1.5B, nomic-embed-text, Python, FastAPI, PyMuPDF, NumPy, openpyxl, pytest, GitHub Actions.

**AI tools used, and where:** Claude (Anthropic) rewrote the code and tests, drafted the 25 questions, the
university scoring and these documents. My part: [what you verified, changed and ran].

**Time spent:** [hours, split by part]

**What I changed from my first version:** removed the cloud LLM and LangChain; fixed a similarity threshold (0.6)
likely too strict for that embedding model; the new UI inserts all text safely instead of building HTML

**Week one with you**
1. Day 1-2: index one partner campus's student handbook and collect 50 real student questions.
2. Day 3: add Hindi questions, and try Vani as the voice front end.
3. Day 4: send audit log entries into a review screen (the same need Medhara's lineage addresses in PlantoOS).
4. Day 5: an evaluation gate, so a new document or model ships only if made-up answers stay under an agreed limit.
