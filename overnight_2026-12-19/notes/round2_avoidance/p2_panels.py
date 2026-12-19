"""Blinded panels: only sound up to 25 ms before the reference time. Key saved, not printed. Also ridge contrast bins at -60 ms, real vs chance."""
import sys,glob; D=sys.argv[1]; import numpy as np,pandas as pd,matplotlib; matplotlib.use("Agg"); import matplotlib.pyplot as plt
S=[];LV=[];K=[]; r=np.random.default_rng(8)
for f in sorted(glob.glob(D+"/out/slices/*.npz")):
    z=np.load(f); lv=z["LV"].reshape(-1,3,140); c=lv[:,2,100-12]; K.append(pd.DataFrame(dict(f=f,i=range(len(c)),kind=z["kind"],cid=z["cid"],t=z["t"],c=c)))
K=pd.concat(K,ignore_index=True); K["bin"]=pd.cut(K.c,[-99,5,7,9,12,16,99]); q=K.groupby(["bin","kind"],observed=True).size().unstack(); s=q/q.sum(); s["ratio"]=s.burst/s.chance; print(q); print(s.round(3))
K["cat"]=np.where(K.c>9,"strong",np.where(K.c>7,"mid","none")); P=pd.concat([K[(K.cat==a)&(K.kind==b)].sample(n,random_state=4) for a,n in (("strong",25),("mid",25),("none",10)) for b in ("burst","chance")]); P=P.sample(frac=1,random_state=9).reset_index(drop=True); P.to_csv(D+"/out/panel_key.csv",index=False)
for pg in range(3):
    fig,ax=plt.subplots(5,8,figsize=(18,15))
    for n,a in zip(range(pg*40,pg*40+40),ax.flat):
        p=P.loc[n]; a.imshow(np.load(p.f)["S"][p.i].T,origin="lower",aspect="auto",cmap="gray_r",extent=[-1,0,2.5,24],vmin=20,vmax=230); a.set_title(str(n),fontsize=10); a.set_xticks([]); a.set_yticks([])
    plt.tight_layout(pad=.3); plt.savefig(D+f"/out/panels{pg}.png",dpi=75); plt.close()
