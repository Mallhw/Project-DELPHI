# In overlapping same-type pairs, is the FIRST whistle less typical (a copy) and the SECOND more typical (the owner answering)?
import sys, numpy as np, pandas as pd; sys.path.insert(0, 'structure'); from common import load
rng = np.random.default_rng(0); W = load(); cc = [f'c{i}' for i in range(30)]
W['prev_id'] = W.groupby('recording').whistle_id.shift()
W['ov_len'] = W.run_end - W.start_s
# typicality = distance to the type's median contour, median built from non-overlapping whistles only
base = W[~W.overlap & W.c0.notna()]; med = base.groupby('type')[cc + ['dur']].median()
def typ(D):
    m = med.loc[D.type]; return np.abs(D[cc].to_numpy() - m[cc].to_numpy()).mean(1) + np.abs(np.log(D.dur.to_numpy() / m.dur.to_numpy()))
Wi = W.set_index('whistle_id')
def pairs(mask):
    F = W[mask & W.c0.notna() & W.prev_id.isin(Wi.index)].copy(); P = Wi.loc[F.prev_id].reset_index(); P = P[P.c0.notna().to_numpy()]; F = F[Wi.loc[F.prev_id].c0.notna().to_numpy()]
    P = Wi.loc[F.prev_id].reset_index(); return typ(P), typ(F), P.snr_db.to_numpy(), F.snr_db.to_numpy(), F.type.to_numpy()
for name, mask in [('OVERLAPPING same type (>100 ms)', W.overlap & (W.type == W.prev_type) & (W.ov_len > .1)),
                   ('baseline: back-to-back repeats, no overlap, gap <2 s', ~W.overlap & (W.type == W.prev_type) & (W.gap < 2))]:
    tl, tf, sl, sf_, ty = pairs(mask); d = tl - tf
    # sign-flip permutation for mean difference
    null = [np.mean(d * rng.choice([-1, 1], len(d))) for _ in range(5000)]; p = np.mean(np.abs(null) >= abs(d.mean()))
    print(f'\n{name}: n={len(d)}')
    print(f'  typicality distance: leader {np.median(tl):.2f}, follower {np.median(tf):.2f}; leader less typical in {np.mean(d > 0):.0%} of pairs; mean diff {d.mean():+.3f} (p={p:.3f})')
    print(f'  SNR: leader {np.median(sl):.1f} dB, follower {np.median(sf_):.1f} dB')
    if name.startswith('OVER'):
        for t in ['SW_Luna', 'SW_Neo', 'NSW_1', 'SW_Nikita', 'SW_Nana']:
            k = ty == t
            if k.sum() >= 15: print(f'    {t:10s} n={k.sum():3d}: leader less typical in {np.mean(d[k] > 0):.0%}, median diff {np.median(d[k]):+.2f}')
