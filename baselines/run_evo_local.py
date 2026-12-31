"""Run the frozen Evo 1 extraction outside Colab (for example on a Lightning AI Studio GPU).

The notebook's own cell 8 is executed unchanged for the extraction code (windowing, hook on the
final norm, pooling, per-genome cache), so this cannot drift from the notebook. Only the parts tied to
Google Drive and pip are replaced. Revisions, the 2,048-base windows and the cache file naming are the
notebook's, so `baselines/evo_comparison.py --cache-dir <cache>/<revision folder>` reads the output.

  python baselines/run_evo_local.py --mode timing   --cache-dir ./evo_cache
  python baselines/run_evo_local.py --mode full     --cache-dir ./evo_cache --rule-committed

`timing` embeds the three probe genomes (shortest, middle, longest) and prints an estimate.
`full` embeds all 90 genomes (resumable: finished genomes are reused), checks them, saves
evo_embeddings.npy, and prints NO accuracy. Run baselines/evo_comparison.py afterwards.
`full` refuses to start without --rule-committed, a reminder that evo_decision_rule.md should be final first.
If every genome is already cached, no GPU is needed.
"""
import argparse, contextlib, io, json, os, re, sys, tempfile, time
from pathlib import Path

ap = argparse.ArgumentParser()
ap.add_argument('--mode', choices=['timing', 'full'], required=True)
ap.add_argument('--cache-dir', default='./evo_cache')
ap.add_argument('--rule-committed', action='store_true', help='confirm evo_decision_rule.md is final before a full run')
args = ap.parse_args()
if args.mode == 'full' and not args.rule_committed:
    sys.exit('Refusing to start the full run: commit evo_decision_rule.md as final first, then add --rule-committed.')

NB = Path(__file__).resolve().parent.parent / 'PhageCare_host_genus_pilot.ipynb'
cells = json.load(open(NB))['cells']
cache_root = Path(args.cache_dir).resolve()
ns = {'__name__': '__nb__'}
os.chdir(tempfile.mkdtemp())                      # the notebook cells write their outputs to the working directory
quiet = io.StringIO()
with contextlib.redirect_stdout(quiet):           # cells 2, 4, 6: data, folds, features (CPU)
    for i in (2, 4, 6):
        exec(compile(''.join(cells[i]['source']), f'cell{i}', 'exec'), ns)
src8 = ''.join(cells[8]['source'])
assert re.search(r'^RUN_EVO = False', src8, re.M), 'notebook cell 8 changed: check this script'
with contextlib.redirect_stdout(quiet):           # defines extract(), cachefile(), the pinned revisions; RUN_EVO stays False
    exec(compile(src8, 'cell8', 'exec'), ns)
import numpy as np, pandas as pd
ids, dna, meta = ns['ids'], ns['dna'], ns['meta']
MODEL_REV, CODE_REV, EVO_NAME = ns['MODEL_REV'], ns['CODE_REV'], ns['EVO_NAME']
cache = cache_root / 'PhageCare_host_genus' / (MODEL_REV[:12] + '_' + CODE_REV[:10] + '_norm_mean_w2048_v1')
cache.mkdir(parents=True, exist_ok=True)
ns['cache'] = cache                                # the notebook's cachefile()/extract() read this global
missing = [a for a in ids if not ns['cachefile'](a).is_file()]
print(f'Cache folder: {cache}\nGenomes already cached: {len(ids) - len(missing)} of {len(ids)}')

def start_local():
    """The notebook's start_evo() minus Google Drive and pip installs (install the packages first)."""
    import importlib.metadata as md
    try: import torch
    except ImportError: sys.exit('PyTorch is not installed. Run baselines/evo_setup_lightning.sh first.')
    if not torch.cuda.is_available(): sys.exit('PyTorch sees no CUDA device. Use a GPU Studio.')
    dev = torch.cuda.get_device_properties(0)
    print(f'GPU: {dev.name}; {dev.total_memory/2**30:.1f} GiB; torch {torch.__version__}; CUDA {torch.version.cuda}')
    if dev.major < 8: sys.exit('This FlashAttention-2 / BF16 implementation needs an Ampere-or-newer NVIDIA GPU (A10, L4, A100 or newer).')
    from huggingface_hub import HfApi, snapshot_download
    from unittest.mock import patch
    from evo import Evo
    repo = 'togethercomputer/' + EVO_NAME
    assert HfApi().model_info(repo, revision='1.1_fix').sha == MODEL_REV, 'the 1.1_fix revision no longer matches the pinned one'
    paths = snapshot_download(repo, revision=MODEL_REV, allow_patterns=['*.safetensors', '*.index.json', 'config.json'])
    with patch('huggingface_hub.snapshot_download', return_value=paths):
        wrapper = Evo(EVO_NAME, device='cuda:0')
    model = wrapper.model.eval().requires_grad_(False)
    ns['wrapper'], ns['model'] = wrapper, model
    info = dict(gpu=dev.name, vram_gib=round(dev.total_memory / 2**30, 1), torch=torch.__version__, cuda=torch.version.cuda,
                flash_attn=md.version('flash-attn'), model_revision=MODEL_REV, implementation_revision=CODE_REV,
                started=time.strftime('%Y-%m-%d %H:%M:%S UTC', time.gmtime()))
    (cache / 'run_info.json').write_text(json.dumps(info, indent=1))
    print(f'Frozen {repo}@{MODEL_REV}; implementation {CODE_REV}; flash-attn {info["flash_attn"]}')
    return torch

if args.mode == 'timing':
    torch = start_local()
    ordered = meta.sort_values(['genome_length', 'accession']).reset_index(drop=True)
    probes = ordered.iloc[[0, len(ordered) // 2, len(ordered) - 1]]
    bench = []
    for row in probes.itertuples():
        torch.cuda.synchronize(); t = time.perf_counter()
        ns['extract'](row.accession, refresh=True)
        torch.cuda.synchronize()
        bench.append({'accession': row.accession, 'bp': row.genome_length, 'seconds': time.perf_counter() - t})
    timing = pd.DataFrame(bench); print(timing.to_string(index=False))
    spb = timing.seconds.sum() / timing.bp.sum()
    remaining = sum(len(dna[a]) for a in ids if not ns['cachefile'](a).is_file())
    print(f'Estimated full extraction: {spb*meta.genome_length.sum()/60:.1f} minutes; remaining: {spb*remaining/60:.1f} minutes. '
          'Excludes installation and weight download.')
    timing['gpu'] = torch.cuda.get_device_name(0); timing['model_revision'] = MODEL_REV
    timing.to_csv(cache / 'timings.csv', index=False)
else:
    if missing:
        torch = start_local()
        t0 = time.perf_counter()
        for n, acc in enumerate(ids, 1):
            had = ns['cachefile'](acc).is_file()
            ns['extract'](acc)
            if not had: print(f'[{n}/{len(ids)}] {acc} done, {time.perf_counter()-t0:.0f} s elapsed', flush=True)
    def load_cached(acc):                         # same validity check as the notebook's extract(), without needing torch
        v = np.load(ns['cachefile'](acc), allow_pickle=False)
        assert v.shape == (4096,) and np.isfinite(v).all(), f'bad cached vector for {acc}'
        return v
    X = np.stack([load_cached(a) for a in ids])
    assert X.shape == (len(ids), 4096) and np.isfinite(X).all()
    np.save(cache / 'evo_embeddings.npy', X)
    print('All 90 cached embeddings verified.')
    print(f'Saved {cache / "evo_embeddings.npy"} (rows in the notebook\'s accession order).')
    print(f'Next: python baselines/evo_comparison.py --cache-dir "{cache}"')
