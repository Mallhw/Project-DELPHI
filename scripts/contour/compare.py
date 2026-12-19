import sys, io, glob, numpy as np, pandas as pd, pyarrow.parquet as pq, soundfile as sf
sys.path.insert(0, 'contour'); from track import track, runs, feat
W = pd.read_csv('delphi/.claude/worktrees/dates-and-order-breakdown/data/whistles.csv')[['whistle_id', 'type']]
lab = []
for f in sorted(glob.glob('/Users/matt/Worker/data/openwhistle/classification/unbalanced/*.parquet')):
    for r in pq.read_table(f, columns=['whistle_name', 'audio']).to_pylist():
        y, sr = sf.read(io.BytesIO(r['audio']['bytes']), dtype='float32'); y = y if y.ndim == 1 else y.mean(1)
        R = runs(*track(y, sr))
        if R: tt, ff = max(R, key=lambda z: z[0][-1] - z[0][0]); x, d = feat(tt, ff); lab.append(dict(id=r['whistle_name'], dur=d, **{f'c{i}': v for i, v in enumerate(x)}))
L = pd.DataFrame(lab).merge(W, left_on='id', right_on='whistle_id'); L.to_parquet('contour/labelled_contours.parquet')
bout = []
for w in sorted(glob.glob('/Users/matt/Worker/data/delphi-models/maps/bouts/bout_*.wav')):
    y, sr = sf.read(w, dtype='float32')
    for k, (tt, ff) in enumerate(runs(*track(y, sr))):
        x, d = feat(tt, ff); bout.append(dict(id=f"{w.split('/')[-1][:-4]}#{k}", dur=d, **{f'c{i}': v for i, v in enumerate(x)}))
B = pd.DataFrame(bout); B.to_parquet('contour/bout_contours.parquet')
print('labelled contours', len(L), 'of', len(W), '| bout whistles', len(B), 'from', B.id.str.split('#').str[0].nunique(), 'events')
