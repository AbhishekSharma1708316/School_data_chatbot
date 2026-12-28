# Results: dense

| Metric | Value |
|---|---|
| accuracy_pct | 80.0 |
| made_up_pct | 20.0 |
| retrieval_hit_pct | 85.0 |
| avg_seconds | 8.39 |
| median_seconds | 8.59 |
| model | qwen2.5:1.5b |
| machine | Windows AMD64, 16 GB RAM |
| peak_memory_mb | 2223 |
| easy_correct | 8/10 |
| hard_correct | 7/10 |
| unanswerable_correct | 5/5 |

## Failures (made-up answers first, then wrong)
- **Q4** (easy): What is the maximum number of credits a student can register for in a main semester?
  - got: 16.
  - expected: 28 credits
  - evidence retrieved: 1
- **Q7** (easy): How many credits must a lateral entry student earn for the degree?
  - got: 75 activity points as per the AICTE Activity Point Program for the award of an Engineering degree.
  - expected: 120 credits
  - evidence retrieved: 1
- **Q11** (hard): How much of the attendance shortfall can the Principal condone, and for what kind of reasons?
  - got: The Principal is authorized to relax the requirement of CIE ≥ 70% if the student is hospitalized or advised long-term rest after discharge from the hospital by the Doctor.
  - expected: 10%, for reasons such as medical grounds or university level events
  - evidence retrieved: 0
- **Q14** (hard): What grade point and letter grade does a student scoring 75 marks receive?
  - got: Answer: The student scoring 75 marks receives a Grade Point of 7.00 and the letter grade of B+.
  - expected: Grade point 8, letter grade A
  - evidence retrieved: 1
- **Q16** (hard): How many credits is a 12 week online course equivalent to?
  - got: 2 credits (approx. 26-28 hours)
  - expected: 3 credits
  - evidence retrieved: 1
