import os, json, numpy as np, pandas as pd, pyarrow.parquet as pq, soundfile as sf, matplotlib; matplotlib.use('Agg'); import matplotlib.pyplot as plt
from scipy.signal import spectrogram
C = '/Users/matt/Worker/data/delphi-models/cmp_cache'; OUT = '/Users/matt/Worker/data/delphi-models/maps/bouts'; os.makedirs(OUT, exist_ok=True)
M = pd.read_parquet(f'{C}/all162k_meta.parquet'); Y = np.load(f'{C}/all162k_tsne.npy'); M['isl'] = pd.read_parquet(f'{C}/all162k_islands.parquet').isl.to_numpy(); M['x'], M['y'] = Y[:, 0], Y[:, 1]
B = M[M.isl.isin([7, 12, 13, 19])]
pick = pd.concat([g.sample(25, random_state=7) for _, g in B.groupby('isl')]).reset_index(drop=True)
pick['seg'] = pick.id.str.split('@').str[0]; pick['t0'] = pick.id.str.split('@').str[1].astype(float); pick['shard'] = pick.seg.str.split('/').str[0]
# mini-map background (fixed extent so JS can place a marker)
xl, yl = (Y[:, 0].min() - 2, Y[:, 0].max() + 2), (Y[:, 1].min() - 2, Y[:, 1].max() + 2)
fig = plt.figure(figsize=(3.2, 3.2 * (yl[1] - yl[0]) / (xl[1] - xl[0])), dpi=100); a = fig.add_axes([0, 0, 1, 1]); a.set_xlim(xl); a.set_ylim(yl); a.axis('off')
a.scatter(Y[::6, 0], Y[::6, 1], s=.2, c='#d0d0d0', lw=0); b = M.isl.isin([7, 12, 13, 19]).to_numpy(); a.scatter(Y[b, 0][::3], Y[b, 1][::3], s=.3, c='#f47230', lw=0, alpha=.5)
fig.savefig(f'{OUT}/minimap.png'); plt.close(fig)
items = []
for shard, g in pick.groupby('shard'):
    d = pq.read_table(f'/Users/matt/Worker/data/delphi-labels/{shard}.parquet', columns=['segment', 't0', 't1', 'det_conf', 'clip_44k_int16']).to_pandas()
    for i, r in g.iterrows():
        x = d[(d.segment == r.seg) & ((d.t0 - r.t0).abs() < .06)].iloc[0]; y = np.frombuffer(x.clip_44k_int16, np.int16).astype(np.float32) / 32767
        name = f'bout_{i + 1:03d}'; sf.write(f'{OUT}/{name}.wav', np.clip(y / (np.abs(y).max() + 1e-9) * .9, -1, 1), 44100, subtype='PCM_16')
        if os.path.exists(f'{OUT}/{name}.png'): pass
        else:
         f, t, S = spectrogram(y, 44100, nperseg=1024, noverlap=896); Sd = 10 * np.log10(S + 1e-12)
         fig, a = plt.subplots(figsize=(11, 4.2), dpi=90); a.pcolormesh(t, f / 1000, Sd, shading='auto', cmap='magma', vmin=np.percentile(Sd, 40), vmax=np.percentile(Sd, 99.7))
         a.set_ylim(0, 22); a.set_xlabel('time (s)'); a.set_ylabel('pitch (kHz)'); fig.tight_layout(); fig.savefig(f'{OUT}/{name}.png'); plt.close(fig)
        items.append(dict(n=i + 1, name=name, region=int(r.isl), year=int(r.year), hyd=r.hydrophone.replace('channel_', 'ch'), seg=r.seg, t0=round(r.t0, 2), dur=round(len(y) / 44100, 2),
                          det=round(float(x.det_conf), 4), mx=float((r.x - xl[0]) / (xl[1] - xl[0])), my=float(1 - (r.y - yl[0]) / (yl[1] - yl[0]))))
items = sorted(items, key=lambda z: z['n'])
html = '''<!DOCTYPE html><html><head><meta charset="utf-8"><meta name="viewport" content="width=device-width,initial-scale=1"><title>DELPHI: whistle bout browser</title>
<style>body{font-family:-apple-system,Helvetica,sans-serif;margin:0;background:#f9f9f9;color:#191919}main{max-width:1150px;margin:0 auto;padding:16px}
h1{font-size:20px;margin:6px 0}p.s{color:#555;font-size:14px;margin:4px 0 12px}.card{background:#fff;border:1px solid #e7e7e7;border-radius:10px;padding:14px}
.top{display:flex;gap:16px;align-items:flex-start;flex-wrap:wrap}.meta{flex:1;min-width:260px;font-size:14px;line-height:1.6}.meta b{font-size:18px}
.mm{position:relative;width:240px}.mm img{width:240px;display:block;border:1px solid #e7e7e7;border-radius:6px}.dot{position:absolute;width:14px;height:14px;border-radius:50%;background:#191919;border:3px solid #fff;box-shadow:0 0 0 2px #191919;transform:translate(-50%,-50%)}
img.spec{width:100%;margin-top:10px}audio{width:100%;margin-top:8px}.nav{display:flex;gap:8px;margin:12px 0;align-items:center;flex-wrap:wrap}
button{font-size:14px;padding:8px 14px;border-radius:8px;border:1px solid #c2c2c2;background:#fff;cursor:pointer}button:hover{background:#f0f0f0}button.on{background:#191919;color:#fff;border-color:#191919}
.tags button{font-size:13px}select{font-size:14px;padding:6px}.k{color:#888;font-size:12px}</style></head><body><main>
<h1>Whistle bouts from the unlabelled 2021 audio</h1>
<p class="s">A random 100 of the 20,354 detections in the orange map regions (7, 12, 13, 19): 25 per region. Each event is one detection that may contain several whistles. Play it, look at the shape, and tag it if you like (tags are saved in this browser; use Export to download them). <span class="k">Keys: ← → to move, space to play/pause, 1–4 to tag.</span></p>
<div class="nav"><button id="prev">← Previous</button><button id="next">Next →</button><span id="pos"></span><select id="jump"></select><button id="exp">Export tags (CSV)</button><span id="count" class="k"></span></div>
<div class="card"><div class="top"><div class="meta" id="meta"></div><div class="mm"><img src="minimap.png" alt="map of all whistles; orange = bout regions"><div class="dot" id="dot"></div></div></div>
<audio id="au" controls></audio><img class="spec" id="spec" alt="spectrogram">
<div class="nav tags">Tag: <button data-t="same repeated whistle">1 · same whistle repeated</button><button data-t="different whistles">2 · different whistles</button><button data-t="noise / not a whistle">3 · noise / not a whistle</button><button data-t="unsure">4 · unsure</button></div></div>
<p class="k">Data: OpenWhistle (Sumbre lab, CC BY 4.0). Detection: authors' VGG16 detector; regions from the dolphin wav2vec2 map. Spectrograms 0–22 kHz.</p></main>
<script>const D=__DATA__;let i=0;const T=JSON.parse(localStorage.getItem('delphiBoutTags')||'{}');const $=s=>document.getElementById(s);
D.forEach((d,k)=>{const o=document.createElement('option');o.value=k;o.textContent=`#${d.n} · region ${d.region}`;$('jump').appendChild(o)});
function show(){const d=D[i];$('spec').src=d.name+'.png';$('au').src=d.name+'.wav';$('pos').textContent=`${i+1} / ${D.length}`;$('jump').value=i;
$('meta').innerHTML=`<b>Bout #${d.n}</b><br>map region <b>${d.region}</b> · ${d.year} · hydrophone ${d.hyd}<br>event length ${d.dur} s · detector confidence ${d.det}<br><span class="k">source ${d.seg}, ${d.t0} s into the segment</span><br>tag: <b>${T[d.name]||'—'}</b>`;
$('dot').style.left=(d.mx*100)+'%';$('dot').style.top=(d.my*100)+'%';document.querySelectorAll('.tags button').forEach(b=>b.classList.toggle('on',T[d.name]===b.dataset.t));
$('count').textContent=`${Object.keys(T).length} tagged`}
function go(k){i=(k+D.length)%D.length;show()}$('prev').onclick=()=>go(i-1);$('next').onclick=()=>go(i+1);$('jump').onchange=e=>go(+e.target.value);
function tag(t){T[D[i].name]=t;localStorage.setItem('delphiBoutTags',JSON.stringify(T));show()}document.querySelectorAll('.tags button').forEach(b=>b.onclick=()=>tag(b.dataset.t));
$('exp').onclick=()=>{const rows=['n,name,region,year,hydrophone,segment,t0,duration,tag'].concat(D.map(d=>[d.n,d.name,d.region,d.year,d.hyd,d.seg,d.t0,d.dur,JSON.stringify(T[d.name]||'')].join(',')));
const a=document.createElement('a');a.href=URL.createObjectURL(new Blob([rows.join('\\n')],{type:'text/csv'}));a.download='bout_tags.csv';a.click()};
document.addEventListener('keydown',e=>{if(e.target.tagName==='SELECT')return;if(e.key==='ArrowRight')go(i+1);else if(e.key==='ArrowLeft')go(i-1);else if(e.key===' '){e.preventDefault();$('au').paused?$('au').play():$('au').pause()}
else if('1234'.includes(e.key)){tag(document.querySelectorAll('.tags button')[+e.key-1].dataset.t)}});show();</script></body></html>'''
open(f'{OUT}/index.html', 'w').write(html.replace('__DATA__', json.dumps(items))); print(len(items), 'examples written')
