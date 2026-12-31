# Lab validation protocol (DRAFT for mentor and lab review)

**Status:** an outline of the design and analysis, not a bench SOP. Media, incubation, plating and
safety details are for the supervising lab to specify. Nothing starts without written approval.
Mentor: `________`  Lab and site: `________`  Prepared: 31 December 2026

## 1. Question

Does the recorded isolation host match measured host range for these phages? Among phages where a
model's predicted genus differs from the recorded isolation genus, what share really infect at least
one strain of the predicted genus, compared with the nearest-relative lookup and with chance?

Why not "what share of predictions are confirmed"? For a phage that grew on its isolation host, a
correct prediction is confirmed automatically, so the share would only repeat the pilot's accuracy.
Only predictions that differ from the label are new associations.

## 2. Design

- **Phages:** about 24 from 8 similarity lineages, 3 per lineage, subject to availability (substitute
  lineages keep at least 3 per host). Lineages are the independent units, so more lineages beat more phages.
  - *Arthrobacter* records: group 8 *Bridgettevirus*, group 9 *Coralvirus*, group 23 *Nanditavirus* (the lineages the 6-mer
    gets wrong) and group 15 *Yangvirus*.
  - *Microbacterium* records: group 10 *Krampusvirus*, group 14 *Quhwahvirus*, group 16 *Squashvirus*, group 18 *Paopuvirus*.
- **Hosts:** *Arthrobacter globiformis* and *Microbacterium foliorum*, with at least one extra strain
  of each genus if available (the criterion is "at least one strain of the genus"). *Lactococcus lactis*
  only if the lab can culture it. Without it the study covers the harder two-class problem.
- **Replicates:** 3 independent runs. Roughly 24 phages × 4 strains × 3 = about 290 spot series.

## 3. Assay and scoring (proposal for the lab to confirm)

- Spot titration: serial dilutions of each phage on a lawn of each strain, with a known-positive phage
  and a buffer-only spot on every plate.
- **Infection** = individual plaques at some dilution. **Inconclusive** = clearing at high titre
  without plaques (for example lysis from without). **No infection** = no effect.
- Inconclusive results are repeated, and counted separately, never as infection.

## 4. Blinding and records

- Predictions (6-mer, nearest relative and, once run, Evo) are committed to the repository before testing.
  The person scoring plates does not see them.
- Scoring rules and the analysis below are fixed before the first plate is read. Deviations are logged with a date.

## 5. Outcomes and analysis

- **P1:** share of phages that infect a strain outside their recorded isolation genus (label noise), by phage and by lineage.
- **P2:** among phages whose predicted genus differs from the recorded genus, the share confirmed by infection, for each
  method, the nearest-relative lookup and chance.
- Report counts first, then exact 95% intervals, with whole lineages as the unit as in the pilot.
  The number of disagreeing predictions may be too small for any interval, and then I report counts only.

## 6. What it can and cannot show

- It can show whether labels understate host range and whether the model's "errors" are real cross-genus infections.
- It cannot rank Evo against k-mers: with about 24 phages the intervals are far too wide.
- It supports no therapeutic or clinical claim.

## 7. Before starting

- [ ] Supervising mentor and bench supervisor named
- [ ] Institutional and biosafety approval in writing
- [ ] Phages and host strains confirmed in hand, with source and permission to use
- [ ] Hours per week and costs agreed
- [ ] Authorship and data ownership agreed

## 8. Timeline (suggested)

Weeks 0–2 approvals and protocol; weeks 2–4 feasibility run on about 5 phages; weeks 4–10 main panel;
weeks 10–12 analysis and write-up. Optional extension if the lab has sequencing: newly isolated phages with the
isolation host kept sealed until predictions are committed.
