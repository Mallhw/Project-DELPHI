# Step 1: confirmed simultaneous identical-window pairs (halves agree <2 ms, |lag| <= 25 ms), saved with file/row ids.
import sys, numpy as np, pandas as pd; sys.path.insert(0, 'structure/triang'); from gcc import load, gcc, SR
from concurrent.futures import ProcessPoolExecutor
if __name__ == '__main__':
    R = pd.read_parquet('structure/triang/gcc.parquet'); R = R[R.kind == 'same window'].reset_index(drop=True); need = {}
    for _, r in R.iterrows(): need.setdefault(r.fa, set()).add(r.ra); need.setdefault(r.fb, set()).add(r.rb)
    with ProcessPoolExecutor(8) as ex: A = {k: v for o in ex.map(load, [(f, sorted(x)) for f, x in need.items()]) for k, v in o.items()}
    keep = []
    for _, r in R.iterrows():
        a = A[(r.fa, r.ra)][0]; b = A[(r.fb, r.rb)][0]; n = min(len(a), len(b)); h = n // 2
        if h < SR: continue
        l1 = gcc(a[:h], b[:h])[0] * 1000; l2 = gcc(a[h:n], b[h:n])[0] * 1000
        if abs(l1 - l2) < 2 and abs(l1) <= 25 and abs(l2) <= 25: keep.append({**r.to_dict(), 'l1': l1, 'l2': l2})
    K = pd.DataFrame(keep); K.to_parquet('structure/triang/confirmed.parquet')
    print(f'confirmed simultaneous pairs: {len(K)} of {len(R)}; total 2-channel audio {K.dur.sum() / 60:.1f} min; by channels/year:'); print(K.groupby(['year', 'ch_a', 'ch_b']).size().to_string())
    print('background-sound delays (ms):', np.round(np.sort((K.l1 + K.l2) / 2), 1).tolist())
