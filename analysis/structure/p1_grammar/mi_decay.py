# Plan 1: how far does structure reach? Mutual information between whistles d steps apart, vs shuffles.
import numpy as np, pandas as pd, matplotlib; matplotlib.use('Agg'); import matplotlib.pyplot as plt
from scipy.optimize import curve_fit
W = pd.read_csv('delphi/.claude/worktrees/dates-and-order-breakdown/data/whistles.csv').sort_values(['recording', 'start_s']).reset_index(drop=True)
W['gap'] = W.start_s - W.groupby('recording').end_s.shift(); W['bout'] = (W.gap.isna() | (W.gap > 10)).cumsum()
W['tok_type'] = W.type; W['tok_sub'] = W.type + ':' + W.subtype.astype(str)
print(f'{len(W)} whistles, {W.recording.nunique()} recordings, {W.bout.nunique()} bouts (gap >10 s starts a new bout); median bout length {W.groupby("bout").size().median():.0f}')
def mi(seqs, d):
    a, b = [], []
    for s in seqs:
        if len(s) > d: a.append(s[:-d]); b.append(s[d:])
    if not a: return np.nan, 0
    a, b = np.concatenate(a), np.concatenate(b); n = len(a)
    ja = pd.crosstab(a, b).to_numpy() / n; pa, pb = ja.sum(1, keepdims=True), ja.sum(0, keepdims=True); nz = ja > 0
    m = (ja[nz] * np.log2(ja[nz] / (pa @ pb)[nz])).sum()
    k = (nz.sum() - (pa > 0).sum() - (pb > 0).sum() + 1); return m - k / (2 * n * np.log(2)), n     # Miller-Madow bias correction
rng = np.random.default_rng(0); D = np.unique(np.r_[np.arange(1, 11), np.geomspace(12, 200, 14).astype(int)])
def run(tok, unit):
    seqs = [g[tok].to_numpy() for _, g in W.groupby(unit)]
    real = np.array([mi(seqs, d)[0] for d in D])
    shuf = np.array([[mi([rng.permutation(s) for s in seqs], d)[0] for d in D] for _ in range(20)])
    return real, shuf
res = {}
for tok in ['tok_type', 'tok_sub']:
    rr, sr = run(tok, 'recording')                                     # shuffle within recording: kills all order
    bseq = [g[tok].to_numpy() for _, g in W.groupby('recording')]
    # within-bout shuffle: keeps which whistles are in each bout, destroys order inside bouts
    bs = []
    for _ in range(20):
        S = W.copy(); S[tok] = S.groupby('bout')[tok].transform(lambda x: rng.permutation(x.to_numpy())); bs.append([mi([g[tok].to_numpy() for _, g in S.groupby('recording')], d)[0] for d in D])
    res[tok] = (rr, sr, np.array(bs))
    print(f'\n== {tok} ==  d: real MI (bits) | within-recording shuffle mean±2sd | within-bout shuffle mean')
    for k, d in enumerate(D[:12]): print(f'  d={d:3d}: {rr[k]:.4f} | {sr[:, k].mean():.4f}±{2 * sr[:, k].std():.4f} | {np.mean(res[tok][2][:, k]):.4f}')
    ex = rr - sr.mean(0); exb = rr - res[tok][2].mean(0)
    sig = ex > 2 * sr.std(0); sigb = exb > 2 * res[tok][2].std(0)
    print(f'  distances where real > recording-shuffle: up to d={D[sig].max() if sig.any() else 0}; where real > bout-shuffle (true order): {list(D[sigb])}')
    # fit exponential vs power law to excess MI over recording shuffle (d where positive)
    ok = ex > 0; x, y = D[ok].astype(float), ex[ok]
    try:
        pe, _ = curve_fit(lambda x, a, b: a * np.exp(-x / b), x, y, p0=[y[0], 5], maxfev=20000); pp, _ = curve_fit(lambda x, a, b: a * x ** -b, x, y, p0=[y[0], 1], maxfev=20000)
        se = np.sum((np.log(y) - np.log(pe[0] * np.exp(-x / pe[1]))) ** 2); sp = np.sum((np.log(y) - np.log(pp[0] * x ** -pp[1])) ** 2)
        print(f'  fit to excess MI: exponential decay length {pe[1]:.1f} whistles (log-SSE {se:.2f}); power law exponent {pp[1]:.2f} (log-SSE {sp:.2f}) -> better: {"power law" if sp < se else "exponential"}')
    except Exception as e: print('  fit failed', e)
fig, ax = plt.subplots(1, 2, figsize=(14, 5))
for a, tok, nm in zip(ax, ['tok_type', 'tok_sub'], ['whistle type (10)', 'type + sub-type']):
    rr, sr, bs = res[tok]
    a.loglog(D, np.clip(rr, 1e-4, None), 'o-', color='#f47230', lw=2, label='real order')
    a.fill_between(D, np.clip(sr.mean(0) - 2 * sr.std(0), 1e-4, None), sr.mean(0) + 2 * sr.std(0), color='#888', alpha=.35, label='shuffled within recording (no order)')
    a.loglog(D, np.clip(bs.mean(0), 1e-4, None), 's--', color='#257de0', lw=1.5, label='shuffled within bouts (keeps who is in each bout)')
    a.set_xlabel('distance between whistles (number of whistles apart)'); a.set_ylabel('mutual information (bits)'); a.set_title(nm, loc='left'); a.legend(fontsize=8, frameon=False); a.grid(alpha=.2, which='both')
fig.suptitle('Plan 1: how far back does a whistle "remember"? Information shared by whistles d steps apart', x=.01, ha='left', weight='bold'); fig.tight_layout(); fig.savefig('structure/p1_grammar/mi_decay.png', dpi=90)
