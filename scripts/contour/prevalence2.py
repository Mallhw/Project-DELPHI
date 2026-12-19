import numpy as np, pandas as pd
cc = [f'c{i}' for i in range(30)]; emb = lambda D: np.c_[D[cc].to_numpy(), 2 * np.log(D.dur.to_numpy())]
B = pd.read_parquet('contour/bout_contours.parquet'); B = B[(B.dur >= .3) & (B.dur <= 1.2)]
Q = pd.read_parquet('contour/ordinary_contours.parquet'); L = pd.read_parquet('contour/labelled_contours.parquet')
tpl = np.median(emb(B), 0); dist = lambda X: np.abs(emb(X) - tpl).mean(1)
dL, dB, dQ = dist(L), dist(B), dist(Q)
for fp in [.01, .02, .05]:
    thr = np.quantile(dL, fp); print(f'\ncut-off letting {fp:.0%} of known 2019-20 whistles through (thr {thr:.2f}): bout whistles caught {np.mean(dB < thr):.0%}')
    print('  share of ordinary whistles matching, by year/hydrophone:', {f'{y} {h[-1]}': f'{v:.1%}' for (y, h), v in pd.Series(dQ < thr).groupby([Q.year.to_numpy(), Q.hyd.to_numpy()]).mean().items()})
    print('  known whistles that pass:', pd.Series(L.type[dL < thr]).value_counts().to_dict())
