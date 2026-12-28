# Results: hybrid

| Metric | Value |
|---|---|
| accuracy_pct | 76.0 |
| made_up_pct | 16.0 |
| retrieval_hit_pct | 100.0 |
| avg_seconds | 7.26 |
| median_seconds | 7.0 |
| model | qwen2.5:1.5b |
| machine | Windows AMD64, 16 GB RAM |
| peak_memory_mb | 2191 |
| easy_correct | 9/10 |
| hard_correct | 6/10 |
| unanswerable_correct | 4/5 |

## Failures (made-up answers first, then wrong)
- **Q7** (easy): How many credits must a lateral entry student earn for the degree?
  - got: 120 activity points as per the AICTE Activity Point Program for the award of an Engineering degree.
  - expected: 120 credits
  - evidence retrieved: 1
- **Q11** (hard): How much of the attendance shortfall can the Principal condone, and for what kind of reasons?
  - got: The Principal can condone up to 10% of the attendance shortfall for reasons such as illness or accident, a calamity in the family requiring the student to be away from the College, or hospitalization advised by the Doctor.
  - expected: 10%, for reasons such as medical grounds or university level events
  - evidence retrieved: 1
- **Q16** (hard): How many credits is a 12 week online course equivalent to?
  - got: 2 credits (approx. 26-28 hours)
  - expected: 3 credits
  - evidence retrieved: 1
- **Q24** (unanswerable): What is the yearly hostel fee for first year students?
  - got: 14.4 Vertical Progression for regular students who have taken admission to the first year: Normally a student is expected to complete a minimum of 85% of credits by the end of the 7th semester. However, for submission of B.Tech. Major Project in 8th semester, the student should have completed at least 122 credits.
  - expected: Not in document
  - evidence retrieved: 
- **Q14** (hard): What grade point and letter grade does a student scoring 75 marks receive?
  - got: Not found in this document.
  - expected: Grade point 8, letter grade A
  - evidence retrieved: 1
- **Q19** (hard): What attendance and CIE scores must a student have to be given an I grade?
  - got: Not found in this document.
  - expected: Attendance at least 85% and CIE at least 70%
  - evidence retrieved: 1
