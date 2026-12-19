import numpy as np, pandas as pd, matplotlib; matplotlib.use('Agg'); import matplotlib.pyplot as plt
from concurrent.futures import ProcessPoolExecutor
W = pd.read_csv('delphi/.claude/worktrees/dates-and-order-breakdown/data/whistles.csv').sort_values(['recording', 'start_s']).reset_index(drop=True)
W['gap'] = W.start_s - W.groupby('recording').end_s.shift(); W['bout'] = (W.gap.isna() | (W.gap > 10)).cumsum()
D = np.arange(1, 13); bouts = [g.type.to_numpy() for _, g in W.groupby('bout')]; recs = [g.type.to_numpy() for _, g in W.groupby('recording')]
def mi(seqs, d):
    a = [s[:-d] for s in seqs if len(s) > d]; b = [s[d:] for s in seqs if len(s) > d]; a, b = np.concatenate(a), np.concatenate(b); n = len(a)
    ja = pd.crosstab(a, b).to_numpy() / n; pa, pb = ja.sum(1, keepdims=True), ja.sum(0, keepdims=True); nz = ja > 0
    return (ja[nz] * np.log2(ja[nz] / (pa @ pb)[nz])).sum() - (nz.sum() - (pa > 0).sum() - (pb > 0).sum() + 1) / (2 * n * np.log(2))
def one(seed):
    r = np.random.default_rng(seed); sb = [r.permutation(s) for s in bouts]; sr = [r.permutation(s) for s in recs]
    return [mi(sb, d) for d in D], [mi(sr, d) for d in D]
if __name__ == '__main__':
    real = np.array([mi(bouts, d) for d in D])
    with ProcessPoolExecutor(10) as ex: out = list(ex.map(one, range(60)))
    B = np.array([o[0] for o in out]); R = np.array([o[1] for o in out])
    fig, ax = plt.subplots(1, 2, figsize=(14, 4.8))
    a = ax[0]; a.plot(D, real, 'o-', color='#f47230', lw=2.5, label='real order (within bouts)')
    a.plot(D, B.mean(0), 's--', color='#257de0', lw=2, label='shuffled inside each bout (same dolphins, no order)')
    a.fill_between(D, R.mean(0) - 2 * R.std(0), R.mean(0) + 2 * R.std(0), color='#999', alpha=.35, label='shuffled across the whole recording')
    a.set_xlabel('whistles apart'); a.set_ylabel('shared information (bits)'); a.set_title('A. Most of the "memory" is just who is in the bout', loc='left'); a.legend(fontsize=8, frameon=False); a.grid(alpha=.25)
    ex = real - B.mean(0); a = ax[1]; a.bar(D, ex, color=np.where(ex > 2 * B.std(0), '#f47230', '#ccc')); a.errorbar(D, ex, yerr=2 * B.std(0), fmt='none', color='#333', lw=1)
    a.axhline(0, color='#333', lw=.8); a.set_xlabel('whistles apart'); a.set_ylabel('extra bits from order'); a.set_title('B. Extra bits from order (±2 sd; orange = beyond chance)', loc='left'); a.grid(alpha=.25, axis='y')
    fig.suptitle('Plan 1: whistle order carries information only 1–2 steps back', x=.01, ha='left', weight='bold'); fig.tight_layout(); fig.savefig('structure/p1_grammar/order_decay.png', dpi=90)
    print('order excess by d:', dict(zip(D.tolist(), np.round(ex, 3))), '\nsd:', np.round(B.std(0), 3))
