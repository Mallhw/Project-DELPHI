import glob, numpy as np, pandas as pd, pyarrow.parquet as pq
rows = []
for f in sorted(glob.glob('/Users/matt/Worker/data/openwhistle/pretraining/data/*.parquet')):
    t = pq.read_table(f, columns=['start_time', 'end_time', 'year', 'hydrophone']).to_pandas(); t['file'] = f.split('/')[-1]; t['row'] = np.arange(len(t)); rows.append(t)
M = pd.concat(rows, ignore_index=True); M.to_parquet('structure/triang/meta.parquet'); print(len(M), 'pieces')
for y in [2023, 2024]:
    Y = M[M.year == y]; print(f'\n{y}:', Y.hydrophone.value_counts().to_dict())
    k = Y.assign(k=Y.start_time.round(1).astype(str) + '-' + Y.end_time.round(1).astype(str)).groupby('k').hydrophone.nunique()
    print(f'  identical (start,end) windows shared by 2+ channels: {(k > 1).sum()} of {len(k)} distinct windows')
    print(f'  start_time range by channel:', Y.groupby('hydrophone').start_time.agg(['min', 'max']).round(0).to_dict('index'))
    # overlapping windows across channels (interval overlap >= 3 s)
    chans = sorted(Y.hydrophone.unique()); n = 0
    for i in range(len(chans)):
        for j in range(i + 1, len(chans)):
            A, B = Y[Y.hydrophone == chans[i]], Y[Y.hydrophone == chans[j]]
            ov = np.minimum(A.end_time.to_numpy()[:, None], B.end_time.to_numpy()[None]) - np.maximum(A.start_time.to_numpy()[:, None], B.start_time.to_numpy()[None])
            c = (ov >= 3).sum(); n += c; print(f'  {chans[i]} x {chans[j]}: pairs with >=3 s time overlap: {c} (out of {len(A) * len(B)})')
# how many pieces within one channel overlap each other in time? (if many, there are many separate recordings restarting at 0)
for (y, h), g in M[M.year.isin([2023, 2024])].groupby(['year', 'hydrophone']):
    s = np.sort(g.start_time.to_numpy()); print(f'{y} {h}: {len(g)} pieces, start_time median {np.median(s):.0f} s, max {s.max():.0f} s')
