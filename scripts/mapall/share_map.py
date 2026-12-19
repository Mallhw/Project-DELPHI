"""Public version of the whistle map: share/map/points.csv for the web page, and share/map/whistle_map_x.png for posts.
    python scripts/mapall/share_map.py <cmp_cache folder>"""
import json, sys
from pathlib import Path
import numpy as np, pandas as pd, matplotlib; matplotlib.use("Agg"); import matplotlib.pyplot as plt, matplotlib.patheffects as pe
C=Path(sys.argv[1]); O=Path(__file__).resolve().parents[2]/"share/map"
M=pd.read_parquet(C/"all162k_meta.parquet").reset_index(drop=True); Y=np.load(C/"all162k_tsne.npy"); M["isl"]=pd.read_parquet(C/"all162k_islands.parquet").isl.to_numpy(); assert len(M)==len(Y)==161979
# name, colour, regions, region that carries the on-map label; drawn in this order, so orange ends up on top
K=[("Fragments or likely false alarms","#bdbdbd",[8,14,15,17,27,28],14),("Whistles with loud bursts","#ec4647",[11,16],16),("Noisy 2023 recordings","#6a4ce2",[21,23,25,26,29,30],29),("Single whistles, 2021–23","#00b894",[1,2,3,4,5,6,9,10,18],3),("Near expert-labelled whistles","#257de0",[20,22,24],22),("Same whistle, over and over","#f47230",[7,12,13,19],13)]
M["kind"]=M.isl.map({r:i for i,k in enumerate(K) for r in k[2]}); assert M.kind.notna().all()
lo,hi=Y.min(0),Y.max(0); s=(hi-lo).max(); P=((Y-lo-(hi-lo)/2)/s*20000).round().astype(int); M["x"],M["y"]=P[:,0],P[:,1]
T=["SW_Luna","SW_Neo","SW_Nikita","SW_Nana","SW_Yosefa","SW_Dana","SW_Shy","NSW_1"]; M["type_id"]=M.type.map({t:i+1 for i,t in enumerate(T)}).fillna(0).astype(int); M["year"]=M.year.where(M.year>0,0).astype(int)
M=M.sort_values("kind",kind="stable"); M[["x","y","kind","year","type_id"]].to_csv(O/"points.csv",index=False)
lab=[[int(v) for v in M[M.isl==k[3]][["x","y"]].median()] for k in K]; n=M.kind.value_counts().sort_index().tolist()
json.dump([dict(name=k[0],color=k[1],n=c,label=l) for k,c,l in zip(K,n,lab)],open(O/"kinds.json","w"),indent=1,ensure_ascii=False); print(dict(zip([k[0] for k in K],n))); print(M[M.kind==5].year.value_counts(normalize=True).round(3).to_dict()); print(M.type_id.value_counts().to_dict())
plt.rcParams.update({"font.family":"sans-serif","font.sans-serif":["Helvetica Neue","Arial","DejaVu Sans"],"text.color":"#161b1f"})
f=plt.figure(figsize=(16,9),facecolor="white"); a=f.add_axes([.36,.02,.63,.96]); a.set_aspect("equal"); a.axis("off")
for i,k in enumerate(K): d=M[M.kind==i]; a.scatter(d.x,d.y,s=1.5 if i else 1,c=k[1],lw=0,alpha=.75 if i else .55,rasterized=True)
f.text(.035,.86,"161,979 clips of\ndolphin sound,\nmapped by AI",fontsize=40,weight="bold",va="top",linespacing=1.05); f.text(.035,.585,"Each dot is one clip.\nDots close together sound alike.",fontsize=19,va="top",linespacing=1.4)
for i,(k,c) in enumerate(list(zip(K,n))[::-1]): y=.45-.052*i; f.text(.035,y,"●",fontsize=22,color=k[1],va="center"); f.text(.06,y,f"{k[0]}  {c:,}",fontsize=17,va="center")
f.text(.035,.055,"Some groups reflect the year and microphone, not the dolphins.\nGroup names are approximate. Data: OpenWhistle (Mustun et al. 2026), CC BY 4.0",fontsize=12,color="#4a545b",linespacing=1.5)
f.savefig(O/"whistle_map_x.png",dpi=150); print("image ok")
