# One change: dense retrieval -> hybrid (dense + BM25)

| Metric | Before (dense) | After (hybrid) |
|---|---|---|
| accuracy_pct | 80.0 | 76.0 |
| made_up_pct | 20.0 | 16.0 |
| retrieval_hit_pct | 85.0 | 100.0 |
| avg_seconds | 8.39 | 7.26 |
| median_seconds | 8.59 | 7.0 |
| peak_memory_mb | 2223 | 2191 |
| easy_correct | 8/10 | 9/10 |
| hard_correct | 7/10 | 6/10 |
| unanswerable_correct | 5/5 | 4/5 |

Model: qwen2.5:1.5b. Machine: Windows AMD64, 16 GB RAM.

**Reading it:** hybrid search retrieved the right passage every time, but end-to-end accuracy fell by one
question while made-up answers dropped by one. With 25 questions that is too small to call either a real
difference. The bottleneck is now the 1.5B model reading the passage, not retrieval.
