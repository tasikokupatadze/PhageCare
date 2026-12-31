# Running Evo 1 on a Lightning AI Studio (no Colab)

Status: written and partly tested on CPU only. Nothing here has run on a GPU yet. Keep the first error if a step fails.

## Before you start
- Review `evo_decision_rule.md` with your mentor. The **timing** run shows no accuracy and is safe to do any time.
  Do the **full** run only after the rule is committed as final.
- Check Lightning's current free tier and GPU list yourself. Reports of the allowance disagree. You need an
  **Ampere-or-newer** GPU (L4, A10, A100 or newer). A T4 will not work.

## Steps
1. Create a Studio, then switch its machine to an L4 or A100. An A100 is the safer choice for memory.
   The weights are about 14 GB in bf16 by my estimate, so an L4's 24 GB should fit but is untested.
2. In the Studio terminal:
   ```bash
   git clone https://github.com/tasikokupatadze/PhageCare.git && cd PhageCare
   bash baselines/evo_setup_lightning.sh
   ```
   The FlashAttention build can take a long time. If PyTorch is not 2.7.x, the script tells you.
3. Timing (embeds the three probe genomes and prints an estimate; the first run also downloads the weights):
   ```bash
   python baselines/run_evo_local.py --mode timing --cache-dir ~/evo_cache
   ```
   Put the printed times and the GPU model in the "Before any GPU time is used" checklist in `evo_decision_rule.md`.
   **Stop the machine when you are not using it**, because credits are spent while it runs.
4. Full run, after mentor review and the final commit of the rule. It is resumable, so after an interruption or
   restart, run the same command again and finished genomes are reused:
   ```bash
   python baselines/run_evo_local.py --mode full --cache-dir ~/evo_cache --rule-committed
   ```
5. The pre-specified comparison (the output folder name is printed at the end of step 4):
   ```bash
   python baselines/evo_comparison.py --cache-dir ~/evo_cache/PhageCare_host_genus/6d7baa448217_6856bba48b_norm_mean_w2048_v1
   ```
6. Bring `evo_comparison_results.csv` and `run_info.json` (GPU, PyTorch and FlashAttention versions) back into the repository.
   The embeddings are about 1.5 MB. Note the GPU model in the deviations log of `evo_decision_rule.md` if it is not an A100.

## What is the same as the notebook
Extraction uses the notebook's own `extract()` code, run unchanged: same model and implementation revisions, 2,048-base windows,
summed final hidden states divided by genome length, same cache file names. Only Google Drive and the pip step are replaced.
