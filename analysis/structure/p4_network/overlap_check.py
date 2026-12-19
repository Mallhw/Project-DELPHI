import sys, numpy as np, pandas as pd; sys.path.insert(0, 'structure'); from common import load
W = load(); O = W[W.overlap & W.prev_type.notna()].copy(); O['ov'] = O.run_end - O.start_s; O['frac'] = O.ov / O.duration_s
O['same'] = O.type == O.prev_type
for s, g in O.groupby('same'):
    print(f"{'same-type' if s else 'different-type'} overlaps n={len(g)}: overlap median {g.ov.median()*1000:.0f} ms, IQR {g.ov.quantile(.25)*1000:.0f}-{g.ov.quantile(.75)*1000:.0f} ms; share overlapping >100 ms {np.mean(g.ov > .1):.0%}, >300 ms {np.mean(g.ov > .3):.0%}")
for thr in [.1, .2, .3]:
    S = O[O.ov > thr]; rng = np.random.default_rng(0); ex = []
    for _ in range(300):
        s = 0
        for rec, o in S.groupby('recording'): s += np.sum(o.prev_type.to_numpy() == rng.choice(W[W.recording == rec].type.to_numpy(), len(o)))
        ex.append(s)
    print(f'overlaps >{thr*1000:.0f} ms: n={len(S)}, same type {S.same.sum()} vs {np.mean(ex):.0f}±{2*np.std(ex):.0f} expected at random; by type {S[S.same].type.value_counts().to_dict()}')
