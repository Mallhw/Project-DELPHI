"""Give every unlabelled whistle a type, using the average vote of the five classifiers."""
import glob, sys
from pathlib import Path
import numpy as np, pandas as pd, torch
sys.path.insert(0, str(Path(__file__).parent))
from train_classifier import CLASSES, DATA, DEV, Net, OUT, predict

nets = []
for k in range(5):
    n = Net(len(CLASSES)).to(DEV); n.load_state_dict(torch.load(OUT / f"net{k}.pt", map_location=DEV)); nets.append(n.eval())
out = []
for f in sorted(glob.glob(str(OUT / "events/*.parquet"))):
    e = pd.read_parquet(f); A = np.load(f.replace(".parquet", ".npy")).astype("f4") / 255
    P = np.mean([predict(n, A) for n in nets], 0)
    k = e.kind == "whistle"; p = P[e.pic[k].astype(int)]
    e.loc[k, "type"] = np.array(CLASSES)[p.argmax(1)]; e.loc[k, "conf"] = p.max(1)
    out.append(e)
e = pd.concat(out, ignore_index=True); e.to_parquet(OUT / "events_all.parquet")
w = e[e.kind == "whistle"]
print(len(w), "whistles,", (e.kind == "burst").sum(), "bursts")
print("confident (>=0.8):", (w.conf >= .8).mean().round(2))
for t in (0, .8, .9):
    print(f"\nconfidence >= {t}"); print(pd.crosstab(w.type[w.conf >= t], w.year, normalize="columns").round(3).to_string()); 
print(w.groupby("year").size().to_dict())
