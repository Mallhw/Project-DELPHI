import sys, numpy as np, pandas as pd, pyarrow.parquet as pq
from concurrent.futures import ProcessPoolExecutor
sys.path.insert(0, 'contour'); from track import track, runs, feat
cc = [f'c{i}' for i in range(30)]
def work(args):
    shard, rows = args
    d = pq.read_table(f'/Users/matt/Worker/data/delphi-labels/{shard}.parquet', columns=['segment', 't0', 'clip_44k_int16']).to_pandas(); out = []
    for eid, seg, t0, yr, hy, bout in rows:
        x = d[(d.segment == seg) & ((d.t0 - t0).abs() < .06)]
        if not len(x): continue
        y = np.frombuffer(x.iloc[0].clip_44k_int16, np.int16).astype(np.float32) / 32767
        t, fr, snr = track(y, 44100)
        for k, (tt, ff) in enumerate(runs(t, fr, snr)):
            c, du = feat(tt, ff); out.append(dict(ev=eid, year=yr, hyd=hy, bout=bout, k=k, ts=tt[0], te=tt[-1], dur=du, fstd=float(np.std(ff) / 1000), **dict(zip(cc, c))))
    return out
if __name__ == '__main__':
    U = pd.read_parquet('contour/verify_U.parquet')
    S = pd.concat([g.sample(min(3000, len(g)), random_state=6) for _, g in U.groupby(['year', 'hydrophone'])])
    S['seg'] = S.id.str.split('@').str[0]; S['t0'] = S.id.str.split('@').str[1].astype(float)
    print(S.groupby(['year', 'hydrophone']).size().to_string())
    jobs = [(sh, list(zip(g.id, g.seg, g.t0, g.year, g.hydrophone, g.bout))) for sh, g in S.groupby('shard')]
    with ProcessPoolExecutor(10) as ex: R = pd.DataFrame([r for o in ex.map(work, jobs) for r in o])
    S[['id', 'year', 'hydrophone', 'bout', 'isl']].to_parquet('structure/p6_years/sample_events.parquet')
    R.to_parquet('structure/p6_years/contours.parquet'); print('events', len(S), 'contours', len(R), 'events with >=1 contour', R.ev.nunique())
