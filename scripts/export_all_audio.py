"""Draw all 114 h of unlabelled OpenWhistle audio as spectrograms, with a rough automatic sort by sound kind.

    python scripts/export_all_audio.py                    # everything
    python scripts/export_all_audio.py --limit 5          # first 5 source files, as a trial
    open data/all_audio/index.html

Each segment is cut into panels of up to 12 s so every picture has the same time scale.
The sound-kind scores are simple signal measurements, NOT expert labels. See `measure`.
Safe to re-run: finished source files are skipped.
"""
import argparse
import io
import json
from concurrent.futures import ProcessPoolExecutor, as_completed
from pathlib import Path

import numpy as np
import pyarrow.parquet as pq
import soundfile as sf
from scipy import fft   # ~10x faster than numpy's here: stays in float32 and pads to a quick length
from PIL import Image

PANEL_S, WIDTH, HEIGHT = 12, 1200, 384   # 100 px per second; 125 Hz per pixel row up to 48 kHz
NFFT = 1024


def spectrogram(y, sr, hop_s=0.005):
    hop = int(sr * hop_s)
    y = np.pad(y, (0, max(0, NFFT - len(y))))
    frames = np.lib.stride_tricks.sliding_window_view(y, NFFT)[::hop] * np.hanning(NFFT).astype("f4")
    return 10 * np.log10(np.abs(fft.rfft(frames, axis=1)) ** 2 + 1e-10).T   # (frequency, time) in dB


def whistle_seconds(S, sr, hop_s=0.005):
    """Time covered by a narrow tone that moves smoothly: what a whistle looks like."""
    f = np.fft.rfftfreq(NFFT, 1 / sr)
    band = (f >= 5000) & (f <= 22000)          # below 5 kHz is mostly boats, waves and shrimp
    B = S[band] - np.median(S[band], axis=1, keepdims=True)   # removes constant hums
    B = B - np.median(B, axis=0)                              # removes clicks, which hit all pitches at once
    peak, top = B.argmax(0), B.max(0)
    smooth = np.abs(np.diff(peak, prepend=peak[0])) * sr / NFFT <= 400
    ok, total, run = (top > 14) & smooth, 0, 0
    for v in np.append(ok, False):
        if v:
            run += 1
        else:
            total += run if run >= 12 else 0   # at least 60 ms unbroken, so noise blips do not count
            run = 0
    return total * hop_s


def pulses(y, sr):
    """Times of sharp broadband pulses, using 25-45 kHz where whistles rarely interfere."""
    n = fft.next_fast_len(len(y), real=True)
    Y = fft.rfft(y, n)
    f = fft.rfftfreq(n, 1 / sr)
    Y[(f < 25000) | (f > 45000)] = 0
    step = sr // 4000                          # 0.25 ms bins
    e = np.abs(fft.irfft(Y, n))[: len(y) // step * step].reshape(-1, step).max(1)
    hit = (e > 10 * np.median(e)) & (e >= np.roll(e, 1)) & (e > np.roll(e, -1))
    t = np.flatnonzero(hit) * step / sr
    return t[np.diff(t, prepend=-1) > 0.003]   # ignore echoes right behind a click


def buzz_seconds(S, sr, hop_s=0.005):
    """Time where all high pitches stay loud together for 80 ms or more.

    Pulses in a burst come so fast that they blur into one solid block; a lone click or shrimp snap is over in ~15 ms.
    """
    f = np.fft.rfftfreq(NFFT, 1 / sr)
    e = S[(f >= 20000) & (f <= 45000)].mean(0)
    total = run = 0
    for v in np.append(e - np.median(e) > 5, False):
        if v:
            run += 1
        else:
            total += run if run >= 16 else 0
            run = 0
    return total * hop_s


def train_seconds(t):
    """Time covered by 6+ evenly spaced separate clicks. Even spacing is what tells a dolphin from random shrimp snaps."""
    gap, total, start = np.diff(t), 0.0, 0
    even = np.zeros(len(gap), bool)
    if len(gap) > 1:
        even[1:] = (gap[1:] > 0.012) & (gap[1:] < 0.25) & (np.abs(np.diff(gap)) < 0.2 * gap[:-1])
    for i, v in enumerate(np.append(even, False)):
        if not v:
            if i - start >= 5:
                total += t[i] - t[start]
            start = i
    return float(total)


def measure(y, sr, S):
    return dict(w=round(whistle_seconds(S, sr), 2), k=round(train_seconds(pulses(y, sr)), 2), b=round(buzz_seconds(S, sr), 2))


def picture(S, seconds):
    S = S[: NFFT // 2] - np.median(S[: NFFT // 2], axis=1, keepdims=True)   # flatten the background so faint sounds show
    g = 255 - np.clip((S + 3) / 33 * 255, 0, 255).astype("u1")[::-1]
    img = Image.fromarray(g).resize((max(1, round(seconds * WIDTH / PANEL_S)), HEIGHT), Image.BOX)
    out = Image.new("L", (WIDTH, HEIGHT), 225)  # grey = past the end of the segment
    out.paste(img, (0, 0))
    return out


def do_file(src, out):
    src, out = Path(src), Path(out)
    stem = src.stem.split("-of-")[0]
    done = out / "parts" / f"{stem}.json"
    if done.exists():
        return json.loads(done.read_text())
    (out / stem).mkdir(parents=True, exist_ok=True)
    rows, n = [], 0
    for batch in pq.ParquetFile(src).iter_batches(batch_size=8):
        for r in batch.to_pylist():
            y, sr = sf.read(io.BytesIO(r["audio"]["bytes"]), dtype="float32")
            size = PANEL_S * sr
            for p in range(0, len(y), size):
                c = y[p : p + size]
                if len(c) < sr and p:           # skip sub-second leftovers
                    continue
                S = spectrogram(c, sr)
                f = f"{stem}/{n:05d}_{p // size:03d}"
                picture(S, len(c) / sr).save(out / f"{f}.webp", quality=50, method=0)
                half = c[: len(c) // 2 * 2].reshape(-1, 2).mean(1)   # 48 kHz is plenty for listening
                half = half / max(1e-6, np.abs(half).max()) * 0.8
                with sf.SoundFile(out / f"{f}.ogg", "w", sr // 2, 1, format="OGG", subtype="VORBIS") as o:
                    for i in range(0, len(half), 48000):             # one big write can crash libsndfile's encoder
                        o.write(half[i : i + 48000])
                rows.append(dict(f=f, y=r["year"], h=int(r["hydrophone"][-1]), s=round(r["start_time"] + p / sr, 1), d=round(len(c) / sr, 1), **measure(c, sr, S)))
            n += 1
    done.write_text(json.dumps(rows))          # written last, so a half-finished file is redone
    return rows


def main():
    a = argparse.ArgumentParser()
    a.add_argument("--data", type=Path, default=Path(__file__).resolve().parent.parent / "data")
    a.add_argument("--out", type=Path)
    a.add_argument("--limit", type=int)
    a.add_argument("--workers", type=int, default=8)
    a = a.parse_args()
    out = a.out or a.data / "all_audio"
    files = sorted((a.data / "openwhistle/pretraining/data").glob("*.parquet"))[: a.limit]
    if not files:
        raise SystemExit("No data: run scripts/download_openwhistle.py pretraining")
    (out / "parts").mkdir(parents=True, exist_ok=True)
    rows = []
    with ProcessPoolExecutor(a.workers) as ex:
        jobs = [ex.submit(do_file, str(f), str(out)) for f in files]
        for i, j in enumerate(as_completed(jobs), 1):
            rows += j.result()
            print(f"{i}/{len(files)} files, {len(rows)} panels", flush=True)
    rows.sort(key=lambda r: r["f"])
    (out / "panels.js").write_text("const P=" + json.dumps(rows))
    page = Path(__file__).with_name("all_audio_gallery.html")
    if page.exists():
        (out / "index.html").write_text(page.read_text())


if __name__ == "__main__":
    main()
