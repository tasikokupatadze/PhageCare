# Running Evo 1 on Vast.ai

Status: written from Vast.ai's documentation and tested on CPU only. Nothing here has run on a GPU yet. Check each
detail on Vast.ai's own pages, because prices, filters and menus change. If a step fails, keep the first error message.

Vast.ai is a marketplace where third parties rent out machines. You pay by the hour for the time an instance exists.

## Before you start
- **Decision rule.** Review `evo_decision_rule.md` with your mentor. The **timing** run shows no accuracy and is safe to do
  any time. Do the **full** run only after the rule is committed as final.
- **Account and payment.** Providers like this usually need an adult account holder, so a parent's or your mentor's
  institution's account may be needed. Vast.ai's billing page lists card payment and crypto. Whether a Georgian-issued card works
  is something I could not check, so test it with the smallest deposit (reported as about $5).
- **Third-party machines.** The machine belongs to a stranger. Do not log in to personal accounts there, and do not put passwords,
  GitHub tokens or API keys on it. That is fine for this project because the repository and the genomes are public.

## 1. Add credit and an SSH key
1. Sign up, then add a small amount of credit on the billing page. Instances stop automatically if the balance reaches zero.
2. Optional: upload an SSH public key on the Keys page **before** creating the instance. Keys are applied when the instance is created.
   You can skip this and use the Jupyter terminal in your browser instead.

## 2. Choose the machine (use the search filters)
| Setting | Choose | Why |
|---|---|---|
| GPUs | 1 | One GPU is enough. |
| GPU model | Ampere or newer: A100, L40S, A6000, A5000, RTX 3090, RTX 4090, A10, L4 | FlashAttention-2 needs Ampere or newer. **Avoid** T4, V100, P100 and older. |
| GPU memory | 24 GB or more | The weights are about 14 GB in bf16 by my estimate. An A100 is the safest choice. |
| Disk | 100 GB | **The disk size cannot be changed after the instance is created.** The weights, build files and caches need a lot of space. |
| CPU cores and RAM | 8+ cores, 32 GB+ RAM | The FlashAttention build and loading the weights both need memory. |
| Download speed | the faster the better (at least a few hundred Mbit/s) | You download about 14 GB of weights. |
| Reliability | 0.95 or higher | Higher scores mean fewer interruptions. |
| Rental type | **On-demand**, not interruptible | Interruptible instances are cheaper but can be stopped when someone outbids you. |
| CUDA version | note the host's CUDA version | It must support the image you choose in step 3. |

Sort by price after filtering. A cheap consumer card such as an RTX 3090 or 4090 is a reasonable choice if its memory is 24 GB or more.

## 3. Choose the image
FlashAttention may have to compile, and that needs the CUDA toolkit (`nvcc`). Use a PyTorch image with a **`-devel`** tag and
PyTorch **2.7.x**. For example (check that the tag exists and matches your host's CUDA version):

```
pytorch/pytorch:2.7.0-cuda12.6-cudnn9-devel
```

On Vast.ai, pick the PyTorch template, then edit the image and config to use this image, with Jupyter or SSH as the launch mode. Set the disk to 100 GB.

## 4. Rent it and open a terminal
Wait until the instance says running. Open the Jupyter terminal (or use the SSH command shown on the instance card).
From here **the clock is running**, so keep the next steps moving.

## 5. Install
```bash
git clone https://github.com/tasikokupatadze/PhageCare.git && cd PhageCare
```
```bash
MAX_JOBS=4 bash baselines/evo_setup_lightning.sh
```
- `MAX_JOBS` is how many compile jobs run at once. 4 suits about 32 GB of RAM. If the build is killed, rerun with a smaller number.
- The script checks the GPU and the PyTorch version, warns if `nvcc` is missing, then installs the pinned packages, FlashAttention and Evo.
- The FlashAttention build can take a long time, and the meter keeps running.

## 6. Timing run (safe any time)
```bash
python baselines/run_evo_local.py --mode timing --cache-dir ~/evo_cache
```
The first run downloads the weights. It then times three genomes and prints an estimate. Copy the numbers and the GPU model into the
"Before any GPU time is used" checklist in `evo_decision_rule.md`.

**Do not leave the instance idle.** Two choices:
- **Stop it.** GPU billing pauses, but **storage keeps billing until you destroy it** (Vast.ai's docs say so). This keeps the
  weights and the compiled FlashAttention for a quick restart. Check the storage price on the instance card first.
- **Destroy it.** All charges stop, but the disk is deleted, so next time you repeat the install and the download. Copy out
  `timings.csv` and `run_info.json` first (step 8).

## 7. Full run and comparison (after the rule is committed as final)
```bash
python baselines/run_evo_local.py --mode full --cache-dir ~/evo_cache --rule-committed
```
It is resumable: run the same command again after an interruption and finished genomes are reused. Then:
```bash
python baselines/evo_comparison.py --cache-dir ~/evo_cache/PhageCare_host_genus/6d7baa448217_6856bba48b_norm_mean_w2048_v1
```

## 8. Copy results out, then destroy the instance
Download these from `~/evo_cache/PhageCare_host_genus/6d7baa448217_6856bba48b_norm_mean_w2048_v1/` and from `PhageCare/baselines/`
(Jupyter's file browser, or `scp` with the port and address on the instance card):
`evo_embeddings.npy` (about 1.5 MB), `timings.csv`, `run_info.json`, and `evo_comparison_results.csv`.
Commit them from your own computer, not from the rented machine. Then **destroy** the instance so nothing keeps billing.
If the GPU was not an A100, note its model in the deviations log of `evo_decision_rule.md`.

## If something goes wrong
- **"Needs an Ampere-or-newer GPU":** you rented an older card. Destroy the instance and rent another.
- **FlashAttention build killed or out of memory:** rerun with a smaller `MAX_JOBS`, or rent a machine with more RAM.
- **`nvcc` not found:** the image is not a `-devel` image. Destroy the instance and choose one.
- **PyTorch version warning:** install `torch>=2.7,<2.8`, then rerun the setup. Or choose an image that already has it.
- **Out of GPU memory:** rent an A100.
- **Out of disk:** the size cannot be changed, so rent a new instance with a bigger disk.
- **Slow weight download:** destroy it and pick a host with faster internet.

## Sources
- [Vast.ai quickstart](https://docs.vast.ai/guides/get-started/quickstart)
- [Vast.ai billing](https://docs.vast.ai/guides/reference/billing)
- [Vast.ai pricing](https://docs.vast.ai/guides/instances/pricing)
- [Vast.ai managing instances](https://docs.vast.ai/guides/instances/manage-instances)
