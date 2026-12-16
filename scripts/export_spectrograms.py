"""Unpack every labelled whistle into browsable files, plus a gallery page.

    python scripts/export_spectrograms.py      # ~3.5 GB into data/spectrograms/
    open data/spectrograms/index.html

Layout: data/spectrograms/SW_Neo/subtype_03/<recording>_<start>s_<whistle id>.png (and .wav)
Safe to re-run: existing files are skipped.
"""
import json
from pathlib import Path

import pyarrow.parquet as pq

ROOT = Path(__file__).resolve().parent.parent / "data"
SRC = ROOT / "openwhistle" / "classification" / "unbalanced"
OUT = ROOT / "spectrograms"
NAMES = ["NSW_3", "NSW_2", "NSW_1", "SW_Dana", "SW_Luna", "SW_Nana", "SW_Neo", "SW_Nikita", "SW_Shy", "SW_Yosefa"]
COLS = ["name", "onset", "duration", "label", "whistle_type", "whistle_name", "snr_db", "audio", "f0_spectrogram"]

PAGE = """<!doctype html><meta charset="utf-8"><title>DELPHI whistle gallery</title>
<style>
body{font:14px system-ui;margin:0;background:#f5f6f7;color:#1c2126}
header{position:sticky;top:0;background:#fff;border-bottom:1px solid #d5d9dd;padding:10px 16px;display:flex;gap:14px;flex-wrap:wrap;align-items:center}
select,button{font:inherit;padding:4px 8px}
#grid{display:grid;grid-template-columns:repeat(auto-fill,minmax(300px,1fr));gap:10px;padding:16px}
.card{background:#fff;border:1px solid #d5d9dd;padding:6px;font:inherit;text-align:left;cursor:pointer;color:inherit}
.card.on{outline:3px solid #b3261e}.card img{width:100%;aspect-ratio:4/3;display:block}.card small{color:#56606a}
</style>
<header><b>Whistles</b>
<label>Type <select id="c"></select></label><label>Sub-type <select id="t"></select></label>
<label>Sort <select id="s"><option value="time">time recorded</option><option value="snr">clearest first</option><option value="dur">longest first</option></select></label>
<label>Speed <select id="v"><option value="1">normal</option><option value=".5">1/2</option><option value=".25" selected>1/4</option></select></label>
<button id="p">Prev</button><span id="n"></span><button id="x">Next</button><span>Click a picture to hear it</span></header>
<main id="grid"></main><script src="whistles.js"></script><script>
const $=i=>document.getElementById(i),N=60,A=new Audio();let page=0;
const opts=(e,a)=>e.replaceChildren(...a.map(([v,l])=>new Option(l,v)));
const uniq=(a,k)=>{const m={};a.forEach(w=>m[w[k]]=(m[w[k]]||0)+1);return m};
const pool=()=>W.filter(w=>!$('c').value||w.c===$('c').value);
function types(){const m=uniq(pool(),'t');opts($('t'),[['','all'],...Object.keys(m).sort((a,b)=>m[b]-m[a]).map(k=>[k,`${k} (${m[k]})`])])}
function draw(){const L=pool().filter(w=>!$('t').value||w.t==$('t').value),s=$('s').value;
 if(s==='snr')L.sort((a,b)=>(b.q??-99)-(a.q??-99));if(s==='dur')L.sort((a,b)=>b.d-a.d);
 const P=Math.max(1,Math.ceil(L.length/N));page=Math.min(Math.max(page,0),P-1);$('n').textContent=`page ${page+1} of ${P} (${L.length} whistles)`;
 $('grid').replaceChildren(...L.slice(page*N,page*N+N).map(w=>{const b=document.createElement('button');b.className='card';
  const i=new Image();i.loading='lazy';i.src=w.f+'.png';i.alt=`Spectrogram of ${w.c} sub-type ${w.t}`;
  const h=document.createElement('div');h.textContent=`${w.c} · sub-type ${w.t}`;const m=document.createElement('small');m.textContent=`${w.r} at ${w.o}s · ${w.d}s · ${w.q??'?'} dB`;b.append(i,h,m);
  b.onclick=()=>{document.querySelector('.on')?.classList.remove('on');b.classList.add('on');A.src=w.f+'.wav';A.preservesPitch=false;A.playbackRate=+$('v').value;A.play()};return b}));scrollTo(0,0)}
const m=uniq(W,'c');opts($('c'),[['','all'],...Object.keys(m).sort((a,b)=>m[b]-m[a]).map(k=>[k,`${k} (${m[k]})`])]);
$('c').onchange=()=>{page=0;types();draw()};$('t').onchange=$('s').onchange=()=>{page=0;draw()};$('p').onclick=()=>{page--;draw()};$('x').onclick=()=>{page++;draw()};
A.onloadeddata=()=>{A.playbackRate=+$('v').value};types();draw();
</script>"""


def main() -> None:
    files = sorted(SRC.glob("*.parquet"))
    if not files:
        raise SystemExit("No data: run scripts/download_openwhistle.py classification")
    index = []
    for f in files:
        # small batches: each row carries a ~340 KB picture, so whole files would eat memory
        for batch in pq.ParquetFile(f).iter_batches(batch_size=64, columns=COLS):
            for r in batch.to_pylist():
                cls = NAMES[r["label"]]
                rel = f"{cls}/subtype_{r['whistle_type']:02d}/{r['name'].removeprefix('Exp_')}_{r['onset']:07.1f}s_{r['whistle_name']}"
                (OUT / rel).parent.mkdir(parents=True, exist_ok=True)
                for ext, col in ((".png", "f0_spectrogram"), (".wav", "audio")):
                    p = OUT / (rel + ext)
                    if not p.exists():
                        p.write_bytes(r[col]["bytes"])
                index.append(dict(f=rel, c=cls, t=r["whistle_type"], r=r["name"].removeprefix("Exp_"), o=round(r["onset"], 1),
                                  d=round(r["duration"], 2), q=None if r["snr_db"] is None else round(r["snr_db"], 1)))
        print(f.name, len(index), flush=True)
    index.sort(key=lambda w: (w["r"], w["o"]))
    (OUT / "whistles.js").write_text("const W=" + json.dumps(index))  # .js not .json: browsers block fetch() on file://
    (OUT / "index.html").write_text(PAGE)
    print(f"{len(index)} whistles in {OUT}")


if __name__ == "__main__":
    main()
