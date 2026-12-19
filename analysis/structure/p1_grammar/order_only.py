import numpy as np, pandas as pd
W = pd.read_csv('delphi/.claude/worktrees/dates-and-order-breakdown/data/whistles.csv').sort_values(['recording', 'start_s']).reset_index(drop=True)
W['gap'] = W.start_s - W.groupby('recording').end_s.shift(); W['bout'] = (W.gap.isna() | (W.gap > 10)).cumsum()
rng = np.random.default_rng(1)
def stats(S, d):
    a, b = [], []
    for _, g in S.groupby('bout'):
        s = g.type.to_numpy()
        if len(s) > d: a.append(s[:-d]); b.append(s[d:])
    a, b = np.concatenate(a), np.concatenate(b); n = len(a); ja = pd.crosstab(a, b).to_numpy() / n; pa, pb = ja.sum(1, keepdims=True), ja.sum(0, keepdims=True); nz = ja > 0
    m = (ja[nz] * np.log2(ja[nz] / (pa @ pb)[nz])).sum() - (nz.sum() - (pa > 0).sum() - (pb > 0).sum() + 1) / (2 * n * np.log(2))
    return m, (a == b).mean(), n
print('Within-bout pairs only (gap <=10 s). "order" = real minus within-bout shuffle (20 shuffles)')
for d in [1, 2, 3, 4, 5, 6, 8]:
    r = stats(W, d); sh = []
    for _ in range(20):
        S = W.copy(); S['type'] = S.groupby('bout').type.transform(lambda x: rng.permutation(x.to_numpy())); sh.append(stats(S, d)[:2])
    sh = np.array(sh); z = (r[0] - sh[:, 0].mean()) / sh[:, 0].std()
    print(f' d={d}: MI real {r[0]:.3f} vs shuffled {sh[:, 0].mean():.3f} -> order adds {r[0] - sh[:, 0].mean():+.3f} bits (z={z:.1f}); same-type rate {r[1]:.3f} vs {sh[:, 1].mean():.3f}; n={r[2]}')
# what does the d=1 order consist of? repeats vs specific transitions
S = W.copy(); prev = S.groupby('bout').type.shift(); m = prev.notna(); a, b = prev[m].to_numpy(), S.type[m].to_numpy()
obs = pd.crosstab(a, b); exp = []
for _ in range(200):
    S2 = W.copy(); S2['type'] = S2.groupby('bout').type.transform(lambda x: rng.permutation(x.to_numpy())); p2 = S2.groupby('bout').type.shift(); mm = p2.notna()
    exp.append(pd.crosstab(p2[mm].to_numpy(), S2.type[mm].to_numpy()).reindex(index=obs.index, columns=obs.columns, fill_value=0).to_numpy())
exp = np.array(exp); z = (obs.to_numpy() - exp.mean(0)) / (exp.std(0) + 1e-9)
diag = np.trace(obs.to_numpy()) - np.trace(exp.mean(0)); print(f'\nd=1: repeats observed {np.trace(obs.to_numpy())} vs {np.trace(exp.mean(0)):.0f} expected ({diag:+.0f})')
rows = [(obs.index[i], obs.columns[j], obs.iat[i, j], exp.mean(0)[i, j], z[i, j]) for i in range(len(obs)) for j in range(len(obs.columns)) if i != j and abs(z[i, j]) > 3 and obs.iat[i, j] + exp.mean(0)[i, j] >= 15]
print('transitions to a different type that differ from the within-bout shuffle by |z|>3 (200 shuffles):')
for r in sorted(rows, key=lambda r: -abs(r[4])): print(f'  {r[0]:>10s} -> {r[1]:<10s} observed {r[2]:4d}  expected {r[3]:6.1f}  z={r[4]:+.1f}')
