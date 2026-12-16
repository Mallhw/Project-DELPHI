"""Train a whistle-type classifier on the labelled clips; tested on recordings it never saw.

    python analysis/train_classifier.py <data folder>
"""
import glob, io, sys
from pathlib import Path
import numpy as np, pandas as pd, pyarrow.parquet as pq, soundfile as sf, torch
from torch import nn
from sklearn.metrics import confusion_matrix, f1_score
sys.path.insert(0, str(Path(__file__).parent))
from common import *
from sounds import patch, BANDS, FRAMES

DATA = Path(sys.argv[1]); OUT = DATA / "derived"; OUT.mkdir(exist_ok=True)
CLASSES = TYPES[:8] + ["other", "noise"]   # the two rare non-signature types are pooled: too few to learn
DEV = "mps" if torch.backends.mps.is_available() else "cpu"


def load():
    X, Y = [], []
    w = whistles().set_index("whistle_id")
    ids = []
    for f in sorted(glob.glob(str(DATA / "openwhistle/classification/unbalanced/*.parquet"))):
        for b in pq.ParquetFile(f).iter_batches(128, columns=["whistle_name", "audio"]):
            for r in b.to_pylist():
                y, sr = sf.read(io.BytesIO(r["audio"]["bytes"]), dtype="float32")
                X.append(patch(y, sr)); ids.append(r["whistle_name"])
    m = w.loc[ids].reset_index()
    noise, rec = [], []
    for f in sorted(glob.glob(str(DATA / "openwhistle/cnn/**/*.parquet"), recursive=True))[::2]:
        for b in pq.ParquetFile(f).iter_batches(256, columns=["label", "audio", "recording"]):
            for r in b.to_pylist()[::12]:
                if r["label"] == 0:
                    y, sr = sf.read(io.BytesIO(r["audio"]["bytes"]), dtype="float32")
                    noise.append(patch(y, sr)); rec.append(r["recording"])
    return X, m, noise, rec


class Net(nn.Module):
    def __init__(s, k):
        super().__init__()
        L, c = [], 1
        for o in (24, 48, 96, 128):
            L += [nn.Conv2d(c, o, 3, padding=1), nn.BatchNorm2d(o), nn.ReLU(), nn.MaxPool2d(2)]; c = o
        # keep the pitch axis (4 rows): what pitch a sound is at matters, when it happens in the window does not
        s.f = nn.Sequential(*L); s.h = nn.Sequential(nn.Dropout(.4), nn.Linear(128 * 4 * 2, 128), nn.ReLU(), nn.Dropout(.3), nn.Linear(128, k))

    def forward(s, x):
        z = s.f(x); return s.h(torch.cat([z.mean(3), z.amax(3)], 1).flatten(1))


def place(p, rng, train):
    """Centre in the window; in training also trim the ends at random, since other detectors cut whistles elsewhere."""
    if train:
        n = p.shape[1]; a = int(rng.uniform(0, .25) * n) if rng.random() < .5 else 0; b = int(rng.uniform(0, .25) * n) if rng.random() < .5 else 0
        p = p[:, a:n - b]
    p = p[:, :FRAMES]; o = (FRAMES - p.shape[1]) // 2
    if train: o = int(np.clip(o + rng.integers(-20, 21), 0, FRAMES - p.shape[1]))
    q = np.zeros((BANDS, FRAMES), "f4"); q[:, o:o + p.shape[1]] = p / 255.
    if train:
        q = np.roll(q, rng.integers(-1, 2), 0) * rng.uniform(.5, 1.3) + rng.normal(0, rng.uniform(0, .08), q.shape)
    return q.clip(0, 1.5).astype("f4")


def fit(X, y, tr, epochs=22, seed=0):
    torch.manual_seed(seed); rng = np.random.default_rng(seed); net = Net(len(CLASSES)).to(DEV)
    cnt = np.bincount(y[tr], minlength=len(CLASSES)); prob = 1 / np.sqrt(cnt[y[tr]]); prob /= prob.sum()
    opt = torch.optim.AdamW(net.parameters(), 2e-3, weight_decay=1e-2); steps = len(tr) // 128
    sch = torch.optim.lr_scheduler.OneCycleLR(opt, 3e-3, total_steps=epochs * steps)
    for _ in range(epochs):
        net.train()
        for _ in range(steps):
            i = rng.choice(tr, 128, p=prob); xb = torch.tensor(np.stack([place(X[j], rng, True) for j in i]))[:, None].to(DEV)
            loss = nn.functional.cross_entropy(net(xb), torch.tensor(y[i]).to(DEV), label_smoothing=.05); opt.zero_grad(); loss.backward(); opt.step(); sch.step()
    return net.eval()


@torch.no_grad()
def predict(net, A):
    return np.concatenate([torch.softmax(net(torch.tensor(A[i:i + 512])[:, None].to(DEV)), 1).cpu().numpy() for i in range(0, len(A), 512)])


if __name__ == "__main__":
    X, m, N, nrec = load()
    y = np.array([CLASSES.index(t) if t in CLASSES else 8 for t in m.type] + [9] * len(N)); rec = np.array(list(m.recording) + nrec); X = X + N
    print(len(m), "whistles", len(N), "noise")
    groups = pd.factorize(rec)[0]; rng = np.random.default_rng(0); fold = rng.integers(0, 5, groups.max() + 1)[groups]
    P = np.zeros((len(X), len(CLASSES)), "f4"); rngv = np.random.default_rng(1); V = np.stack([place(x, rngv, False) for x in X])
    for k in range(5):                                   # every whistle is scored by a model that never saw its recording
        net = fit(X, y, np.flatnonzero(fold != k), seed=k); te = fold == k; P[te] = predict(net, V[te])
        print("fold", k, "accuracy", (P[te].argmax(1) == y[te]).mean().round(3), flush=True); torch.save(net.state_dict(), OUT / f"net{k}.pt")
    L = len(m); C = confusion_matrix(y, P.argmax(1), labels=range(10)); print(pd.DataFrame(C, CLASSES, [c[-6:] for c in CLASSES]).to_string())
    print("whistles only: accuracy", (P[:L].argmax(1) == y[:L]).mean().round(3), "macro F1", round(f1_score(y, P.argmax(1), average="macro"), 3))
    for t in (.6, .8, .9): k = P.max(1) >= t; print("confidence >=", t, "kept", k[:L].mean().round(2), "accuracy", (P.argmax(1) == y)[:L][k[:L]].mean().round(3))
    m[[*CLASSES]] = P[:L]; m.to_parquet(OUT / "label_predictions.parquet")
