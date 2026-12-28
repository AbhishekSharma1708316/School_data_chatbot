# 25 private universities that fit an AI enabled campus

Sheet: `universities/university_scoring.xlsx` (regenerate with `python universities/score.py`).

**The idea:** the best-ranked university is not the best customer. The strongest ones are likely to build in-house.
The fit is highest where a university has engineering students, a ranking it wants to improve, and is easy to serve.

| Feature | Points | Rule and reason |
|---|---|---|
| Headroom | 30 | NIRF university rank 41-100 = 30, unranked = 22, 21-40 = 20, 1-20 = 10 |
| Engineering | 25 | NIRF engineering 31-100 = 25, 1-30 = 18, not listed = 8. Main users of AI exams and interviews |
| Reach | 20 | Gujarat, Haryana, MP, Rajasthan, UP, Odisha (CodingPro already has campuses) = 20; other north = 14; rest = 6 |
| Credibility | 15 | NIRF score / 70 x 15. Ability to fund and sustain a programme |
| Breadth | 10 | Also in NIRF management top 100 = 10, else 4 |
| Incumbent | -15 | A public AI campus partnership already exists (K L University, HCL GUVI) |

Existing CodingPro partners (listed on https://codingpro.online/bca/) are not prospects and are left out.

## Why these five are on top
1. **Manipal University Jaipur (96.1).** Rank 58 overall and 58 in engineering: room to climb, large tech intake, also management ranked, in Rajasthan.
2. **UPES, Dehradun (90.7).** Rank 45, engineering 43, management 36: many programmes that can use AI exams and interviews.
3. **Graphic Era, Dehradun (90.6).** Rank 48, engineering 52, management 52: the same profile.
4. **Banasthali Vidyapith (89.9).** Rank 66 and engineering 71, in Rajasthan; a women's university, so placement support is a clear pitch.
5. **Chitkara, Punjab (89.6).** Rank 78, engineering 89, management 78: the most headroom of the five.

**How robust is this?** Each weight was moved randomly by up to 50% over 2,000 trials. The first three stayed
in the top five every time, Banasthali 81% and Chitkara 77%. Amity (40%) is the closest challenger.

## Data and limits
NIRF 2026 university, engineering and management lists as republished at
https://distanceeducationschool.com/blog/nirf-ranking-list-top-universities/ (a secondary source: check the rows
against https://www.nirfindia.org). K L partnership: https://news.careers360.com/k-l-deemed-university-hcl-guvi-partnership-agentic-ai-campus-agreement-artificial-intelligence-machine-learning
No fee, enrolment or decision-maker data is included. The weights are my judgement, not a fitted model.
"Unranked" means not present in the list used.
