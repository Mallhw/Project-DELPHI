import sys, glob, numpy as np, pandas as pd, soundfile as sf
sys.path.insert(0, 'contour'); from track import track, runs, feat
C = '/Users/matt/Worker/data/delphi-models/cmp_cache'
M = pd.read_parquet(f'{C}/all162k_meta.parquet'); I = pd.read_parquet(f'{C}/all162k_islands.parquet')
print('meta ids sample:', M[M.group != 'labelled 2019–20'].id.head(3).tolist(), '| groups', M.group.unique()[:5])
D = M.merge(I, on='id'); U = D[D.group != 'labelled 2019–20'].copy(); U['bout'] = U.isl.isin([7, 12, 13, 19])
print('\n== A. detections and bout-region events by year/hydrophone ==')
print(U.groupby(['year', 'hydrophone']).bout.agg(n='size', bout_events='sum', share='mean').round(3).to_string())
y21 = U[U.year == 2021]; print(f'2021 overall: {y21.bout.sum()} of {len(y21)} = {y21.bout.mean():.1%} of detections fall in bout regions')
# B. are bout events spread over the year's audio or bunched in a few pieces/shards?
U['shard'] = U.id.str.split('/').str[0] if U.id.str.contains('/').any() else U.id.str.rsplit('_', n=2).str[0]
print('\nid example', U.id.iloc[0], '-> shard key', U.shard.iloc[0])
g = U[U.year == 2021].groupby('shard').bout.agg(['size', 'sum'])
g = g.sort_values('sum', ascending=False); cs = g['sum'].cumsum() / g['sum'].sum()
print(f'== B. 2021 shards: {len(g)}; shards with any bout event: {(g["sum"] > 0).sum()}; shards holding 50% / 90% of bout events: {(cs < .5).sum() + 1} / {(cs < .9).sum() + 1}')
print(g.head(8).to_string())
U.to_parquet('contour/verify_U.parquet')
