"""Signal helpers shared by the labelled clips and the unlabelled audio, so both are measured the same way."""
import numpy as np
from scipy import fft

BANDS, FRAMES, HOP = 64, 160, 0.010      # picture given to the classifier: 2-22 kHz by 1.6 s


def stft_db(y, sr, win_s=0.0107, hop_s=0.005):
    n, h = int(sr * win_s), int(sr * hop_s)
    if len(y) < n:
        y = np.pad(y, (0, n - len(y)))
    fr = np.lib.stride_tricks.sliding_window_view(y, n)[::h] * np.hanning(n).astype("f4")
    return 10 * np.log10(np.abs(fft.rfft(fr, axis=1)) ** 2 + 1e-12).T, np.fft.rfftfreq(n, 1 / sr)


def patch(y, sr):
    """Whistle picture with bursts and clicks removed, so a type can be recognised without 'cheating' off nearby bursts."""
    S, f = stft_db(y, sr, hop_s=HOP)
    edges = np.searchsorted(f, np.linspace(2000, 22000, BANDS + 1))
    G = np.stack([S[a:max(b, a + 1)].max(0) for a, b in zip(edges[:-1], edges[1:])])
    G = G - np.median(G, 0)
    G = G - np.percentile(G, 20, axis=1, keepdims=True)
    return (np.clip(G, 0, 30) * 8.5).astype("u1")


def runs(on, min_len):
    d = np.flatnonzero(np.diff(np.concatenate([[0], on.astype("i1"), [0]])))
    return [(a, b) for a, b in d.reshape(-1, 2) if b - a >= min_len]


def whistle_events(S, f, hop_s=0.005, merge_s=0.1, min_s=0.25):
    """(start, end, contour) of each whistle: a narrow, smoothly moving tone, joined across gaps under 0.1 s."""
    band = np.flatnonzero((f >= 4500) & (f <= 22000))
    B = S[band] - np.median(S[band], axis=1, keepdims=True)
    B = B - np.median(B, 0)
    peak, top = B.argmax(0), B.max(0)
    ok = (top > 13) & (np.abs(np.diff(peak, prepend=peak[0])) * (f[1] - f[0]) <= 450)
    parts = runs(ok, 8)                    # 40 ms
    out = []
    for a, b in parts:
        if out and (a - out[-1][1]) * hop_s < merge_s:
            out[-1][1] = b; out[-1][2] += b - a
        else:
            out.append([a, b, b - a])
    hz = np.where(ok, f[band][peak], np.nan)
    return [(a * hop_s, b * hop_s, hz[a:b]) for a, b, tonal in out if (b - a) * hop_s >= min_s and tonal / (b - a) > .5]


def burst_events(S, f, hop_s=0.005, lo=3000, hi=21500, db=7, min_s=0.05):
    """(start, end) where most pitches are loud at once. A whistle fills few pitches, so it cannot trigger this."""
    b = (f > lo) & (f < hi)
    L = S[b] - np.percentile(S[b], 25, axis=1, keepdims=True)
    return [(a * hop_s, z * hop_s) for a, z in runs(np.median(L, 0) > db, int(min_s / hop_s))]
