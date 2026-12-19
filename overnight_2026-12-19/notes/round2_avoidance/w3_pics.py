"""Pictures to choose the ridge whistle definition (no timing ratios looked at)"""
import sys; sys.dont_write_bytecode=True; D=sys.argv[1]; sys.path[:0]=[D,D+"/../pilots_clicks"]; sys.argv=[sys.argv[0],D,"real","0","1"]
from w1_ridge import *
import matplotlib; matplotlib.use("Agg"); import matplotlib.pyplot as plt
from whdef import whis
B=pd.read_csv(D+"/out/bursts.csv"); W_=pd.read_csv(D+"/out/cnnwh.csv"); fs=[f for f in os.listdir(D+"/out/real")][:40]; r=np.random.default_rng(3); C=r.permutation([int(k) for f in fs for k in np.load(D+"/out/real/"+f).files if B["dur"][B.cid==int(k)].iloc[0]<14])[:10]
fig,ax=plt.subplots(10,1,figsize=(15,26))
for a,cid in zip(ax,C):
    for q,x in fetch(cid//1000,{cid}): pass
    a.specgram(x,NFFT=1024,Fs=96000,noverlap=768,cmap="gray_r",vmin=-130,vmax=-60); a.set_ylim(0,48000); R=np.load(D+f"/out/real/{cid//1000:03d}.npz")[str(cid)]
    for s,e in whis(R): a.plot([s,e],[24500]*2,"r",lw=4)
    for s,e in W_[W_.cid==cid][["t0","t1"]].values: a.plot([s,e],[27500]*2,"b",lw=4)
    for s,e in B[B.cid==cid][["t0","t1"]].values/1000: a.plot([s,e],[45000]*2,"g",lw=6)
    a.set_title(str(cid),fontsize=7)
plt.tight_layout(); plt.savefig(D+"/out/pics.png",dpi=60)
