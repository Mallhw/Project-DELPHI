# Is there a global playback-speed (sample-rate) mismatch per year? Scale the labelled 2019-20 repertoire by s
# (pitch x s, duration / s) and find s that best matches each year's ordinary (non-bout) whistles.
import sys, glob, numpy as np, pandas as pd, pyarrow.parquet as pq
sys.path.insert(0, 'contour'); from track import track, runs, feat
from sklearn.neighbors import NearestNeighbors
from concurrent.futures import ProcessPoolExecutor
def work(args):
    shard, g = args; d = pq.read_table(f'/Users/matt/Worker/data/delphi-labels/{shard}.parquet', columns=['segment', 't0', 'clip_44k_int16']).to_pandas().set_index(['segment']); out = []
    for r in g.itertuples():
        x = d.loc[[r.seg]]; x = x[(x.t0 - r.t0).abs() < .06]
        if not len(x): continue
        y = np.frombuffer(x.clip_44k_int16.iloc[0], np.int16).astype(np.float32) / 32767
        for tt, ff in runs(*track(y)):
            c, du = feat(tt, ff)
            if .2 <= du <= 1.5: out.append(dict(year=r.year, hyd=r.hydrophone, dur=du, **{f'c{i}': v for i, v in enumerate(c)}))
    return out

if __name__ == '__main__':
    C = '/Users/matt/Worker/data/delphi-models/cmp_cache'; M = pd.read_parquet(f'{C}/all162k_meta.parquet'); M['isl'] = pd.read_parquet(f'{C}/all162k_islands.parquet').isl.to_numpy()
    U = M[(M.year > 0) & ~M.isl.isin([7, 12, 13, 19, 8, 14, 15, 17, 27, 28, 11, 16])]           # ordinary whistles: drop bouts, fragments, burst artefacts
    pick = pd.concat([g.sample(min(len(g), 700), random_state=0) for _, g in U.groupby(U.year.astype(str) + U.hydrophone)])
    pick['seg'] = pick.id.str.split('@').str[0]; pick['t0'] = pick.id.str.split('@').str[1].astype(float); pick['shard'] = pick.seg.str.split('/').str[0]
    with ProcessPoolExecutor(8) as ex: rows = [z for o in ex.map(work, list(pick.groupby('shard'))) for z in o]
    Q = pd.DataFrame(rows); Q.to_parquet('contour/ordinary_contours.parquet'); print('ordinary whistles traced', Q.groupby(['year', 'hyd']).size().to_dict())
    L = pd.read_parquet('contour/labelled_contours.parquet'); cc = [f'c{i}' for i in range(30)]
    def emb(c, d): return np.c_[c, 2 * np.log(d)]
    S = np.round(np.arange(.6, 1.31, .025), 3); res = {}
    for (yr, hy), g in Q.groupby(['year', 'hyd']):
        if len(g) < 100: continue
        xq = emb(g[cc].to_numpy(), g.dur.to_numpy()); res[f'{yr} {hy[-1]}'] = [np.median(NearestNeighbors(n_neighbors=1).fit(emb(L[cc].to_numpy() * s, L.dur.to_numpy() / s)).kneighbors(xq)[0]) for s in S]
    R = pd.DataFrame(res, index=S); print('\nbest speed factor per group (1.00 = no mismatch):'); print({k: float(R[k].idxmin()) for k in R}); print('\nmedian NN distance at s=1.0 vs at best s:'); print({k: (round(R[k].loc[1.0], 2), round(R[k].min(), 2)) for k in R})
    # the bout whistles on the same scan
    B = pd.read_parquet('contour/bout_contours.parquet'); B = B[(B.dur >= .3) & (B.dur <= 1.2)]; xb = emb(B[cc].to_numpy(), B.dur.to_numpy())
    rb = [np.median(NearestNeighbors(n_neighbors=1).fit(emb(L[cc].to_numpy() * s, L.dur.to_numpy() / s)).kneighbors(xb)[0]) for s in S]; R['bouts 2021'] = rb
    print('bout whistles: best s', float(S[np.argmin(rb)]), '| dist at 1.0', round(rb[list(S).index(1.0)], 2), 'at best', round(min(rb), 2)); R.to_csv('contour/speed_scan.csv')
