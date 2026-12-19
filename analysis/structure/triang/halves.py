import sys, numpy as np, pandas as pd; sys.path.insert(0, 'structure/triang'); from gcc import load, gcc, SR
from concurrent.futures import ProcessPoolExecutor
def work(args):
    f, rows = args; return load((f, rows))
if __name__ == '__main__':
    R = pd.read_parquet('structure/triang/gcc.parquet'); need = {}
    for _, r in R.iterrows(): need.setdefault(r.fa, set()).add(r.ra); need.setdefault(r.fb, set()).add(r.rb)
    with ProcessPoolExecutor(8) as ex: A = {k: v for o in ex.map(work, [(f, sorted(x)) for f, x in need.items()]) for k, v in o.items()}
    out = []
    for _, r in R.iterrows():
        a = A[(r.fa, r.ra)][0]; b = A[(r.fb, r.rb)][0]; n = min(len(a), len(b)); h = n // 2
        if h < SR: continue
        l1, p1 = gcc(a[:h], b[:h]); l2, p2 = gcc(a[h:n], b[h:n]); out.append(dict(kind=r.kind, d=abs(l1 - l2) * 1000, l1=l1 * 1000, l2=l2 * 1000, p=min(p1, p2)))
    H = pd.DataFrame(out); H.to_parquet('structure/triang/halves.parquet')
    print('lag agreement between the two halves of each pair (|lag1 - lag2|):')
    for k, g in H.groupby('kind'):
        print(f'  {k:12s} n={len(g)}: within 0.5 ms {np.mean(g.d < .5):.1%}, within 2 ms {np.mean(g.d < 2):.1%}, within 10 ms {np.mean(g.d < 10):.1%}; |lag| < 30 ms in both halves {np.mean((g.l1.abs() < 30) & (g.l2.abs() < 30)):.1%}')
    print(f'chance: within 2 ms ≈ {4 / 400:.1%} if lags were uniform over ±200 ms (ignoring the excluded ±0.2 ms)')
    S = H[(H.kind == 'same window') & (H.d < 2)]; print('identical-window pairs whose halves agree (lag ms):', S[['l1', 'l2']].round(2).values.tolist()[:20])
