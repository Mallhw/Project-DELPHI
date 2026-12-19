# Spectrograms + WAVs: the 2021 multi-loop upsweep vs every labelled whistle type (same filter, loudness, axes).
import sys, io, glob, numpy as np, pandas as pd, pyarrow.parquet as pq, soundfile as sf, matplotlib
matplotlib.use('Agg'); import matplotlib.pyplot as plt
from scipy.signal import butter, sosfiltfilt, spectrogram
sys.path.insert(0, 'contour'); from track import track, runs, feat
SR = 44100; OUT = '/Users/matt/Worker/data/delphi-models/maps/compare'; BD = '/Users/matt/Worker/data/delphi-models/maps/bouts'
HP = butter(4, 2000, 'highpass', fs=SR, output='sos'); cc = [f'c{i}' for i in range(30)]
def clean(y):
    y = sosfiltfilt(HP, y.astype(np.float64)); y = y / (np.abs(y).max() + 1e-9) * .7; n = int(.015 * SR)
    if len(y) > 2 * n: y[:n] *= np.linspace(0, 1, n); y[-n:] *= np.linspace(1, 0, n)
    return y.astype(np.float32)
sil = lambda s: np.zeros(int(s * SR), np.float32)
def reel(parts, gap): out = []; [out.extend([p, sil(gap)]) for p in parts]; return np.concatenate(out[:-1])
NAMES = {'SW_Luna': 'Luna', 'SW_Neo': 'Neo', 'SW_Nikita': 'Nikita', 'SW_Nana': 'Nana', 'SW_Yosefa': 'Yosefa', 'SW_Dana': 'Dana (absent dolphin)', 'SW_Shy': 'Shy (absent dolphin)',
         'NSW_1': 'Non-signature type 1', 'NSW_2': 'Non-signature type 2', 'NSW_3': 'Non-signature type 3'}
# ---- 2021 upsweep: full multi-loop events and single loops
BOUTS = [53, 28, 3, 30, 80]; full, loops, loopC = [], [], []
B = pd.read_parquet('contour/bout_contours.parquet'); B = B[(B.dur >= .3) & (B.dur <= 1.2)]; bmed = B[cc].median().to_numpy(); bdur = B.dur.median()
for b in BOUTS:
    y, sr = sf.read(f'{BD}/bout_{b:03d}.wav', dtype='float32'); full.append(clean(y))
    R = [(tt, ff) for tt, ff in runs(*track(y, sr)) if .5 <= tt[-1] - tt[0] <= 1.1]
    tt, ff = R[len(R) // 2]; loops.append(clean(y[max(0, int((tt[0] - .05) * sr)): int((tt[-1] + .05) * sr)])); loopC.append(feat(tt, ff))
# ---- labelled: 3 high-SNR whistles nearest each type's medoid contour
L = pd.read_parquet('contour/labelled_contours.parquet'); W = pd.read_csv('delphi/.claude/worktrees/dates-and-order-breakdown/data/whistles.csv')
L = L.drop(columns='type').merge(W[['whistle_id', 'type', 'snr_db', 'recording', 'date', 'duration_s', 'f0_ok']], left_on='id', right_on='whistle_id')
X = lambda D: np.c_[D[cc].to_numpy(), 2 * np.log(D.dur.to_numpy())]; pick = {}
for ty in NAMES:
    g = L[L.type == ty]; Z = X(g.sample(min(400, len(g)), random_state=0)); med = Z[np.argmin(np.sqrt(((Z[:, None] - Z[None]) ** 2).sum(-1)).sum(1))]
    h = g[(g.snr_db >= g.snr_db.quantile(.5)) & (g.dur / g.duration_s).between(.8, 1.1) & g.f0_ok & g.duration_s.between(g.duration_s.quantile(.2), g.duration_s.quantile(.8))].copy()
    if len(h) < 6: h = g[(g.dur / g.duration_s).between(.7, 1.2)].copy()
    if len(h) < 3: h = g.copy()
    h['d'] = np.abs(X(h) - med).mean(1)
    ch = []; 
    for _, r in h.sort_values('d').iterrows():          # avoid 3 from the same recording
        if r.recording not in [c.recording for c in ch]: ch.append(r)
        if len(ch) == 3: break
    pick[ty] = ch
need = {r.id for v in pick.values() for r in v}; aud = {}
for f in sorted(glob.glob('/Users/matt/Worker/data/openwhistle/classification/unbalanced/*.parquet')):
    t = pq.read_table(f, columns=['whistle_name', 'audio']); nm = t.column('whistle_name').to_pylist()
    for j, n in enumerate(nm):
        if n in need: y, _ = sf.read(io.BytesIO(t.column('audio')[j].as_py()['bytes']), dtype='float32'); aud[n] = clean(y if y.ndim == 1 else y.mean(1))
# ---- spectrogram helpers
def spec(a, y, tmax, title, col):
    f, t, S = spectrogram(y, SR, nperseg=512, noverlap=448); D = 10 * np.log10(S + 1e-14); a.pcolormesh(t, f / 1000, D, shading='auto', cmap='magma', vmin=D.max() - 55, vmax=D.max())
    a.set_ylim(2, 18); a.set_xlim(0, tmax); a.set_title(title, fontsize=9, loc='left'); a.tick_params(labelsize=7)
    for s in a.spines.values(): s.set_color(col); s.set_linewidth(2.5)
def overlay(a, ty):
    u = lambda d: np.linspace(0, d, 30)
    for r in pick[ty]: a.plot(u(r.dur), r[cc].to_numpy(float), color='#257de0', lw=2)
    a.plot(u(bdur), bmed, color='#f47230', lw=3, label='2021 upsweep'); a.set_ylim(2, 18); a.set_xlim(0, 1.2); a.grid(alpha=.25); a.tick_params(labelsize=7)
    a.set_title('pitch contours: blue = this type, orange = 2021', fontsize=9, loc='left')
ORDER = ['2021'] + list(NAMES)
# ---- figure 1: overview grid
fig, ax = plt.subplots(len(ORDER), 4, figsize=(16, 2.15 * len(ORDER)))
for i, ty in enumerate(ORDER):
    if ty == '2021':
        for j in range(3): spec(ax[i, j], loops[j], 1.2, f'2021 upsweep · one loop of bout #{BOUTS[j]}', '#f47230')
        a = ax[i, 3]; [a.plot(np.linspace(0, d, 30), c, color='#f47230', lw=2) for c, d in loopC]; a.set_ylim(2, 18); a.set_xlim(0, 1.2); a.grid(alpha=.25); a.set_title('2021 loop contours', fontsize=9, loc='left'); a.tick_params(labelsize=7)
    else:
        for j, r in enumerate(pick[ty]): spec(ax[i, j], aud[r.id], 1.2, f'{NAMES[ty]} · {r.id} · {r.date}', '#257de0')
        overlay(ax[i, 3], ty)
    ax[i, 0].set_ylabel('kHz', fontsize=8)
for a in ax[-1]: a.set_xlabel('time (s)', fontsize=8)
fig.suptitle('The 2021 upsweep (orange, top row) vs every labelled whistle type (blue). Same high-pass filter, loudness and axes: 2–18 kHz, 1.2 s',
             x=.01, ha='left', fontsize=12, weight='bold'); fig.tight_layout(rect=(0, 0, 1, .985)); fig.savefig(f'{OUT}/overview.png', dpi=80); plt.close(fig)
# ---- per-type rows for the web page
for ty in ORDER:
    fig, ax = plt.subplots(1, 4, figsize=(16, 2.6))
    if ty == '2021':
        for j in range(3): spec(ax[j], loops[j], 1.2, f'one loop of bout #{BOUTS[j]}', '#f47230')
        [ax[3].plot(np.linspace(0, d, 30), c, color='#f47230', lw=2) for c, d in loopC]; ax[3].set_ylim(2, 18); ax[3].set_xlim(0, 1.2); ax[3].grid(alpha=.25); ax[3].set_title('loop contours', fontsize=9, loc='left')
    else:
        for j, r in enumerate(pick[ty]): spec(ax[j], aud[r.id], 1.2, f'{r.id} · {r.date}', '#257de0')
        overlay(ax[3], ty)
    fig.tight_layout(); fig.savefig(f'{OUT}/row_{ty}.png', dpi=75); plt.close(fig)
fig, ax = plt.subplots(len(BOUTS), 1, figsize=(14, 2.2 * len(BOUTS)))
for a, b, y in zip(ax, BOUTS, full): spec(a, y, len(y) / SR, f'2021 bout #{b}: full multi-loop event', '#f47230')
fig.tight_layout(); fig.savefig(f'{OUT}/2021_full_events.png', dpi=75); plt.close(fig)
# ---- audio
sf.write(f'{OUT}/2021_upsweep_loops.wav', reel(loops[:3], .6), SR); sf.write(f'{OUT}/2021_upsweep_full_events.wav', reel(full[:3], 1.0), SR)
ab = []
for ty in NAMES:
    ex = [aud[r.id] for r in pick[ty]]; sf.write(f'{OUT}/type_{ty}.wav', reel(ex, .6), SR)
    pair = reel([loops[0], ex[0], loops[1], ex[1]], .5); sf.write(f'{OUT}/AB_2021_vs_{ty}.wav', pair, SR); ab.append(reel([loops[0], ex[0]], .5))
allr = reel(ab, 1.5); sf.write(f'{OUT}/AB_all_types.wav', allr, SR); sf.write(f'{OUT}/AB_all_types_halfspeed.wav', allr, SR // 2)
# ---- page
rows = ''
for ty in ORDER:
    nm = '2021 multi-loop upsweep (unlabelled)' if ty == '2021' else NAMES[ty]
    au = ('<p>Single loops: <audio controls src="2021_upsweep_loops.wav"></audio> &nbsp; Full events: <audio controls src="2021_upsweep_full_events.wav"></audio></p>' if ty == '2021'
          else f'<p>This type: <audio controls src="type_{ty}.wav"></audio> &nbsp; A/B (2021, then {NAMES[ty].split(" (")[0]}, twice): <audio controls src="AB_2021_vs_{ty}.wav"></audio></p>')
    rows += f'<h2 class="{"o" if ty == "2021" else "b"}">{nm}</h2><img src="row_{ty}.png">{au}'
open(f'{OUT}/index.html', 'w').write(f'''<!doctype html><meta charset="utf-8"><title>2021 upsweep vs known whistles</title>
<style>body{{font:15px system-ui;max-width:1240px;margin:20px auto;padding:0 12px;background:#fafafa;color:#222}}img{{width:100%;border:1px solid #ddd}}h2{{margin:26px 0 6px;padding-left:8px}}.o{{border-left:6px solid #f47230}}.b{{border-left:6px solid #257de0}}audio{{height:32px;vertical-align:middle}}</style>
<h1>The 2021 upsweep vs every labelled whistle type</h1>
<p>All clips: same 2 kHz high-pass filter, peak-normalised, same axes (2–18 kHz, 1.2 s). Labelled examples are the 3 high-SNR whistles (from different recordings) closest to their type's typical contour. Labelled data: Nov 2019–Mar 2020.</p>
<p><b>Everything, A/B:</b> 2021 loop then each type in turn: <audio controls src="AB_all_types.wav"></audio> &nbsp; half speed (one octave down, easier to hear the shape): <audio controls src="AB_all_types_halfspeed.wav"></audio>
<br>Order: {", ".join(n.split(" (")[0] for n in NAMES.values())}.</p>
<p><a href="overview.png">Overview image</a> · <a href="2021_full_events.png">Full 2021 multi-loop events</a></p>{rows}''')
print('picked:', {NAMES[t].split(' (')[0]: [r.id for r in v] for t, v in pick.items()})
