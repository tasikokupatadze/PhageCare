# Evo 1 comparison: decision rule (DRAFT)

**Status:** draft for review with my mentor. It is meant to be committed before any Evo
embedding is computed, so the git commit date is the record that the rule was fixed in advance.
Anything marked `[ ]` is still open.

- Mentor reviewed on: `[ ]`
- Changes agreed at review: `[ ]`
- Committed as final before the first Evo run on: `[ ]`

## The question

Does a frozen Evo 1 embedding predict a phage's recorded isolation-host genus better than plain
6-mer counts when whole groups of related phages are held out? Everything here is about
classifying a recorded label, not host range or infectivity.

## What is already fixed

- **Data:** the 90 genomes in the notebook (30 each for *Arthrobacter*, *Lactococcus*, *Microbacterium*).
- **Folds:** the notebook's saved folds, plus the ten random and ten grouped assignments at 70%,
  50% and 10% that `baselines/group_report.py` builds with fixed seeds.
- **Classifier:** training-fold standardization, then L2 logistic regression with C = 1. No tuning,
  for any method.
- **Evo:** the 8k base model, corrected 1.1 weights and the implementation revision pinned in the
  notebook (cell 4). 2,048-base windows, summed final hidden states divided by genome length.
- **Comparators:** the 6-mer (the comparison), the nearest-relative lookup (a reference for
  "is this more than relatedness?"), GC only (a floor) and the training majority.
- **Analysis:** `baselines/evo_comparison.py`. It was written before any Evo result existed and
  tested with the 6-mer standing in for Evo (all differences exactly 0).

## The one primary comparison

> **Evo minus 6-mer, grouped accuracy over all 90 genomes, 70% grouping, ten assignments.**
> The interval is a 95% percentile interval from resampling whole similarity groups
> (10,000 draws, fixed seed), as in `baselines/group_report.py`.

Why this one: 70% is the threshold the pilot was designed around, so the answer addresses the
question as originally asked. I am choosing a single primary comparison so that I cannot pick the
most favourable of several afterwards.

## How I will read the outcome

| Outcome | Rule | What I will write |
|---|---|---|
| Evo better | the interval lies entirely above 0 | "Evo embeddings scored X points higher than 6-mers on this panel (95% interval a to b, 24 groups)." |
| Evo worse | the interval lies entirely below 0 | the same sentence with "lower". |
| No resolvable difference | the interval includes 0 | "I could not resolve a difference between Evo and 6-mers on this panel (difference d, 95% interval a to b, 24 groups)." This is not a tie claim. |

I will not call the result a tie, a win or a loss from the point estimate alone.

## Reference results (reported, but they do not change the outcome)

- Evo minus the nearest-relative lookup. If its interval includes 0, I will say Evo has not been
  shown to carry information beyond relatedness. If Evo beats the 6-mer but not the lookup, I will say so.
- The same comparison at 50% and 10% grouping, and on the 60 *Arthrobacter* and *Microbacterium*
  genomes only.
- Evo's drop from random to grouped, with its interval.
- The notebook's original split. The notebook says 82/90 would tie the 6-mer. One genome is
  1.1 points, far smaller than the interval, so this is exploratory.
- Macro-F1 and per-group errors, using the existing scripts.

If the picture at 50% and 10% points the opposite way from the primary result, I will report that
too and not rely on the primary result alone.

## What this panel can and cannot resolve

The existing group-level intervals for the 6-mer minus the lookup are about 18 to 22 points wide.
If the Evo minus 6-mer interval is about as wide, Evo would need to differ from the 6-mer by
roughly 10 points or more for the interval to exclude 0. So the most likely honest outcome is
"no resolvable difference". That is an acceptable result, and I will not widen the analysis to avoid it.

## What will not count

- Any gain on the random split. A lookup already scores 100% there.
- A difference smaller than its interval.
- Choosing a threshold, metric or subset after seeing Evo results.
- A better score from changing the classifier, the windowing or the folds for Evo only.

## If something goes wrong

- All 90 embeddings must complete. If some fail, the run is reported as incomplete and no
  comparison is claimed, except one clearly labelled as exploratory.
- No genome is dropped after results are seen.
- Any deviation from this document is written below with the date and the reason.
  `baselines/evo_comparison.py` is not edited after the first Evo run except to fix a bug, and
  the change is recorded.

### Deviations log

`[none yet]`

## Pretraining overlap

I have not checked whether these 90 sequences or their relatives are in Evo's pretraining data.
Whatever the outcome, "held out" will describe the logistic regression only. If Evo does better,
I will say its advantage may reflect pretraining overlap until that check is done.

## Before any GPU time is used

- Run the timing cell on three genomes first and record the estimate: `[ ]`
- GPU budget agreed with my mentor: `[ ]`
- Rent a Colab GPU session. Do not buy hardware.
