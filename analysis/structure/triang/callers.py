import numpy as np, pandas as pd
T = pd.read_parquet('structure/triang/whistle_tdoa.parquet'); thr = T.coh_null.quantile(.99); G = T[T.coh > thr].copy(); cc = [f'c{i}' for i in range(30)]
G['f_med'] = G[cc].median(axis=1)
pairs = []
for p, g in G.groupby('pair'):
    g = g.sort_values('ts').reset_index(drop=True); X = g[cc].to_numpy()
    for i in range(len(g)):
        for j in range(i + 1, len(g)):
            a, b = g.iloc[i], g.iloc[j]
            ov = min(a.te, b.te) - max(a.ts, b.ts); gap = b.ts - a.te
            shape = np.abs(X[i] - X[j]).mean(); dr = abs(np.log(a.dur / b.dur))
            pairs.append(dict(pair=p, ov=ov, gap=gap, shape=shape, same_shape=(shape < .8) & (dr < .25), dtau=abs(a.tau - b.tau), noise=np.nanmax([abs(a.tau_h1 - a.tau_h2), abs(b.tau_h1 - b.tau_h2)])))
P = pd.DataFrame(pairs)
ref = P[P.same_shape & (P.gap > 0) & (P.gap < .25)]
print(f'REFERENCE one dolphin (same-shape loops <0.25 s apart): n={len(ref)}, delay difference median {ref.dtau.median():.2f} ms, 90th pct {ref.dtau.quantile(.9):.2f} ms')
cut = max(2.0, ref.dtau.quantile(.95)); print(f'-> call two whistles "different places" if their delays differ by > {cut:.2f} ms (95th pct of the one-dolphin reference, min 2 ms)')
sim = P[P.ov > .1]
print(f'\nwhistles overlapping in time (>100 ms): n={len(sim)}; delay differs by >{cut:.1f} ms in {np.mean(sim.dtau > cut):.0%} -> at least two dolphins whistling at once')
ss = P[P.same_shape & (P.ov > .05)]; print(f'SAME-SHAPE whistles overlapping in time: n={len(ss)}; from different places in {np.mean(ss.dtau > cut):.0%} (n={(ss.dtau > cut).sum()})')
sf = P[P.same_shape & (P.gap > .25) & (P.gap < 3)]; print(f'same-shape whistles following within 0.25-3 s: n={len(sf)}; from different places in {np.mean(sf.dtau > cut):.0%} (n={(sf.dtau > cut).sum()})')
df = P[~P.same_shape & (P.gap > .25) & (P.gap < 3)]; print(f'different-shape whistles following within 0.25-3 s: n={len(df)}; from different places in {np.mean(df.dtau > cut):.0%}')
# how many separate whistling positions per window (cluster delays with 2 ms linkage)
k = []
for p, g in G.groupby('pair'):
    s = np.sort(g.tau.to_numpy()); k.append(1 + np.sum(np.diff(s) > cut))
print(f'\ndistinct whistle directions per ~10 s window: median {np.median(k):.0f}, range {min(k)}-{max(k)} (n windows {len(k)})')
P.to_parquet('structure/triang/pairs.parquet')
