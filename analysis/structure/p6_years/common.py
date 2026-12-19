import numpy as np, pandas as pd
cc = [f'c{i}' for i in range(30)]
F = lambda D: np.c_[np.log2(np.clip(D[cc].to_numpy(), 1, None)) * 6, 4 * np.log(D.dur.to_numpy())]
def noise(D):
    rng = D[cc].max(axis=1) - D[cc].min(axis=1)
    return ((D[cc] < 4.3).mean(axis=1) > .5) | (D.dur < .2) | (rng < .25) | (D[cc].min(axis=1) < 2.5) | (D[cc].max(axis=1) > 16.5)
def labelled():
    W = pd.read_csv('delphi/.claude/worktrees/dates-and-order-breakdown/data/whistles.csv')[['whistle_id', 'recording']]
    L = pd.read_parquet('contour/labelled_contours.parquet').merge(W, left_on='id', right_on='whistle_id')
    return L[~noise(L) & (L.type != 'NSW_2')].reset_index(drop=True)
def upsweep_template():
    B = pd.read_parquet('contour/bout_contours.parquet'); B = B[(B.dur >= .3) & (B.dur <= 1.2)]; return B
