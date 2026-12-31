#!/usr/bin/env bash
# Installs what the frozen Evo 1 extraction needs on a GPU machine outside Colab (a Lightning AI Studio, Vast.ai, RunPod, a lab server).
# It mirrors the install steps in the notebook's cell 8 and reads the pinned Evo revision from the notebook.
# Not yet tested on a GPU. If a step fails, keep the first error and the printed versions.
set -euo pipefail
cd "$(dirname "$0")/.."
CODE_REV=$(grep -oP "CODE_REV = '\K[0-9a-f]+" PhageCare_host_genus_pilot.ipynb | head -1)
[ -n "$CODE_REV" ] || { echo "Could not read CODE_REV from the notebook"; exit 1; }

echo "== GPU"; nvidia-smi --query-gpu=name,memory.total,compute_cap --format=csv
python - <<'PY'
import sys, importlib.util
try:
    import torch
except ImportError:
    print("PyTorch is not installed. Install torch 2.7.x for your CUDA version first (https://pytorch.org/), then rerun."); sys.exit(1)
if not torch.cuda.is_available(): print("PyTorch sees no CUDA device. Switch the Studio to a GPU machine."); sys.exit(1)
major, minor = torch.cuda.get_device_capability(0)
print(f"torch {torch.__version__}, CUDA {torch.version.cuda}, compute capability {major}.{minor}")
if major < 8: print("Needs an Ampere-or-newer GPU (A10, L4, A100 or newer). A T4 will not work."); sys.exit(1)
v = tuple(int(x) for x in torch.__version__.split('+')[0].split('.')[:2])
if not ((2, 7) <= v < (2, 8)):
    print("WARNING: Evo's README supports PyTorch >= 2.7.0 and < 2.8 with FlashAttention 2.7.4. "
          "Consider: pip install 'torch>=2.7,<2.8' (large download), then rerun.")
PY

echo "== Python packages (versions used for the pilot)"
pip install numpy==2.4.6 pandas==2.2.3 scikit-learn==1.6.1 scipy==1.16.3 threadpoolctl==3.8.0 packaging

echo "== FlashAttention (compiles if no wheel is found; can take a long time)"
if ! python -c "
import importlib.util, importlib.metadata as md, sys
from packaging.version import Version
ok = importlib.util.find_spec('flash_attn') is not None and Version(md.version('flash-attn')) <= Version('2.7.4.post0')
sys.exit(0 if ok else 1)"; then
  command -v nvcc >/dev/null 2>&1 || echo "WARNING: nvcc (CUDA toolkit) not found. FlashAttention may need to compile and then needs it: use a PyTorch '*-devel' image or install the CUDA toolkit."
  pip install ninja packaging psutil
  # MAX_JOBS sets how many compile jobs run at once (default 2, which is safe but slow). Each job can use several GB of RAM.
  MAX_JOBS="${MAX_JOBS:-2}" pip install --no-build-isolation flash-attn==2.7.3
fi

echo "== Evo implementation pinned at ${CODE_REV}"
pip install "git+https://github.com/evo-design/evo.git@${CODE_REV}"

echo "== Done. Next: python baselines/run_evo_local.py --mode timing --cache-dir ~/evo_cache"
