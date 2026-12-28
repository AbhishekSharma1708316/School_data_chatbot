# One change: dense retrieval -> hybrid (dense + BM25)

| Metric | Before (dense) | After (hybrid) |
|---|---|---|
| accuracy_pct | 80.0 | 80.0 |
| made_up_pct | 0.0 | 4.0 |
| retrieval_hit_pct | 85.0 | 100.0 |
| avg_seconds | 8.39 | 7.26 |
| median_seconds | 8.59 | 7.0 |
| peak_memory_mb | 2223 | 2191 |
| easy_correct | 8/10 | 10/10 |
| hard_correct | 7/10 | 6/10 |
| unanswerable_correct | 5/5 | 4/5 |

Model: qwen2.5:1.5b. Machine: Windows AMD64, 16 GB RAM.
