# Dolphin wav2vec2 (layer 4) embeddings for all 8,354 labelled whistles + a per-year sample of unlabelled detections.
import io, glob, numpy as np, pandas as pd, pyarrow.parquet as pq, soundfile as sf, torch
from transformers import Wav2Vec2Model
dev = 'mps'; m = Wav2Vec2Model.from_pretrained('dolphinteam/OpenWhistle-Wav2Vec2.0').to(dev).eval()
rows, clips = [], []
for f in sorted(glob.glob('/Users/matt/Worker/data/openwhistle/classification/unbalanced/*.parquet')):
    for r in pq.read_table(f, columns=['whistle_name', 'audio']).to_pylist():
        y, sr = sf.read(io.BytesIO(r['audio']['bytes']), dtype='float32'); clips.append(y if y.ndim == 1 else y.mean(1))
        rows.append(dict(id=r['whistle_name'], source='labelled'))
U = []
for f in sorted(glob.glob('/Users/matt/Worker/data/delphi-labels/*.parquet'))[:-1]:      # skip the newest (may still be writing)
    try: U.append(pd.read_parquet(f).assign(shard=f.split('/')[-1]))
    except Exception: pass
U = pd.concat(U, ignore_index=True)
U = pd.concat([g.sample(min(len(g), 2500), random_state=0) for _, g in U.groupby('year')], ignore_index=True)
for r in U.itertuples():
    clips.append(np.frombuffer(r.clip_44k_int16, np.int16).astype(np.float32) / 32767)
    rows.append(dict(id=f'{r.segment}@{r.t0:.1f}', source='unlabelled', year=r.year, hydrophone=r.hydrophone, det_conf=r.det_conf))
print(len(rows), 'clips', pd.DataFrame(rows).groupby(['source']).size().to_dict(), flush=True)
clips = [c[:441000] for c in clips]                                                  # cap at 10 s
print('clip length s: median', np.median([len(c) for c in clips]) / 44100, 'max', max(len(c) for c in clips) / 44100, flush=True)
order = list(np.argsort([len(c) for c in clips])); E = np.zeros((len(clips), 768), np.float32); batches, cur = [], []
for j in order:                                                                      # batches of <= ~60 s of audio in total
    if cur and (len(cur) + 1) * len(clips[j]) > 60 * 44100: batches.append(cur); cur = []
    cur.append(j)
batches.append(cur)
with torch.no_grad():
    for bi, idx in enumerate(batches):
        L = max(max(len(clips[j]) for j in idx), 4410); x = np.zeros((len(idx), L), np.float32)
        for k, j in enumerate(idx):
            c = clips[j]; c = (c - c.mean()) / (c.std() + 1e-7); x[k, :len(c)] = c         # same normalisation as the feature extractor
        h = m(torch.tensor(x).to(dev), output_hidden_states=True).hidden_states[4].cpu().numpy()
        for k, j in enumerate(idx):
            n = max(1, min(h.shape[1], len(clips[j]) // 960)); E[j] = h[k, :n].mean(0)     # pool only frames inside the clip
        if bi % 100 == 0: print(bi, len(batches), flush=True)
D = pd.DataFrame(rows); D.to_parquet('/Users/matt/Worker/data/delphi-models/cmp_cache/all_meta.parquet'); np.save('/Users/matt/Worker/data/delphi-models/cmp_cache/all_w2v_L4.npy', E); print('done')
