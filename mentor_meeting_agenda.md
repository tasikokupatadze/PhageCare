# Mentor meeting agenda: PhageCare host-genus pilot

**Date and time:** `[ ]`  **Slot length:** `[ ]` (minutes below are a suggestion, scale them to fit)

**Please read beforehand:** `PhageCare_Pilot_Report_2.pdf` (9 pages) and `evo_decision_rule.md` (about 2 pages).

## What I want out of this meeting

1. Agreement on what the project can claim, so I write it up correctly.
2. A yes or no on the Evo decision rule, so I can commit it as final before any Evo result exists.
3. A decision on whether and how to spend GPU time.

## 1. Where the pilot stands (5 min)

- Question: does accuracy hold when closely related phages are kept out of training? The Evo 1 vs
  6-mer comparison is still open because the Evo arm has not been run.
- 6-mer accuracy fell from 100.0% (90/90) on a random split to 91.1% (82/90) on a grouped split, a drop of 8.9 points.
- All eight grouped errors come from 2 of the 24 similarity groups, so the 90 genomes are not 90 independent test cases.

## 2. Findings I want to check with you (10 min)

- **The −8.9 is the mild end of a curve.** The 6-mer's median accuracy is 75.6% when groups are
  linked at 50% similarity and 61.1% at 10%. On *Arthrobacter* vs *Microbacterium* alone it falls to chance.
- **A lookup that copies the nearest relative scores 100% on the random split** and a median 97.2%
  on the 70% grouped split, so the random score alone does not show the 6-mer learned more than relatedness.
- **GC content separates only *Lactococcus*** (about 62–64% overall), so the three-class score is flattered by one easy class.
- **Uncertainty is large.** With whole groups as the unit, the original drop has a 95% interval of 0 to 24 points.
- Is this reading fair, and what am I missing?

## 3. Decisions I need from you (20 min)

1. **Scope.** Is evaluation sensitivity a defensible scope for a student research report?
2. **Claims.** What can I claim from the archived results, and what documentation is missing?
3. **Headline.** Which grouping threshold should lead (70% is my original choice), and should the
   headline be the three-class score or the harder two-class problem? Should I also hold out whole phage genera?
4. **Evo decision rule.** Is a single primary comparison (Evo minus 6-mer, 70% grouping, group-level
   interval) acceptable? The most likely outcome is "no resolvable difference" because the intervals are about 20 points wide.
5. **GPU time.** After the timing cell on three genomes gives an estimate, how much am I allowed to spend?
   My plan is to rent a Colab session, not buy hardware. Budget: `[ ]`
6. **Supervision and review.** What requirements apply before any further biological work?
7. **Educational component.** Would the non-biological photo-album demonstration of data dependence work as a separate piece?

## 4. What I will do next if you agree (5 min)

- Finalise and commit the decision rule.
- Run the Evo timing cell, then the full run if the estimate fits the budget.
- Report the pilot as an evaluation-sensitivity example until Evo has been compared.
- Later: check whether these genomes overlap Evo's pretraining data, and widen the panel (more host genera, hosts with similar GC).

## What I am not claiming

- No host range, infectivity or therapeutic claim. A recorded isolation host is not a host range.
- No result about Evo yet.
- No statistically established effect size. The intervals are rough (24 groups).

## Notes and decisions from the meeting

- `[ ]`
- `[ ]`
- `[ ]`

**Agreed actions and dates:** `[ ]`
