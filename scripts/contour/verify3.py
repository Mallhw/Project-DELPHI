import numpy as np, pandas as pd
cc = [f'c{i}' for i in range(30)]; emb = lambda D: np.c_[D[cc].to_numpy(), 2 * np.log(D.dur.to_numpy())]
B = pd.read_parquet('contour/bout_contours.parquet'); B = B[(B.dur >= .3) & (B.dur <= 1.2)]
L = pd.read_parquet('contour/labelled_contours.parquet'); R = pd.read_parquet('contour/verify_R.parquet')
tpl = np.median(emb(B), 0); dist = lambda X: np.abs(emb(X) - tpl).mean(1); thr = np.quantile(dist(L), .01)
shape = lambda D: (D.c0 < 5.5) & (D.c29 > 9.5) & (D[cc[:10]].max(axis=1) < 6) & (D.dur > .55)
print(f'template threshold (1% of labelled pass) = {thr:.2f}; browser-bout renditions caught: {(dist(B) < thr).mean():.0%}')
print(f'C. ad-hoc shape rule: browser-bout renditions passing {shape(B).mean():.0%}; labelled passing {shape(L).sum()} of {len(L)} ({shape(L).mean():.2%})')
R = R[(R.dur >= .2)].copy(); R['m'] = dist(R) < thr
ev = R.groupby(['gid', 'ev']).m.agg(['sum']).reset_index(); allev = pd.read_parquet('contour/verify_U.parquet')
print('\n== events containing the whistle (≥1 / ≥2 matching renditions), share of sampled events ==')
print(ev.groupby('gid')['sum'].agg(n_with_contour='size', ge1=lambda s: (s >= 1).mean(), ge2=lambda s: (s >= 2).mean()).round(2).to_string())
print('(events with no trackable contour at all count as non-matching below)')
tot = {g: 150 for g in R.gid.unique()}; print({g: f'{(ev[ev.gid == g]["sum"] >= 1).sum() / 150:.0%}' for g in sorted(tot)})
# gaps between consecutive matching renditions in the same event
Mx = R[R.m].sort_values(['ev', 'ts']); g = Mx.groupby('ev')
gap = (Mx.ts - g.te.shift()).dropna(); ioi = (Mx.ts - g.ts.shift()).dropna()
print(f'\nD. gap end→next start between repeats: median {gap.median():.2f} s, IQR {gap.quantile(.25):.2f}–{gap.quantile(.75):.2f}, share < 0.25 s: {(gap < .25).mean():.0%}, share > 1 s: {(gap > 1).mean():.0%} (n={len(gap)})')
print(f'   start→start interval: median {ioi.median():.2f} s')
# variability: within-event vs between-event (2021 matches), vs labelled natural repeats
X = emb(Mx); evs = Mx.ev.to_numpy(); W, Bw = [], []
rng = np.random.default_rng(0)
for e in np.unique(evs):
    ix = np.where(evs == e)[0]
    for a in range(len(ix) - 1): W.append(np.abs(X[ix[a]] - X[ix[a + 1]])[:30].mean())
for _ in range(3000):
    a, b = rng.integers(len(X), size=2)
    if evs[a] != evs[b]: Bw.append(np.abs(X[a] - X[b])[:30].mean())
Wl = pd.read_csv('delphi/.claude/worktrees/dates-and-order-breakdown/data/whistles.csv')
LL = L.merge(Wl[['whistle_id', 'recording', 'start_s', 'end_s']], left_on='id', right_on='whistle_id').sort_values(['recording', 'start_s'])
nat = []
for (rec), g2 in LL.groupby('recording'):
    g2 = g2.reset_index(drop=True)
    for i in range(len(g2) - 1):
        if g2.type[i] == g2.type[i + 1] and g2.type[i].startswith('SW') and 0 <= g2.start_s[i + 1] - g2.end_s[i] < 10: nat.append(np.abs(g2.loc[i, cc].to_numpy(float) - g2.loc[i + 1, cc].to_numpy(float)).mean())
print(f'\nE. loop-to-loop contour difference (mean |Δ| kHz): bout repeats within an event {np.median(W):.2f} (n={len(W)}); between different bout events {np.median(Bw):.2f};')
print(f'   known signature whistles repeated within 10 s in the labelled set {np.median(nat):.2f} (n={len(nat)}); 10th pct of bout within-event {np.quantile(W, .1):.2f}; share of bout repeats < 0.2 kHz apart {np.mean(np.array(W) < .2):.0%}')
