"""Pre-specified Evo 1 comparison for the PhageCare host-genus pilot (CPU only).

Written BEFORE any Evo result exists, so the analysis is fixed in advance (see
evo_decision_rule.md). It takes the Evo embeddings, pushes them through the same pipeline as the
6-mer (training-fold standardization + L2 logistic regression, C=1, no tuning), on the same folds,
and reports group-level 95% intervals for the differences the decision rule names.

  python baselines/evo_comparison.py --embeddings evo_embeddings.npy      # (90, 4096), rows in the notebook's accession order
  python baselines/evo_comparison.py --cache-dir /path/to/<cache>          # the notebook's per-genome <sequence_sha256>.npy files
  python baselines/evo_comparison.py --selftest                            # uses 6-mer features as a stand-in for Evo: every difference must be exactly 0
"""
import argparse, json, os, tempfile
from pathlib import Path
ap = argparse.ArgumentParser()
ap.add_argument('--embeddings'); ap.add_argument('--cache-dir'); ap.add_argument('--selftest', action='store_true'); ap.add_argument('--out-dir')
args = ap.parse_args()
NB = Path(__file__).resolve().parent.parent / 'PhageCare_host_genus_pilot.ipynb'
out_dir = Path(args.out_dir).resolve() if args.out_dir else Path(__file__).resolve().parent
cells = json.load(open(NB))['cells']
ns = {'__name__': '__nb__'}
os.chdir(tempfile.mkdtemp())
for i in (2, 4, 6, 10, 12):
    exec(compile(''.join(cells[i]['source']), f'cell{i}', 'exec'), ns)
import numpy as np, pandas as pd
from scipy.sparse.csgraph import connected_components
from sklearn.model_selection import StratifiedGroupKFold
from sklearn.pipeline import make_pipeline
from sklearn.preprocessing import StandardScaler
from sklearn.linear_model import LogisticRegression
from threadpoolctl import threadpool_limits
ids, labels, sim, X6, meta = ns['ids'], ns['labels'], ns['sim'], ns['X6'], ns['meta']
N = len(ids); hosts = sorted(set(labels)); hi = labels != 'Lactococcus'

if args.selftest: X_evo = X6.copy()
elif args.embeddings: X_evo = np.load(args.embeddings)
elif args.cache_dir:
    sha = meta.set_index('accession').loc[ids, 'sequence_sha256'].to_numpy()
    X_evo = np.stack([np.load(Path(args.cache_dir) / f'{h}.npy') for h in sha])
else: ap.error('give --embeddings, --cache-dir or --selftest')
assert X_evo.shape == (N, 4096) and np.isfinite(X_evo).all(), 'expected 90 finite 4096-component vectors'

def clf(): return make_pipeline(StandardScaler(), LogisticRegression(C=1, solver='lbfgs', max_iter=2000))
def correct(fold, method):
    pred = np.empty(N, dtype=object)
    for k in np.unique(fold):
        tr, te = np.flatnonzero(fold != k), np.flatnonzero(fold == k)
        if method == 'Nearest relative':
            cls, cnt = np.unique(labels[tr], return_counts=True)
            s = sim[np.ix_(te, tr)]; p = labels[tr][np.argmax(s, axis=1)]; p[s.max(axis=1) == 0] = cls[np.argmax(cnt)]
        else:
            X = X_evo if method == 'Evo' else X6
            with threadpool_limits(limits=1): p = clf().fit(X[tr], labels[tr]).predict(X[te])
        pred[te] = p
    return pred == labels
def valid(f): return len(set(f)) == 3 and all(set(labels[f == k]) == set(hosts) and set(labels[f != k]) == set(hosts) for k in range(3))
def grouped_assignments(T, n=10):           # identical construction to threshold_sweep.py / group_report.py
    cnt, grp = connected_components(sim >= T, directed=False); out = []
    for seed in range(1, n + 1):
        best, bl = None, np.inf
        for cs in range(128 * seed, 128 * (seed + 1)):
            f = np.full(N, -1)
            try:
                for k, (_, te) in enumerate(StratifiedGroupKFold(3, shuffle=True, random_state=cs).split(ids, labels, grp)): f[te] = k
            except ValueError: continue
            if f.min() < 0 or not valid(f): continue
            c = np.array([[((f == k) & (labels == h)).sum() for h in hosts] for k in range(3)]); loss = ((c - 10) ** 2).sum()
            if loss < bl: best, bl = f, loss
            if loss == 0: break
        out.append(best)
    return grp, out
rng = np.random.default_rng(20261230); B = 10000
def boot(values, grp, mask=None):
    gs = np.unique(grp); m = np.ones(N, bool) if mask is None else mask
    num = np.array([values[(grp == g) & m].sum() for g in gs]); den = np.array([((grp == g) & m).sum() for g in gs])
    idx = rng.integers(0, len(gs), size=(B, len(gs))); est = num[idx].sum(1) / np.maximum(den[idx].sum(1), 1)
    return num.sum() / den.sum(), *np.percentile(est, [2.5, 97.5])
def mc(folds, m): return np.mean([correct(f, m) for f in folds], axis=0)

random_reps = [r for _, r, _ in ns['repeats']]
grp70 = connected_components(sim >= 70, directed=False)[1]
conds = [('70% grouping, ten assignments  [PRIMARY]', grp70, [g for _, _, g in ns['repeats']])]
for T in (50, 10): g, f = grouped_assignments(T); conds.append((f'{T}% grouping, ten assignments', g, f))
conds.append(('original 70% split (exploratory)', grp70, [ns['grouped_fold']]))
rand = {m: mc(random_reps, m) for m in ('Evo', '6-mer', 'Nearest relative')}
rows = []
def add(cond, what, t): rows.append((cond, what, *[round(100 * x, 1) for x in t]))
for name, grp, folds in conds:
    c = {m: mc(folds, m) for m in ('Evo', '6-mer', 'Nearest relative')}
    r = rand if len(folds) > 1 else {m: correct(ns['random_fold'], m).astype(float) for m in c}
    add(name, 'Evo grouped accuracy, all 90', boot(c['Evo'], grp))
    add(name, 'Evo minus 6-mer, all 90 (points)', boot(c['Evo'] - c['6-mer'], grp))
    add(name, 'Evo minus nearest relative, all 90 (points)', boot(c['Evo'] - c['Nearest relative'], grp))
    add(name, 'Evo minus 6-mer, 60 genomes (points)', boot(c['Evo'] - c['6-mer'], grp, hi))
    add(name, 'Evo drop random to grouped, all 90 (points)', boot(r['Evo'] - c['Evo'], grp))
df = pd.DataFrame(rows, columns=['condition', 'quantity', 'estimate', 'ci95_low', 'ci95_high'])
tag = 'selftest' if args.selftest else 'results'
df.to_csv(out_dir / f'evo_comparison_{tag}.csv', index=False)
print(df.to_string(index=False))
prim = df[(df.condition.str.contains('PRIMARY')) & (df.quantity == 'Evo minus 6-mer, all 90 (points)')].iloc[0]
verdict = 'EVO BETTER' if prim.ci95_low > 0 else 'EVO WORSE' if prim.ci95_high < 0 else 'NO RESOLVABLE DIFFERENCE'
print(f'\nPRE-SPECIFIED PRIMARY OUTCOME: {verdict} (Evo minus 6-mer = {prim.estimate} points, 95% interval {prim.ci95_low} to {prim.ci95_high})')
if args.selftest: assert (df[df.quantity.str.contains('minus 6-mer')][['estimate', 'ci95_low', 'ci95_high']] == 0).all().all(), 'selftest: differences must be exactly 0'; print('selftest passed')
