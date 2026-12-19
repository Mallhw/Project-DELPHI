# Plan 4: who answers whom, how fast; and copying (two whistles of the SAME type overlapping in time = two animals).
import sys, numpy as np, pandas as pd; sys.path.insert(0, 'structure'); from common import load
rng = np.random.default_rng(0); W = load(); cc = [f'c{i}' for i in range(30)]
T = W[W.prev_type.notna() & (W.gap <= 10) & (W.prev_type != W.type) & ~W.overlap].copy()
print(f'different-type, non-overlapping transitions within 10 s: {len(T)}; median gap {T.gap.median():.2f} s')
# latency per pair vs latency of all switches in the same recording (permute B labels within recording)
pairs = T.groupby(['prev_type', 'type']).gap.agg(['size', 'median']); pairs = pairs[pairs['size'] >= 15]
lat = {k: [] for k in pairs.index}; g = T.groupby('recording').indices; gaps = T.gap.to_numpy(); A = T.prev_type.to_numpy(); B = T.type.to_numpy()
for _ in range(500):
    Bp = B.copy()
    for ix in g.values(): Bp[ix] = B[rng.permutation(ix)]
    d = pd.DataFrame(dict(a=A, b=Bp, gap=gaps)).groupby(['a', 'b']).gap.median()
    for k in lat: lat[k].append(d.get(k, np.nan))
pairs['null_median'] = [np.nanmean(lat[k]) for k in pairs.index]; pairs['p_faster'] = [(np.sum(np.array(lat[k]) <= m) + 1) / 501 for k, m in zip(pairs.index, pairs['median'])]
pairs['p_slower'] = [(np.sum(np.array(lat[k]) >= m) + 1) / 501 for k, m in zip(pairs.index, pairs['median'])]
print('\nresponse latency by pair (median gap, s) vs same-recording expectation; showing p<0.05 either way'); x = pairs[(pairs.p_faster < .05) | (pairs.p_slower < .05)].round(3)
print(x.sort_values('p_faster').to_string())
# Neo -> Dana: is it a two-part call?
nd = T[(T.prev_type == 'SW_Neo') & (T.type == 'SW_Dana')]; print(f'\nNeo->Dana: n={len(nd)}, gap median {nd.gap.median():.2f} s, IQR {nd.gap.quantile(.25):.2f}-{nd.gap.quantile(.75):.2f}, share <0.3 s {np.mean(nd.gap < .3):.0%} (all switches: {np.mean(T.gap < .3):.0%})')
dn = T[(T.prev_type == 'SW_Dana') & (T.type == 'SW_Neo')]; print(f'Dana->Neo: n={len(dn)}, gap median {dn.gap.median():.2f} s')
Ov = W[W.overlap & W.prev_type.notna()]
print(f'\n== overlaps (a whistle starting before an earlier one has ended): {len(Ov)} of {len(W)} ==')
# expected same-type share among overlaps: two different animals overlapping, chance their types match, using recording type mix
same = (Ov.type == Ov.prev_type)
exp_same = []
for _ in range(500):
    s = 0
    for rec, o in Ov.groupby('recording'):
        pool = W[W.recording == rec].type.to_numpy(); s += np.sum(o.prev_type.to_numpy() == rng.choice(pool, len(o)))
    exp_same.append(s)
print(f'same-type overlaps (candidate copying / matching): {same.sum()} observed vs {np.mean(exp_same):.0f} if the overlapping caller picked a type at random from that recording; vs 0 if no copying')
print(Ov[same].type.value_counts().to_string())
lag = (Ov.start_s - Ov.prev_start)[same]; print(f'start-to-start lag of same-type overlaps: median {lag.median():.2f} s, share < 0.05 s (possible echo / double label): {np.mean(lag < .05):.0%}')
# are matched (overlapping same-type) copies shaped differently from ordinary repeats? contour distance to the overlapped whistle
P = W.copy(); P['pid'] = P.groupby('recording').whistle_id.shift()
cpy = P[P.overlap & (P.type == P.prev_type)].dropna(subset=['c0']); rep = P[~P.overlap & (P.type == P.prev_type) & (P.gap < 2)].dropna(subset=['c0'])
Cm = W.set_index('whistle_id')[cc + ['dur']]
def dpair(D): 
    D = D[D.pid.isin(Cm.index)]; a = D[cc].to_numpy(); b = Cm.loc[D.pid, cc].to_numpy(); return np.nanmean(np.abs(a - b), 1)
dc, dr = dpair(cpy), dpair(rep)
print(f'contour difference to the preceding same-type whistle: overlapping (copy?) {np.nanmedian(dc):.2f} kHz (n={np.sum(~np.isnan(dc))}) vs non-overlapping repeat <2 s {np.nanmedian(dr):.2f} kHz (n={np.sum(~np.isnan(dr))})')
