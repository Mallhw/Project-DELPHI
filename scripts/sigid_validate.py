import sys, numpy as np, pandas as pd
sys.path.insert(0, 'scripts'); from sigid import sigid
w = pd.read_csv('data/whistles.csv')
print('A) whole recordings'); a = sigid(w, group='recording', t='start_s'); print(a.round(3).to_string())
# B) emulate the unlabelled data: cut each recording into consecutive pieces with lengths drawn from the real segment-length distribution
seg = np.array([11.6,6.8,5.6,13.6,5.6,23.6,8.8,10.0,6.0,5.2,5.6,8.8]); rng = np.random.default_rng(1)
import pyarrow.parquet as pq
L = pq.read_table('data/openwhistle/pretraining/data/train-00000-of-00142.parquet', columns=['duration']).column(0).to_numpy()
parts = []
for rec, g in w.groupby('recording'):
    edges = [0.0]
    while edges[-1] < g.end_s.max() + 1: edges.append(edges[-1] + rng.choice(L))
    p = np.searchsorted(edges, g.start_s.to_numpy(), side='right'); gg = g.copy(); gg['piece'] = rec + '#' + pd.Series(p, index=g.index).astype(str); parts.append(gg)
b = sigid(pd.concat(parts), group='piece', t='start_s'); print('\nB) same whistles, cut into segment-length pieces (median', np.median(L), 's)'); print(b.round(3).to_string())
# alternative nulls for short pieces: shuffle type labels ACROSS pieces (keeps every piece's timing)
from sigid import in_bout
P = pd.concat(parts).reset_index(drop=True); P['year'] = pd.to_datetime(P.date).dt.year; P['day'] = P.date
obs = pd.Series(in_bout(P, 'piece', 'start_s')).groupby(P.type).mean()
def null(by, n=200):
    out = []
    for k in range(n):
        r = np.random.default_rng(k); s = P.copy(); s['type'] = s.groupby(by).type.transform(lambda x: r.permutation(x.to_numpy()))
        out.append(pd.Series(in_bout(s, 'piece', 'start_s')).groupby(s.type).mean())
    return pd.concat(out, axis=1)
res = pd.DataFrame({'n': P.type.value_counts(), 'in_bout': obs})
for by in ['recording', 'day', 'year']:
    N = null(by); res[f'null_{by}'] = N.mean(1); res[f'p_{by}'] = (N.ge(obs, axis=0).sum(1) + 1) / 201
print('\nC) short pieces, labels shuffled across pieces within the same recording / day / year'); print(res.sort_values('n', ascending=False).round(3).to_string())
