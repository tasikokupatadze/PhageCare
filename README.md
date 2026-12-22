# PhageCare

Does a DNA language model predict a phage's bacterial host better than plain k-mer counting, and does either method still work on phages that look nothing like the training set?

This is my own early-stage research project. I am a high-school student in Tbilisi, Georgia, and this repository holds the host-genus pilot. Nothing here is peer reviewed.

## The question

> Do DNA language models provide more accurate predictions of bacteriophage host genus than traditional k-mer frequency-based methods, particularly when tested on genetically distinct phages not included in the training dataset? And how does prediction accuracy change compared with a conventional random train-test split?

The input is one phage genome. The answer being predicted is the genus of the bacterium the phage was isolated on. The point of the pilot is the second half of the question: a random split lets near-identical relatives sit on both sides of the train-test line, so I wanted to see how much of the accuracy survives when they can't.

An earlier notebook (`PhageCare_ecoli_pilot.ipynb`) asked a different question, whether phages suppressed growth in individual bacterial isolates. None of its growth-assay scores are used here.

## Status

The pilot is half finished.

- The 6-mer baseline and the majority-class baseline have been run, and the numbers below are measured.
- The frozen Evo 1 arm has not been run. It needs a GPU I don't have in the CPU session, so the head-to-head comparison the title asks about is still open.

## Data

I started from the INPHARED2 metadata export: 37,654 records, of which 1,695 matched one of three exact host species names (*Arthrobacter globiformis*, *Lactococcus lactis*, *Microbacterium foliorum*). From those I kept 90 genomes, 30 per host genus.

The selection rules were fixed before any modeling:

- The host label comes from the Isolation Host field, with a matching Host field and a strain identifier containing a digit.
- The record needs an NCBI complete-genome or complete-sequence title, a sequence length matching the metadata, and unambiguous DNA (A, C, G, T only).
- For each host I took the six most frequent eligible named phage genera, ordered accessions within each genus by a fixed hash, and took turns across the six until 30 unique genomes passed.
- Full uppercase sequences were compared by SHA-256, so exact duplicates are out. Rotations and reverse complements would hash differently and are not caught this way.

`exclusions.csv` records why each of the 1,695 candidates was or wasn't selected. I did not look at model accuracy while choosing records.

A host label says the phage was isolated on that host. It does not describe the phage's full host range.

## How genomes are held out

Pairwise whole-genome similarity was computed locally with BLAST+ 2.16.0 and the original VIRIDIC 1.1 overlap-correction function at commit `d7db803`. Pairs with no hit in either direction score zero.

Linking every pair at 70% similarity or above gives 24 connected groups among the 90 genomes. Linkage is transitive and crosses host labels: if A–B is 75% and B–C is 72%, all three stay together even though A–C is below 70%.

Two splits, three folds each, saved in `folds.csv` and reused by every method:

- **random** — stratified by host genus, 10 test genomes per host per fold.
- **grouped** — whole similarity groups held out together, so no test genome has a training relative at 70% or above.

How different the two really are, measured by each test genome's similarity to its closest training genome:

| Split | Median | Max | Test genomes with a training neighbour ≥70% |
|---|---|---|---|
| random | 91.95% | 99.988% | 77 of 90 |
| grouped | 1.35% | 64.23% | 0 of 90 |

## Methods compared

All three are scored on exactly the same held-out genomes.

1. **6-mer frequencies** — each genome becomes 4,096 normalized 6-mer counts, read from consecutive 2,048-base windows in the deposited orientation. A 6-mer cannot cross a window boundary.
2. **Frozen Evo 1 embeddings** — Evo 1 8k base, corrected 1.1 weights, no fine-tuning. The final normalized hidden states are summed within each window and divided by genome length, giving one 4,096-component vector per genome. Evo restarts its context at the same window boundaries the k-mer method uses. **Not yet run.**
3. **Training majority** — predicts the most common training host, alphabetical tie-break.

The two DNA representations go through the same classifier: training-fold standardization, then L2 logistic regression with C fixed at 1. No hyperparameters are tuned.

## Results so far

Pooled over all held-out genomes:

| Method | Random | Grouped | Change |
|---|---|---|---|
| 6-mer | 90/90 (100%) | 82/90 (91.1%) | −8.9 points |
| Frozen Evo 1 | not run | not run | not run |
| Training majority | 30/90 (33.3%) | 27/90 (30.0%) | −3.3 points |

On the grouped split, all eight 6-mer errors were *Arthrobacter* records (22/30, 73.3%). *Lactococcus* and *Microbacterium* were 30/30 on both splits.

I also repeated the 6-mer comparison on ten further fold assignments, all frozen before any predictions were looked at, to see whether the drop was an artifact of one lucky or unlucky split:

- Random accuracy: median 100%, range 94.4% to 100%.
- Grouped accuracy: median 93.3%, range 80.0% to 96.7%.
- Paired drop: median 5.6 points, range 3.3 to 20.0 points.
- Across the ten repeats there were 81 grouped errors. Sixteen fell in the two similarity groups responsible for the original eight. One group (group 9) produced at least one error in every repeat.

So the direction of the effect is consistent across splits, but its size moves a lot, and the errors concentrate in particular lineages rather than spreading evenly.

## What I can't claim yet

- **Which DNA method wins on distant phages is undetermined.** The target for the Evo arm is 82 correct out of the same 90 genomes; 82 would be a tie.
- **Pretraining overlap is unresolved.** Evo was pretrained on a viral collection in OpenGenome, and I have not checked these 90 sequences or their relatives against that corpus. "Held out" here describes the logistic regression only, not the language model.
- **The panel is small and narrow**: 90 genomes, 24 similarity groups, three host genera, one selected host species per genus. Requiring named phage genera and digit-bearing strain identifiers favors well-annotated lineages.
- Genomic composition can separate these sampled lineages without saying anything about which features actually determine infection.
- A 70% grouping threshold still permits weaker sequence relationships between folds.

## Reproducing it

The notebook is `PhageCare_host_genus_pilot.ipynb`. [Open it in Colab](https://colab.research.google.com/github/tasikokupatadze/PhageCare/blob/main/PhageCare_host_genus_pilot.ipynb).

Cells 1–3 and cell 6 run on CPU in seconds and reproduce every measured number above. The checked sequences, similarity matrix, fold assignments and exclusion list are embedded in the notebook as a base64 ZIP with a SHA-256 check, so there is nothing to download. Outputs are written to `PhageCare_host_genus_outputs/`: `metadata.csv`, `exclusions.csv`, `viridic_percent.csv`, `folds.csv`, `fixed.fna`, `predictions.csv`, `results.csv`, `repeat_heldout.csv`, `repeat_summary.csv`.

Cells 4–5 are the Evo arm and default to off. They need signed-in Colab, an Ampere-or-newer GPU, Google Drive for caching embeddings, flash-attn 2.7.3 and the pinned Evo implementation. Cell 4 times three genomes first and prints an estimate for the full run, so you can decide before committing the GPU time.

Versions used for the measured results: NumPy 2.4.6, pandas 2.2.3, scikit-learn 1.6.1, SciPy 1.16.3.

## Next steps

1. Get the Evo 1 arm running on a suitable GPU and fill in the two missing rows.
2. Check the 90 sequences and their close relatives against the Evo pretraining corpus, so "held out" can mean something stronger.
3. Widen the panel beyond three host genera if the comparison turns out to be worth scaling up.

## Sources

- [INPHARED2 records and metadata definitions](https://phagebank.uk/inphared2/) and [NCBI Nucleotide](https://www.ncbi.nlm.nih.gov/nuccore/). Per-record versioned links are in `metadata.csv`.
- [VIRIDIC method paper](https://doi.org/10.3390/v12111268) and [pinned source](https://github.com/CristinaMoraru/VIRIDIC/tree/d7db8031a27bc6b06ff5cb1245e372caf3794b93).
- [Evo 1 model card and corrected weights](https://huggingface.co/togethercomputer/evo-1-8k-base/tree/1.1_fix), [official implementation](https://github.com/evo-design/evo), [Evo paper](https://doi.org/10.1126/science.ado9336), and [OpenGenome](https://huggingface.co/datasets/LongSafari/open-genome).
