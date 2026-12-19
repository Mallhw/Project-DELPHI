import sys, numpy as np, pandas as pd, pyarrow.parquet as pq
from concurrent.futures import ProcessPoolExecutor
sys.path.insert(0, 'contour'); from track import track, runs, feat
cc = [f'c{i}' for i in range(30)]; emb = lambda C, d: np.r_[C, 2 * np.log(d)]
def work(args):
    shard, rows = args
    d = pq.read_table(f'/Users/matt/Worker/data/delphi-labels/{shard}.parquet', columns=['segment', 't0', 'clip_44k_int16']).to_pandas(); out = []
    for gid, seg, t0 in rows:
        x = d[(d.segment == seg) & ((d.t0 - t0).abs() < .06)]
        if not len(x): continue
        y = np.frombuffer(x.iloc[0].clip_44k_int16, np.int16).astype(np.float32) / 32767
        for k, (tt, ff) in enumerate(runs(*track(y, 44100))):
            c, du = feat(tt, ff); out.append(dict(gid=gid, ev=f'{seg}@{t0}', k=k, ts=tt[0], te=tt[-1], dur=du, **dict(zip(cc, c))))
    return out
if __name__ == '__main__':
    U = pd.read_parquet('contour/verify_U.parquet'); rng = 0; S = []
    for name, q in [('bout 2021 ch0', (U.year == 2021) & U.bout), ('bout 2020 ch0', (U.year == 2020) & U.bout), ('bout 2023 ch0', (U.year == 2023) & U.bout & (U.hydrophone == 'channel_0')),
                    ('other 2021 ch0', (U.year == 2021) & ~U.bout), ('other 2020 ch0', (U.year == 2020) & ~U.bout), ('other 2019 ch0', (U.year == 2019) & ~U.bout)]:
        s = U[q].sample(min(150, q.sum()), random_state=rng).assign(gid=name); S.append(s)
    S = pd.concat(S); S['seg'] = S.id.str.split('@').str[0]; S['t0'] = S.id.str.split('@').str[1].astype(float)
    jobs = [(sh, list(zip(g.gid, g.seg, g.t0))) for sh, g in S.groupby('shard')]
    with ProcessPoolExecutor(10) as ex: R = pd.DataFrame([r for out in ex.map(work, jobs) for r in out])
    R.to_parquet('contour/verify_R.parquet'); print('events sampled', S.gid.value_counts().to_dict()); print('contours', len(R))
