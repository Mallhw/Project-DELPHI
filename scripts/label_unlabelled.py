# Label the unlabelled OpenWhistle audio (pretraining set, 2019-2024) in two stages:
#   1. the OpenWhistle authors' VGG16 whistle detector on non-overlapping 0.4 s windows (their settings and threshold 0.5);
#      adjacent positive windows are merged into one "event";
#   2. our fine-tuned AST (scripts/finetune_ast.py) classifies each event, fed "slowed" exactly as in training
#      (96 kHz -> 44.1 kHz, then read as 16 kHz).
# Needs: data/openwhistle/pretraining (download_openwhistle.py pretraining), data/models/ast_balanced_slowed, and the
# authors' code:  git clone https://github.com/sumbre-lab/OpenWhistle ext/OpenWhistle
# Writes one parquet per input shard to data/labels/ (event times, detector confidence, AST class probabilities,
# and the event clip at 44.1 kHz as int16 bytes); (skips shards already done, so it can be stopped and resumed).
# Usage: python scripts/label_unlabelled.py [--limit-shards N]
import io, sys, time, argparse
from pathlib import Path
import numpy as np, pandas as pd, pyarrow.parquet as pq, soundfile as sf, torch, torchaudio
ROOT = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(ROOT / "ext/OpenWhistle/cnn"))
from inference import load_inference_model, predict_batch                        # authors' code
from utils.model import build_spectrogram_plan, make_spectrogram_batch
from huggingface_hub import hf_hub_download
from transformers import ASTFeatureExtractor, ASTForAudioClassification

ap = argparse.ArgumentParser(); ap.add_argument("--limit-shards", type=int, default=0); args = ap.parse_args()
dev = "mps" if torch.backends.mps.is_available() else ("cuda" if torch.cuda.is_available() else "cpu")
ckpt = hf_hub_download("dolphinteam/OpenWhistle-CNN-VGG16", "model_vgg_final_best.pt")
det = load_inference_model(Path(ckpt), cpu_only=(dev == "cpu"))
SC = det.spectrogram_config; FS = SC.target_fs; WIN = round(SC.sliding_window * FS); plan = build_spectrogram_plan(FS, SC)
MD = ROOT / "data/models/ast_balanced_slowed"
fe = ASTFeatureExtractor.from_pretrained(MD); ast = ASTForAudioClassification.from_pretrained(MD).to(dev).eval()
NAMES = [ast.config.id2label[i] for i in range(ast.config.num_labels)]
OUT = ROOT / "data/labels"; OUT.mkdir(parents=True, exist_ok=True)
shards = sorted((ROOT / "data/openwhistle/pretraining/data").glob("*.parquet"))
if args.limit_shards: shards = shards[:args.limit_shards]

def detect(audio):
    n = len(audio) // WIN
    if n == 0: return np.zeros(0)
    imgs, _ = make_spectrogram_batch(audio, FS, 0, n, SC, plan)
    return np.concatenate([predict_batch(det, imgs[i:i + 128]) for i in range(0, len(imgs), 128)])

def events(scores, thr=0.5):
    pos = scores >= thr; out = []; i = 0
    while i < len(pos):
        if pos[i]:
            j = i
            while j + 1 < len(pos) and pos[j + 1]: j += 1
            out.append((i, j + 1, float(scores[i:j + 1].max()))); i = j + 1
        else: i += 1
    return out

for shard in shards:
    dst = OUT / (shard.stem + ".parquet")
    if dst.exists(): continue
    t0 = time.time(); pf = pq.ParquetFile(shard); rows = []
    for rg in range(pf.num_row_groups):
        tb = pf.read_row_group(rg).to_pylist()
        for k, r in enumerate(tb):
            y, sr = sf.read(io.BytesIO(r["audio"]["bytes"]), dtype="float32")
            y = y if y.ndim == 1 else y[:, 0]
            if sr != FS: y = torchaudio.functional.resample(torch.tensor(y), sr, FS).numpy()
            seg = f"{shard.stem}/{rg}/{k}"
            for a, b, conf in events(detect(y)):
                rows.append(dict(segment=seg, year=r["year"], hydrophone=r["hydrophone"], seg_start=r["start_time"],
                                 t0=a * SC.sliding_window, t1=b * SC.sliding_window, det_conf=conf,
                                 clip=y[a * WIN:b * WIN]))
    # classify all events of this shard with AST ("slowed": 96 kHz -> 44.1 kHz, read as 16 kHz)
    for i in range(0, len(rows), 32):
        b = rows[i:i + 32]
        ws = [torchaudio.functional.resample(torch.tensor(r["clip"]), FS, 44100).numpy() for r in b]
        x = fe(ws, sampling_rate=16000, return_tensors="pt").input_values.to(dev)
        with torch.no_grad(): p = ast(input_values=x).logits.softmax(-1).cpu().numpy()
        for r, pr, wv in zip(b, p, ws):
            r.update({f"p_{n}": float(v) for n, v in zip(NAMES, pr)}); del r["clip"]
            r["clip_44k_int16"] = (np.clip(wv, -1, 1) * 32767).astype(np.int16).tobytes()   # kept so a better model can relabel fast
    pd.DataFrame(rows).to_parquet(dst)
    print(f"{shard.name}: {len(rows)} events in {time.time() - t0:.0f} s", flush=True)
