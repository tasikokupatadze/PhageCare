"""Threshold sweep for the PhageCare host-genus pilot (CPU only).

The notebook groups genomes that are >=70% similar and holds whole groups out together.
Here the grouping threshold is varied. For each threshold, genomes linked at or above it
are kept together (transitively, as in the notebook), ten fold assignments are built with
the same rule as the notebook's repeats (StratifiedGroupFold, best host balance among 128
candidate seeds), and the 6-mer classifier and the nearest-relative lookup are scored.
A lower threshold forces test genomes further from anything in training.
"Any hit" links every pair with a non-zero similarity.

The notebook's CPU cells are executed unchanged first, so features, classifier and the
similarity matrix are the notebook's.
Usage:  python baselines/threshold_sweep.py [out_dir]
"""
import json, os, sys, tempfile
from pathlib import Path
NB = Path(__file__).resolve().parent.parent / 'PhageCare_host_genus_pilot.ipynb'
out_dir = Path(sys.argv[1]).resolve() if len(sys.argv) > 1 else Path(__file__).resolve().parent
cells = json.load(open(NB))['cells']
ns = {'__name__': '__nb__'}
os.chdir(tempfile.mkdtemp())
for i in (2, 4, 6, 10):
    exec(compile(''.join(cells[i]['source']), f'cell{i}', 'exec'), ns)
import numpy as np, pandas as pd
from scipy.sparse.csgraph import connected_components
from sklearn.model_selection import StratifiedGroupKFold, StratifiedKFold
from sklearn.pipeline import make_pipeline
from sklearn.preprocessing import StandardScaler
from sklearn.linear_model import LogisticRegression
from threadpoolctl import threadpool_limits
ids, labels, sim, X6 = ns['ids'], ns['labels'], ns['sim'], ns['X6']
hosts = sorted(set(labels)); hi = labels != 'Lactococcus'
N = len(ids)

def clf(): return make_pipeline(StandardScaler(), LogisticRegression(C=1, solver='lbfgs', max_iter=2000))
def predict(fold, method):
    pred = np.empty(N, dtype=object)
    for k in np.unique(fold):
        tr, te = np.flatnonzero(fold != k), np.flatnonzero(fold == k)
        if method == 'Nearest relative':
            s = sim[np.ix_(te, tr)]
            p = labels[tr][np.argmax(s, axis=1)]
            cls, cnt = np.unique(labels[tr], return_counts=True)
            p[s.max(axis=1) == 0] = cls[np.argmax(cnt)]
        else:
            with threadpool_limits(limits=1):
                p = clf().fit(X6[tr], labels[tr]).predict(X6[te])
        pred[te] = p
    return pred
def nearest_train(fold):
    out = np.zeros(N)
    for k in np.unique(fold):
        tr, te = np.flatnonzero(fold != k), np.flatnonzero(fold == k)
        out[te] = sim[np.ix_(te, tr)].max(axis=1)
    return out
def valid(fold):
    if len(set(fold)) != 3: return False
    for k in range(3):
        te, tr = fold == k, fold != k
        if set(labels[te]) != set(hosts) or set(labels[tr]) != set(hosts): return False
    return True

thresholds = [('90%', 90), ('70%', 70), ('50%', 50), ('30%', 30), ('20%', 20), ('10%', 10), ('5%', 5), ('any hit', 1e-9)]
rows, struct = [], []
for name, T in thresholds:
    cnt, grp = connected_components(sim >= T, directed=False)
    sizes = np.sort(np.bincount(grp))[::-1]
    made = 0
    for seed in range(1, 11):
        best, best_loss = None, np.inf
        for cs in range(128 * seed, 128 * (seed + 1)):
            f = np.full(N, -1)
            try:
                for k, (_, te) in enumerate(StratifiedGroupKFold(3, shuffle=True, random_state=cs).split(ids, labels, grp)): f[te] = k
            except ValueError:
                continue
            if f.min() < 0 or not valid(f): continue
            c = np.array([[((f == k) & (labels == h)).sum() for h in hosts] for k in range(3)])
            loss = ((c - 10) ** 2).sum()
            if loss < best_loss: best, best_loss = f, loss
            if loss == 0: break
        if best is None: continue
        made += 1
        nt = nearest_train(best)
        assert (nt < T).all()
        for m in ('6-mer', 'Nearest relative'):
            ok = predict(best, m) == labels
            rows.append((name, T, seed, m, int(ok.sum()), int(ok[hi].sum()), np.median(nt), nt.max(), int((nt >= 30).sum()), int((nt >= 50).sum())))
    struct.append((name, int(cnt), int(sizes[0]), sizes[:3].tolist(), made))
# reference: ordinary random split (stratified), same ten-repeat idea
for seed in range(1, 11):
    f = np.full(N, -1)
    for k, (_, te) in enumerate(StratifiedKFold(3, shuffle=True, random_state=seed).split(ids, labels)): f[te] = k
    nt = nearest_train(f)
    for m in ('6-mer', 'Nearest relative'):
        ok = predict(f, m) == labels
        rows.append(('random', np.nan, seed, m, int(ok.sum()), int(ok[hi].sum()), np.median(nt), nt.max(), int((nt >= 30).sum()), int((nt >= 50).sum())))
df = pd.DataFrame(rows, columns=['condition', 'threshold', 'seed', 'method', 'correct_of_90', 'correct_of_60_high_GC', 'median_nearest_train_sim', 'max_nearest_train_sim', 'test_genomes_with_train_neighbour_ge30', 'test_genomes_with_train_neighbour_ge50'])
df.to_csv(out_dir / 'threshold_sweep_results.csv', index=False)
print('Group structure and feasibility')
print(pd.DataFrame(struct, columns=['condition', 'groups', 'largest_group', 'top3_sizes', 'assignments_built_of_10']).to_string(index=False))
order = ['random'] + [t[0] for t in thresholds]
print('\nMedian [min-max] over assignments; 3-class accuracy %, and 60-genome (Arthrobacter vs Microbacterium) %')
for cond in order:
    for m in ('6-mer', 'Nearest relative'):
        d = df[(df.condition == cond) & (df.method == m)]
        if d.empty: print(f'{cond:8s} {m:17s} no valid assignment'); continue
        a, b = 100 * d.correct_of_90 / 90, 100 * d.correct_of_60_high_GC / 60
        print(f'{cond:8s} {m:17s} n={len(d):2d}  3-class {a.median():5.1f} [{a.min():5.1f}-{a.max():5.1f}]   60-genome {b.median():5.1f} [{b.min():5.1f}-{b.max():5.1f}]   median nearest-train sim {d.median_nearest_train_sim.median():6.2f}  max {d.max_nearest_train_sim.max():6.2f}  test genomes with a training neighbour >=50%: {d.test_genomes_with_train_neighbour_ge50.median():4.0f}, >=30%: {d.test_genomes_with_train_neighbour_ge30.median():4.0f}')

# Figure (5% is identical to 10% and "any hit" is a single group, so neither is drawn)
import matplotlib; matplotlib.use('Agg'); import matplotlib.pyplot as plt
xs = ['random', '90%', '70%', '50%', '30%', '20%', '10%']
fig, axes = plt.subplots(1, 2, figsize=(10, 3.8), dpi=200, sharex=True)
for ax, col, title, chance in [(axes[0], 'correct_of_90', 'All 90 genomes (3 hosts)', 100 / 3), (axes[1], 'correct_of_60_high_GC', 'Arthrobacter vs Microbacterium only (60 genomes)', 50)]:
    n = 90 if col == 'correct_of_90' else 60
    for m, color in [('6-mer', '#3A5B85'), ('Nearest relative', '#C9803D')]:
        med, lo, hi_ = [], [], []
        for c in xs:
            a = 100 * df[(df.condition == c) & (df.method == m)][col] / n
            med.append(a.median()); lo.append(a.min()); hi_.append(a.max())
        ax.plot(xs, med, '-o', color=color, label=m, lw=2, ms=5)
        ax.fill_between(xs, lo, hi_, color=color, alpha=0.15, lw=0)
    ax.axhline(chance, color='#9AA7B0', ls='--', lw=1); ax.text(6.4, chance + 1.2, 'chance' if col != 'correct_of_90' else 'majority-class chance', ha='right', fontsize=8, color='#5B6B78')
    ax.set_title(title, fontsize=10, loc='left'); ax.set_ylim(25, 102); ax.grid(axis='y', color='#E6ECEF'); ax.set_axisbelow(True)
    for sp in ('top', 'right'): ax.spines[sp].set_visible(False)
    ax.set_xlabel('Genomes linked at or above this similarity are held out together', fontsize=8.5, color='#5B6B78')
axes[0].set_ylabel('Accuracy (%), median and range of 10 assignments', fontsize=8.5, color='#5B6B78'); axes[0].legend(frameon=False, fontsize=9, loc='lower left')
fig.tight_layout(); fig.savefig(out_dir / 'threshold_sweep.png'); print('\nfigure saved')
