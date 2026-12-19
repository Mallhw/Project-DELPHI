# Cleaner call-and-answer test: score each whistle only on the part NOT overlapped by the other.
import sys, numpy as np, pandas as pd; sys.path.insert(0, 'structure'); from common import load
rng = np.random.default_rng(0); W = load(); cc = [f'c{i}' for i in range(30)]; u = np.linspace(0, 1, 30)
W['prev_id'] = W.groupby('recording').whistle_id.shift(); W['ov_len'] = W.run_end - W.start_s
base = W[~W.overlap & W.c0.notna()]; med = base.groupby('type')[cc].median()
Wi = W.set_index('whistle_id')
def part_dist(row, a, b):
    """mean |pitch - type median| over the fraction [a, b] of the whistle (0 = start, 1 = end)"""
    if b - a < .3: return np.nan
    g = np.linspace(a, b, 15); x = np.interp(g, u, row[cc].to_numpy(float)); m = np.interp(g, u, med.loc[row.type].to_numpy(float)); return np.mean(np.abs(x - m))
def run(F, overlapping):
    out = []
    for _, f in F.iterrows():
        if f.prev_id not in Wi.index: continue
        l = Wi.loc[f.prev_id]
        if pd.isna(l.c0) or pd.isna(f.c0): continue
        L0, L1, F0, F1 = l.start_s, l.end_s, f.start_s, f.end_s
        if overlapping:   # leader: before follower starts; follower: after leader ends
            la, lb = 0, (F0 - L0) / (L1 - L0); fa, fb = max(0, (L1 - F0) / (F1 - F0)), 1
        else: la, lb, fa, fb = 0, 1, 0, 1
        out.append((part_dist(l, la, min(lb, 1)), part_dist(f, fa, fb), f.type))
    return pd.DataFrame(out, columns=['lead', 'follow', 'type']).dropna()
O = run(W[W.overlap & (W.type == W.prev_type) & (W.ov_len > .1)], True)
B = run(W[~W.overlap & (W.type == W.prev_type) & (W.gap < 2)], False)
# baseline matched in coverage: score repeats on the same fractions as the overlapping pairs (random draw of an overlap pair's fractions)
def report(name, D):
    d = D.lead - D.follow; null = [np.mean(d * rng.choice([-1, 1], len(d))) for _ in range(5000)]; p = np.mean(np.abs(null) >= abs(d.mean()))
    print(f'{name}: n={len(D)}; leader median off-typical {D.lead.median():.2f} kHz, follower {D.follow.median():.2f} kHz; leader is the LESS typical one in {np.mean(d > 0):.0%} of pairs; mean diff {d.mean():+.3f} kHz (p={p:.3f})')
    return d
print('Prediction for call-and-answer: leader (the copy) LESS typical than follower (the owner) -> share well above 50%\n')
d = report('Overlapping same-type pairs, unoverlapped parts only', O)
report('Baseline: back-to-back repeats, no overlap', B)
print('\nby type (overlapping):')
for t, g in O.groupby('type'):
    if len(g) >= 15:
        dd = g.lead - g.follow; null = [np.mean(dd * rng.choice([-1, 1], len(dd))) for _ in range(5000)]
        print(f'  {t:10s} n={len(g):3d}: leader less typical in {np.mean(dd > 0):.0%}, mean diff {dd.mean():+.2f} kHz (p={np.mean(np.abs(null) >= abs(dd.mean())):.3f})')

# --- matched-segment baseline: score non-overlapping repeats on the SAME fractions (leader start part, follower end part) as overlapping pairs
fr = []
for _, f in W[W.overlap & (W.type == W.prev_type) & (W.ov_len > .1)].iterrows():
    if f.prev_id in Wi.index:
        l = Wi.loc[f.prev_id]; lb = min((f.start_s - l.start_s) / (l.end_s - l.start_s), 1); fa = max(0, (l.end_s - f.start_s) / (f.end_s - f.start_s))
        if lb >= .3 and 1 - fa >= .3: fr.append((lb, fa))
fr = np.array(fr); Rp = W[~W.overlap & (W.type == W.prev_type) & (W.gap < 2) & W.c0.notna() & W.prev_id.isin(Wi.index)]
rows = []
for k, (_, f) in enumerate(Rp.iterrows()):
    l = Wi.loc[f.prev_id]
    if pd.isna(l.c0): continue
    lb, fa = fr[rng.integers(len(fr))]
    rows.append((part_dist(l, 0, lb), part_dist(f, fa, 1), f.type))
M = pd.DataFrame(rows, columns=['lead', 'follow', 'type']).dropna()
print()
report('MATCHED baseline: repeats scored on leader-start / follower-end segments', M)
# and the reverse control: same repeats, leader END vs follower START (should flip sign if it's a start-vs-end artefact)
rows = []
for _, f in Rp.iterrows():
    l = Wi.loc[f.prev_id]
    if pd.isna(l.c0): continue
    lb, fa = fr[rng.integers(len(fr))]
    rows.append((part_dist(l, 1 - lb, 1), part_dist(f, 0, 1 - fa), f.type))
report('control: repeats, leader-END / follower-START segments', pd.DataFrame(rows, columns=['lead', 'follow', 'type']).dropna())
for t in ['SW_Neo', 'SW_Luna']:
    g = M[M.type == t]; print(f'  matched baseline {t}: leader less typical in {np.mean(g.lead > g.follow):.0%} (n={len(g)}), mean diff {(g.lead - g.follow).mean():+.2f}')
from scipy.stats import mannwhitneyu
print()
for t in [None, 'SW_Neo', 'SW_Luna']:
    a = O if t is None else O[O.type == t]; b = M if t is None else M[M.type == t]
    da, db = a.lead - a.follow, b.lead - b.follow
    print(f"{t or 'all types'}: overlapping minus matched baseline -> follower penalty {(-da).median() - (-db).median():+.2f} kHz (median), "
          f"follower-only {a.follow.median() - b.follow.median():+.2f} kHz, leader-only {a.lead.median() - b.lead.median():+.2f} kHz; Mann-Whitney p={mannwhitneyu(da, db).pvalue:.4f} (n={len(a)} vs {len(b)})")
