"""Find segments heard on two hydrophones at once and measure each whistle's arrival-time difference.

A whistle reaches the nearer hydrophone first, so different delays mean different places.
"""
import sys, io, glob
from common import *
import soundfile as sf, pyarrow.parquet as pq
from scipy import signal, fft
D = Path(sys.argv[1]); e = pd.read_parquet(D / "derived/events_all.parquet"); w = e[(e.kind == "whistle") & (e.year > 2021) & (e.parts == 1)].copy(); w["T"] = w.t0 + w.a
SR = 96000; SOS = signal.butter(4, [4000, 22000], "bandpass", fs=SR, output="sos")


def load(need):
    """Filtered audio for every (file, segment) needed, reading one file at a time to keep memory low."""
    A = {}
    for f in sorted({f for f, _ in need}):
        col = pq.read_table(glob.glob(str(D / f"openwhistle/pretraining/data/{f}-of*"))[0], columns=["audio"])["audio"]
        for s in sorted({s for g, s in need if g == f}):
            y, sr = sf.read(io.BytesIO(col[int(s)].as_py()["bytes"]), dtype="float32"); assert sr == SR
            A[f, s] = signal.sosfiltfilt(SOS, y).astype("f4")
        del col
    return A


def delay(a, b):
    """Lag of b behind a from the phase-weighted correlation, its height, and height of the best rival peak."""
    n = fft.next_fast_len(len(a) + len(b), real=True); X = fft.rfft(b, n) * np.conj(fft.rfft(a, n)); f = fft.rfftfreq(n, 1 / SR)
    X = np.where((f > 4000) & (f < 22000), X / np.maximum(np.abs(X), 1e-9) ** .7, 0); c = np.abs(signal.hilbert(fft.irfft(X, n)))
    m = int(.025 * SR); c = np.r_[c[-m:], c[:m]]; k = c.argmax(); h = c[k]; d = c.copy(); d[max(0, k - 150):k + 150] = 0
    return (k - m) / SR, h / np.median(c), h / d.max()


S = w.drop_duplicates(["file", "seg"])[["file", "seg", "year", "hyd", "t0", "seg_s"]]; G = {k: g for k, g in w.groupby(["file", "seg"])}
cand = []
for y in (2023, 2024):
    a, b = S[(S.year == y) & (S.hyd == 0)], S[(S.year == y) & (S.hyd == 1)].sort_values("t0"); t, L = b.t0.to_numpy(), b.seg_s.to_numpy()
    for i in a.itertuples():
        for j in np.flatnonzero((t < i.t0 + i.seg_s - 1) & (t + L > i.t0 + 1)):
            r = b.iloc[j]; p, q = G[i.file, i.seg], G[r.file, r.seg]; lo, hi = max(i.t0, r.t0), min(i.t0 + i.seg_s, r.t0 + r.seg_s)
            p, q = p[(p["T"] > lo) & (p["T"] < hi - .2)], q[(q["T"] > lo) & (q["T"] < hi - .2)]
            if min(len(p), len(q)) < 2: continue
            # overlap in time and pitch: how many whistles on one side are also on the other
            M = (np.abs(p["T"].to_numpy()[:, None] - q["T"].to_numpy()) < .25) & (np.abs(p.f_med.to_numpy()[:, None] - q.f_med.to_numpy()) < 700)
            hit = M.any(1).sum()
            if hit >= 2 and hit / min(len(p), len(q)) >= .6: cand.append((i.file, i.seg, i.t0, r.file, r.seg, r.t0, y, lo, hi, hit, hit / min(len(p), len(q))))
c = pd.DataFrame(cand, columns="f0 s0 t0 f1 s1 t1 year lo hi hit share".split()); print(len(c), "candidate segment pairs", flush=True)
out = []
for f, g in c.groupby("f0"):                     # one first-hydrophone file at a time keeps memory low
    AU = load({(r.f0, r.s0) for r in g.itertuples()} | {(r.f1, r.s1) for r in g.itertuples()})
    for r in g.itertuples():
        A, B = AU[r.f0, r.s0], AU[r.f1, r.s1]; p = G[r.f0, r.s0]; q = G[r.f1, r.s1]
        extra = q[~(np.abs(q["T"].to_numpy()[:, None] - p["T"].to_numpy()) < .25).any(1)]
        for side, u in ((0, p), (1, extra)):
            for x in u.itertuples():
                lo, hi = max(x.T - .05, r.lo), min(x.t0 + x.z + .05, r.hi)
                P, Q = A[round((lo - r.t0) * SR):round((hi - r.t0) * SR)], B[round((lo - r.t1) * SR):round((hi - r.t1) * SR)]; n = min(len(P), len(Q))
                if n > .2 * SR: out.append((r.f0, r.s0, r.f1, r.s1, r.year, r.hit, side, x.T, x.z - x.a, x.type, x.conf, x.f_start, x.f_end, *delay(P[:n], Q[:n])))
o = pd.DataFrame(out, columns="f0 s0 f1 s1 year hit side T dur type conf f_start f_end lag height rival".split()); o.to_parquet(D / "derived/two_hydrophones.parquet")
print(len(o), "whistles measured"); print("rival", o.rival.describe().round(2).to_dict())
