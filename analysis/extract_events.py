"""Find every whistle and burst in the 114 unlabelled hours. Writes data/derived/events/*.parquet and whistle pictures.

    python analysis/extract_events.py <data folder>
"""
import glob, io, sys
from concurrent.futures import ProcessPoolExecutor
from pathlib import Path
import numpy as np, pandas as pd, pyarrow.parquet as pq, soundfile as sf
sys.path.insert(0, str(Path(__file__).parent))
from sounds import *

DATA = Path(sys.argv[1]); OUT = DATA / "derived/events"
BLOCK = 12.0   # background level is measured per 12 s, because boats come and go


def do(f):
    stem = Path(f).name.split("-of-")[0]
    if (OUT / f"{stem}.parquet").exists():
        return
    rows, pics, seg = [], [], -1
    for batch in pq.ParquetFile(f).iter_batches(8):
        for r in batch.to_pylist():
            seg += 1
            y, sr = sf.read(io.BytesIO(r["audio"]["bytes"]), dtype="float32")
            base = dict(file=stem, seg=seg, year=r["year"], hyd=int(r["hydrophone"][-1]), t0=r["start_time"], seg_s=len(y) / sr)
            size = int(BLOCK * sr)
            for p in range(0, len(y), size):
                c = y[p:p + size]
                if len(c) < sr:
                    continue
                S, fr = stft_db(c, sr)
                for a, z in burst_events(S, fr):
                    rows.append(dict(base, kind="burst", a=p / sr + a, z=p / sr + z, pic=-1))
                for a, z, hz in whistle_events(S, fr):
                    # long looping whistles get one picture per 1.5 s
                    k = max(1, round((z - a) / 1.5)); w = (z - a) / k
                    for q in range(k):
                        s, e = a + q * w, a + (q + 1) * w
                        G = patch(c[max(0, int((s - .03) * sr)):int((e + .03) * sr)], sr)[:, :FRAMES]
                        P = np.zeros((BANDS, FRAMES), "u1"); o = (FRAMES - G.shape[1]) // 2; P[:, o:o + G.shape[1]] = G
                        h = hz[int(q * w / .005):int((q + 1) * w / .005)]; h = h[np.isfinite(h)]
                        rows.append(dict(base, kind="whistle", a=p / sr + s, z=p / sr + e, pic=len(pics), part=q, parts=k,
                                         f_start=h[:6].mean() if len(h) else np.nan, f_end=h[-6:].mean() if len(h) else np.nan, f_med=np.median(h) if len(h) else np.nan))
                        pics.append(P)
    np.save(OUT / f"{stem}.npy", np.stack(pics))
    pd.DataFrame(rows).to_parquet(OUT / f"{stem}.parquet")


if __name__ == "__main__":
    OUT.mkdir(parents=True, exist_ok=True)
    files = sorted(glob.glob(str(DATA / "openwhistle/pretraining/data/*.parquet")))
    with ProcessPoolExecutor(int(sys.argv[2]) if len(sys.argv) > 2 else 4) as ex:
        for i, _ in enumerate(ex.map(do, files), 1):
            print(i, len(files), flush=True)
