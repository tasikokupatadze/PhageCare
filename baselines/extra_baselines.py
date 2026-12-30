"""Two extra controls for the PhageCare host-genus pilot (CPU only).

1. Nearest relative: predict the host of the most similar training genome, using
   the notebook's VIRIDIC similarity matrix. If a test genome has no similarity hit
   at all to any training genome (every value 0), fall back to the training majority.
2. Base composition: GC content (and genome length) through the notebook's own
   classifier (training-fold standardization + L2 logistic regression, C=1).

The notebook's CPU code cells (sections 1-3 and 6) are executed unchanged, so the
folds, the ten repeated assignments and the 6-mer numbers are exactly the notebook's.
Usage:  python baselines/extra_baselines.py [out_dir]
"""
import json, os, sys, tempfile
from pathlib import Path
NB = Path(__file__).resolve().parent.parent / 'PhageCare_host_genus_pilot.ipynb'
out_dir = Path(sys.argv[1]).resolve() if len(sys.argv) > 1 else Path(__file__).resolve().parent
cells = json.load(open(NB))['cells']
ns = {'__name__': '__nb__'}
os.chdir(tempfile.mkdtemp())
for i in (2, 4, 6, 10, 12):          # CPU cells only; the Evo/GPU cell 8 is skipped
    exec(compile(''.join(cells[i]['source']), f'cell{i}', 'exec'), ns)
import numpy as np, pandas as pd
from sklearn.pipeline import make_pipeline
from sklearn.preprocessing import StandardScaler
from sklearn.linear_model import LogisticRegression
from threadpoolctl import threadpool_limits
ids, labels, sim, dna, X6 = ns['ids'], ns['labels'], ns['sim'], ns['dna'], ns['X6']
gc = np.array([(dna[a].count('G') + dna[a].count('C')) / len(dna[a]) for a in ids])
ln = np.log10([len(dna[a]) for a in ids])
feats = {'6-mer': X6, 'GC only': gc[:, None], 'GC + length': np.column_stack([gc, ln])}
methods = ['6-mer', 'Nearest relative', 'GC only', 'GC + length']

def clf(): return make_pipeline(StandardScaler(), LogisticRegression(C=1, solver='lbfgs', max_iter=2000))
def predict(fold, method):
    pred = np.empty(len(ids), dtype=object)
    for k in np.unique(fold):
        tr, te = np.flatnonzero(fold != k), np.flatnonzero(fold == k)
        if method == 'Nearest relative':
            s = sim[np.ix_(te, tr)]
            p = labels[tr][np.argmax(s, axis=1)]
            cls, cnt = np.unique(labels[tr], return_counts=True)
            p[s.max(axis=1) == 0] = cls[np.argmax(cnt)]       # no hit at all -> training majority
        else:
            with threadpool_limits(limits=1):
                p = clf().fit(feats[method][tr], labels[tr]).predict(feats[method][te])
        pred[te] = p
    return pred

assignments = [('original', ns['random_fold'], ns['grouped_fold'])] + [(f'repeat {s}', r, g) for s, r, g in ns['repeats']]
hi = labels != 'Lactococcus'                                   # Arthrobacter vs Microbacterium only
rows = []
for name, rf, gf in assignments:
    for m in methods:
        pr, pg = predict(rf, m) == labels, predict(gf, m) == labels
        rows.append((name, m, pr.sum(), pg.sum(), pr[hi].sum(), pg[hi].sum()))
df = pd.DataFrame(rows, columns=['assignment', 'method', 'random_correct_of_90', 'grouped_correct_of_90',
                                 'random_correct_of_60_high_GC', 'grouped_correct_of_60_high_GC'])
df['drop_pp'] = 100 * (df.random_correct_of_90 - df.grouped_correct_of_90) / 90
df.to_csv(out_dir / 'extra_baselines_results.csv', index=False)

def span(s): return f'{s.median():5.1f} [{s.min():5.1f}-{s.max():5.1f}]'
print('ORIGINAL SPLIT')
print(df[df.assignment == 'original'].round(1).to_string(index=False))
rep = df[df.assignment != 'original']
print('\nTEN REPEATS, median [min-max]')
print(f"{'method':17s} {'random %':22s} {'grouped %':22s} {'drop (points)':22s} {'grouped %, 60 high-GC only'}")
for m in methods:
    d = rep[rep.method == m]
    print(f"{m:17s} {span(100*d.random_correct_of_90/90):22s} {span(100*d.grouped_correct_of_90/90):22s} {span(d.drop_pp):22s} {span(100*d.grouped_correct_of_60_high_GC/60)}")
print('\nGrouped, original split, correct per host genus (of 30 each)')
for m in methods:
    p = predict(ns['grouped_fold'], m)
    print(f'{m:17s}', {h: int(((p == labels) & (labels == h)).sum()) for h in sorted(set(labels))})
