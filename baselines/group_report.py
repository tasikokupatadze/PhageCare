"""Step 4 for the PhageCare host-genus pilot (CPU only): per-group results, macro-F1,
and uncertainty that treats whole similarity groups (not single genomes) as the unit.

* Per-group accuracy for the 6-mer and the nearest-relative lookup (70% grouping).
* Macro-F1 next to accuracy for 6-mer, lookup, GC only and the training-majority baseline.
* Cluster bootstrap: resample whole groups with replacement (10,000 draws, fixed seed) and
  report 95% percentile intervals for grouped accuracy, for the random-to-grouped drop and for
  6-mer minus lookup. For the ten-assignment results each genome's correctness is first averaged
  over the ten assignments, so the interval reflects differences between groups.
The notebook's CPU cells are executed unchanged first. Usage: python baselines/group_report.py [out_dir]
"""
import json, os, sys, tempfile
from pathlib import Path
NB = Path(__file__).resolve().parent.parent / 'PhageCare_host_genus_pilot.ipynb'
out_dir = Path(sys.argv[1]).resolve() if len(sys.argv) > 1 else Path(__file__).resolve().parent
cells = json.load(open(NB))['cells']
ns = {'__name__': '__nb__'}
os.chdir(tempfile.mkdtemp())
for i in (2, 4, 6, 10, 12):
    exec(compile(''.join(cells[i]['source']), f'cell{i}', 'exec'), ns)
import numpy as np, pandas as pd
from scipy.sparse.csgraph import connected_components
from sklearn.metrics import f1_score
from sklearn.model_selection import StratifiedGroupKFold
from sklearn.pipeline import make_pipeline
from sklearn.preprocessing import StandardScaler
from sklearn.linear_model import LogisticRegression
from threadpoolctl import threadpool_limits
ids, labels, sim, dna, X6, meta = ns['ids'], ns['labels'], ns['sim'], ns['dna'], ns['X6'], ns['meta']
N = len(ids); hosts = sorted(set(labels)); hi = labels != 'Lactococcus'
gc = np.array([(dna[a].count('G') + dna[a].count('C')) / len(dna[a]) for a in ids])
feats = {'6-mer': X6, 'GC only': gc[:, None]}
methods = ['6-mer', 'Nearest relative', 'GC only', 'Training majority']

def clf(): return make_pipeline(StandardScaler(), LogisticRegression(C=1, solver='lbfgs', max_iter=2000))
def predict(fold, method):
    pred = np.empty(N, dtype=object)
    for k in np.unique(fold):
        tr, te = np.flatnonzero(fold != k), np.flatnonzero(fold == k)
        cls, cnt = np.unique(labels[tr], return_counts=True)
        if method == 'Nearest relative':
            s = sim[np.ix_(te, tr)]; p = labels[tr][np.argmax(s, axis=1)]; p[s.max(axis=1) == 0] = cls[np.argmax(cnt)]
        elif method == 'Training majority':
            p = np.array([cls[np.argmax(cnt)]] * len(te), dtype=object)
        else:
            with threadpool_limits(limits=1):
                p = clf().fit(feats[method][tr], labels[tr]).predict(feats[method][te])
        pred[te] = p
    return pred
def valid(f):
    return len(set(f)) == 3 and all(set(labels[f == k]) == set(hosts) and set(labels[f != k]) == set(hosts) for k in range(3))
def grouped_assignments(T, n=10):
    cnt, grp = connected_components(sim >= T, directed=False); out = []
    for seed in range(1, n + 1):
        best, bl = None, np.inf
        for cs in range(128 * seed, 128 * (seed + 1)):
            f = np.full(N, -1)
            try:
                for k, (_, te) in enumerate(StratifiedGroupFold(3, shuffle=True, random_state=cs).split(ids, labels, grp)): f[te] = k
            except ValueError: continue
            if f.min() < 0 or not valid(f): continue
            c = np.array([[((f == k) & (labels == h)).sum() for h in hosts] for k in range(3)]); loss = ((c - 10) ** 2).sum()
            if loss < bl: best, bl = f, loss
            if loss == 0: break
        out.append(best)
    return grp, out
StratifiedGroupFold = StratifiedGroupKFold

# ---- assignments: random (notebook repeats) and grouped at 70/50/10%
random_orig, grouped_orig = ns['random_fold'], ns['grouped_fold']
random_reps = [r for _, r, _ in ns['repeats']]
grp70 = connected_components(sim >= 70, directed=False)[1]
G = {70: grouped_assignments(70), 50: grouped_assignments(50), 10: grouped_assignments(10)}
assert all(np.array_equal(a, b) for a, b in zip(G[70][1], [g for _, _, g in ns['repeats']])), 'sweep/notebook mismatch'

def correct(fold, m): return (predict(fold, m) == labels)
# ---- 1. per-group results at 70%
rows = []
for g in sorted(set(grp70)):
    mem = grp70 == g
    r = dict(group=g + 1, n=int(mem.sum()), host=labels[mem][0], phage_genus=meta.set_index('accession').loc[ids[mem], 'phage_genus'].iloc[0])
    for m in ('6-mer', 'Nearest relative'):
        r[f'{m}: wrong, original grouped split'] = int((~correct(grouped_orig, m)[mem]).sum())
        reps = np.mean([correct(f, m)[mem].mean() for f in G[70][1]]); r[f'{m}: % wrong, ten repeats'] = round(100 * (1 - reps), 1)
    rows.append(r)
pg = pd.DataFrame(rows); pg.to_csv(out_dir / 'group_report_per_group.csv', index=False)
print('PER GROUP (70% grouping): genomes wrong in the original grouped split, and mean % wrong over ten repeats')
print(pg[(pg.iloc[:, 4:] > 0).any(axis=1)].to_string(index=False))
print(f'groups with any error: 6-mer original {int((pg.iloc[:,4]>0).sum())}/24, lookup original {int((pg.iloc[:,6]>0).sum())}/24')

# ---- 2. macro-F1 next to accuracy
def f1(pred, mask=None):
    if mask is None: return f1_score(labels, pred.astype(str), labels=hosts, average='macro', zero_division=0)
    return f1_score(labels[mask], pred[mask].astype(str), labels=['Arthrobacter', 'Microbacterium'], average='macro', zero_division=0)
mf = []
for cond, fo, fr in [('70% grouping', grouped_orig, G[70][1]), ('random', random_orig, random_reps)]:
    for m in methods:
        po = predict(fo, m); acc_o = (po == labels).mean()
        reps = [predict(f, m) for f in fr]
        a = [(p == labels).mean() for p in reps]; ff = [f1(p) for p in reps]; ff2 = [f1(p, hi) for p in reps]
        mf.append((cond, m, round(100*acc_o,1), round(f1(po),3), round(f1(po, hi),3), round(100*np.median(a),1), round(np.median(ff),3), f'{min(ff):.3f}-{max(ff):.3f}', round(np.median(ff2),3)))
mdf = pd.DataFrame(mf, columns=['split', 'method', 'acc_original_%', 'macroF1_original', 'macroF1_60genomes_original', 'acc_ten_repeats_median_%', 'macroF1_ten_repeats_median', 'macroF1_ten_repeats_range', 'macroF1_60genomes_ten_repeats_median'])
mdf.to_csv(out_dir / 'group_report_macro_f1.csv', index=False)
print('\nMACRO-F1 (3 classes unless "60genomes", which is Arthrobacter vs Microbacterium)'); print(mdf.to_string(index=False))

# ---- 3. cluster bootstrap over whole groups
rng = np.random.default_rng(20261230); B = 10000
def boot(values, grp, denom_mask=None):
    """values: per-genome quantity; returns (point, lo, hi) for mean over genomes, resampling groups."""
    gs = np.unique(grp); num = np.array([values[grp == g].sum() for g in gs]); den = np.array([(grp == g).sum() if denom_mask is None else (denom_mask & (grp == g)).sum() for g in gs])
    if denom_mask is not None: num = np.array([values[(grp == g) & denom_mask].sum() for g in gs])
    idx = rng.integers(0, len(gs), size=(B, len(gs)))
    est = num[idx].sum(1) / np.maximum(den[idx].sum(1), 1)
    return num.sum() / den.sum(), *np.percentile(est, [2.5, 97.5])
def mean_correct(folds, m): return np.mean([correct(f, m) for f in folds], axis=0)
res = []
rand = {m: mean_correct(random_reps, m) for m in ('6-mer', 'Nearest relative')}
def add(label, point_lo_hi, unit='%'): res.append((label, *[round(100 * x, 1) for x in point_lo_hi]))
cases = [('original 70% split', grp70, [grouped_orig], [random_orig])] + [(f'{T}% grouping, ten assignments', G[T][0], G[T][1], random_reps) for T in (70, 50, 10)]
for name, grp, gf, rf in cases:
    c = {m: mean_correct(gf, m) for m in ('6-mer', 'Nearest relative')}; r = {m: mean_correct(rf, m) for m in ('6-mer', 'Nearest relative')}
    for m in ('6-mer', 'Nearest relative'):
        add(f'{name} | {m} | grouped accuracy, all 90', boot(c[m], grp))
        add(f'{name} | {m} | grouped accuracy, 60 genomes', boot(c[m], grp, hi))
        add(f'{name} | {m} | drop random to grouped, all 90 (points)', boot(r[m] - c[m], grp))
    add(f'{name} | 6-mer minus lookup | grouped accuracy, all 90 (points)', boot(c['6-mer'] - c['Nearest relative'], grp))
    add(f'{name} | 6-mer minus lookup | grouped accuracy, 60 genomes (points)', boot(c['6-mer'] - c['Nearest relative'], grp, hi))
rdf = pd.DataFrame(res, columns=['quantity', 'estimate', 'ci95_low', 'ci95_high']); rdf.to_csv(out_dir / 'group_report_intervals.csv', index=False)
print('\nGROUP-LEVEL 95% INTERVALS (cluster bootstrap over whole groups, 10,000 draws)'); print(rdf.to_string(index=False))
print('\nnumber of groups:', {T: int(len(np.unique(G[T][0]))) for T in G})
