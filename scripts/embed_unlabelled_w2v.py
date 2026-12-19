"""Embed every detected clip saved by label_unlabelled.py with the lab's dolphin wav2vec2
(dolphinteam/OpenWhistle-Wav2Vec2.0, 44.1 kHz native). Saves layer 4 (best for probing/clustering) and layer 12,
mean-pooled over the frames inside each clip, as float16, one .npz per shard in data/models/w2v_unlabelled/.
Skips shards already done, so it can be stopped and resumed.  Usage: python scripts/embed_unlabelled_w2v.py"""
import glob, time
from pathlib import Path
import numpy as np, pandas as pd, torch
from transformers import Wav2Vec2Model
ROOT = Path(__file__).resolve().parents[1]; OUT = ROOT / 'data/models/w2v_unlabelled'; OUT.mkdir(parents=True, exist_ok=True)
dev = 'mps' if torch.backends.mps.is_available() else ('cuda' if torch.cuda.is_available() else 'cpu')
m = Wav2Vec2Model.from_pretrained('dolphinteam/OpenWhistle-Wav2Vec2.0').to(dev).eval()
META = ['segment', 'year', 'hydrophone', 'seg_start', 't0', 't1', 'det_conf']
for f in sorted(glob.glob(str(ROOT / 'data/labels/*.parquet'))):
    dst = OUT / (Path(f).stem + '.npz')
    if dst.exists(): continue
    t = time.time(); d = pd.read_parquet(f)
    clips = [np.frombuffer(b, np.int16).astype(np.float32)[:441000] / 32767 for b in d.clip_44k_int16]
    E4 = np.zeros((len(clips), 768), np.float16); E12 = np.zeros_like(E4)
    order = list(np.argsort([len(c) for c in clips])); batches, cur = [], []
    for j in order:                                               # batches of <= ~60 s of audio in total
        if cur and (len(cur) + 1) * len(clips[j]) > 60 * 44100: batches.append(cur); cur = []
        cur.append(j)
    if cur: batches.append(cur)
    with torch.no_grad():
        for idx in batches:
            L = max(max(len(clips[j]) for j in idx), 4410); x = np.zeros((len(idx), L), np.float32)
            for k, j in enumerate(idx):
                c = clips[j]; x[k, :len(c)] = (c - c.mean()) / (c.std() + 1e-7)   # Wav2Vec2FeatureExtractor normalisation
            hs = m(torch.tensor(x).to(dev), output_hidden_states=True).hidden_states
            h4, h12 = hs[4].float().cpu().numpy(), hs[12].float().cpu().numpy()
            for k, j in enumerate(idx):
                n = max(1, min(h4.shape[1], len(clips[j]) // 960))                 # frames inside the clip only
                E4[j] = h4[k, :n].mean(0); E12[j] = h12[k, :n].mean(0)
    np.savez(dst, L4=E4, L12=E12, **{c: d[c].to_numpy() for c in META})
    print(f'{Path(f).name}: {len(d)} clips in {time.time() - t:.0f} s', flush=True)
