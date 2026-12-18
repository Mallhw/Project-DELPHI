# Run the fine-tuned AST whistle-type model on every labelled whistle (unbalanced config) and save class probabilities.
# Usage: python scripts/predict_ast.py [model_dir]   (default data/models/ast_balanced_slowed)
import glob, io, sys, numpy as np, pandas as pd, pyarrow.parquet as pq, soundfile as sf, torch
from pathlib import Path
from transformers import ASTFeatureExtractor, ASTForAudioClassification
ROOT = Path(__file__).resolve().parents[1]
MD = Path(sys.argv[1]) if len(sys.argv) > 1 else ROOT / "data/models/ast_balanced_slowed"
dev = "mps" if torch.backends.mps.is_available() else ("cuda" if torch.cuda.is_available() else "cpu")
fe = ASTFeatureExtractor.from_pretrained(MD); m = ASTForAudioClassification.from_pretrained(MD).to(dev).eval()
names = [m.config.id2label[i] for i in range(m.config.num_labels)]
out = []
for f in sorted(glob.glob(str(ROOT / "data/openwhistle/classification/unbalanced/*.parquet"))):
    t = pq.read_table(f, columns=["whistle_name", "audio"]).to_pylist()
    for i in range(0, len(t), 32):
        b = t[i:i + 32]; ws = []
        for r in b:
            y, sr = sf.read(io.BytesIO(r["audio"]["bytes"])); ws.append((y if y.ndim == 1 else y.mean(1)).astype(np.float32))
        x = fe(ws, sampling_rate=16000, return_tensors="pt").input_values.to(dev)   # "slowed": 44.1 kHz read as 16 kHz
        with torch.no_grad(): p = m(input_values=x).logits.softmax(-1).cpu().numpy()
        out += [dict(whistle_id=r["whistle_name"], **{f"p_{n}": v for n, v in zip(names, pr)}) for r, pr in zip(b, p)]
    print(f, len(out), flush=True)
pd.DataFrame(out).to_csv(MD / "predictions_unbalanced.csv", index=False); print("saved", len(out))
