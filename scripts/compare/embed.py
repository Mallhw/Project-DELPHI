# Frozen embeddings for the 3,000 OpenWhistle benchmark clips (same clips/order as the AST probe cache).
# Each model gets the 44.1 kHz clip "slowed" so 22 kHz lands at its Nyquist: read-as-32k for Perch, read-as-16k for ESP models;
# the dolphin wav2vec2 takes 44.1 kHz natively.  Usage: python embed.py perch|effnet|beats|w2v
import sys, io, glob, numpy as np, pandas as pd, pyarrow.parquet as pq, soundfile as sf, torch
which = sys.argv[1]; OUT = f'/Users/matt/Worker/data/delphi-models/cmp_cache/{which}.npz'
import os; os.makedirs(os.path.dirname(OUT), exist_ok=True)
M = pd.read_csv('/Users/matt/Worker/data/delphi-models/ast_probe_cache/meta.csv')
A = {}
for f in glob.glob('/Users/matt/Worker/data/openwhistle/classification/balanced/*.parquet'):
    for r in pq.read_table(f, columns=['whistle_name', 'audio']).to_pylist(): A[r['whistle_name']] = r['audio']['bytes']
def clip(name):
    y, sr = sf.read(io.BytesIO(A[name]), dtype='float32'); assert sr == 44100
    return y if y.ndim == 1 else y.mean(1)
clips = [clip(n) for n in M.whistle]; feats = {}
dev = 'mps' if torch.backends.mps.is_available() else 'cpu'
if which == 'perch':
    import onnxruntime as ort; from huggingface_hub import hf_hub_download
    s = ort.InferenceSession(hf_hub_download('justinchuby/Perch-onnx', 'perch_v2.onnx'), providers=['CPUExecutionProvider'])
    E, P = [], []
    for i in range(0, len(clips), 16):
        b = clips[i:i + 16]; x = np.zeros((len(b), 160000), np.float32)
        for j, y in enumerate(b): y = y[:160000]; x[j, :len(y)] = y          # 44.1k samples read as 32 kHz (1.38x slower)
        emb, sp = s.run(['embedding', 'spatial_embedding'], {'inputs': x})
        E.append(emb)
        for j, y in enumerate(b):
            n = int(np.clip(np.ceil(len(y) / 32000 / 0.3125), 1, 16))   # frames that contain the whistle (16 frames per 5 s)
            P.append(sp[j, :n].mean((0, 1)))
    feats = {'perch_default': np.concatenate(E), 'perch_whistle_frames': np.stack(P)}
else:
    if which == 'w2v':
        from transformers import Wav2Vec2Model, Wav2Vec2FeatureExtractor
        fe = Wav2Vec2FeatureExtractor.from_pretrained('dolphinteam/OpenWhistle-Wav2Vec2.0')
        m = Wav2Vec2Model.from_pretrained('dolphinteam/OpenWhistle-Wav2Vec2.0').to(dev).eval()
        def run(y):
            x = fe(y, sampling_rate=44100, return_tensors='pt').input_values.to(dev)
            hs = m(x, output_hidden_states=True).hidden_states
            return {f'w2v_L{k}': h[0].mean(0) for k, h in enumerate(hs)}
    else:
        from avex import load_model
        m = load_model({'effnet': 'esp_aves2_effnetb0_all', 'beats': 'esp_aves2_sl_beats_all'}[which], device=dev, return_features_only=True).eval()
        if which == 'beats':
            names = ['backbone.post_extract_proj'] + [f'backbone.encoder.layers.{k}.fc2' for k in range(12)]
            m.register_hooks_for_layers(names)
            def run(y):
                out = m.extract_embeddings(torch.tensor(y)[None].to(dev), aggregation='none')
                return {f'beats_L{k}': o.reshape(-1, o.shape[-1]).mean(0) for k, o in enumerate(out)}
        else:
            def run(y):
                fm = m(torch.tensor(y)[None].to(dev))[0]                   # (1280, freq, time)
                return {'effnet_mean': fm.mean((1, 2)), 'effnet_meanmax': torch.cat([fm.mean((1, 2)), fm.amax((1, 2))])}
    rows = []
    with torch.no_grad():
        for k, y in enumerate(clips):
            if len(y) < 4410: y = np.pad(y, (0, 4410 - len(y)))
            rows.append({a: v.float().cpu().numpy() for a, v in run(y).items()})   # ESP models: 44.1k samples read as 16 kHz
            if k % 500 == 0: print(which, k, flush=True)
    feats = {a: np.stack([r[a] for r in rows]) for a in rows[0]}
np.savez(OUT, **feats); print(which, 'done', {a: v.shape for a, v in feats.items()})
