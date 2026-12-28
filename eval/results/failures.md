# Three worst failures (hybrid, the final system)

**Marking rule:** "made up" means the assistant stated, as the answer, something the document does not support.
Automatic keyword scoring was corrected by hand (`manual_*` columns).

| Failure | What happened | Likely cause | What I would fix next |
|---|---|---|---|
| Q7: credits for a lateral entry student | Said "120 activity points". The answer is 120 credits; activity points are a different requirement. It passed automatic scoring. | Credits and activity points appear in similar sentences and the model merged them | Require a quoted sentence and check its unit matches the question |
| Q24: yearly hostel fee (not in the document) | Returned an unrelated paragraph on vertical progression instead of refusing | The passage passed the similarity gate and the model ignored the NOT_FOUND instruction | A second check: does the answer address the question? Refuse if not |
| Q11: attendance condonation | Right limit (10%) with the wrong reasons: illness, family calamity, hospitalisation, instead of medical, sports and cultural events | Two similar rules (condonation and the I grade) were mixed in the context | Split chunks at section headings and re-rank before answering |

**Also seen:** Q16 gave 2 credits for a 12 week course (correct: 3). Q14 and Q19 refused although the
evidence was retrieved.
