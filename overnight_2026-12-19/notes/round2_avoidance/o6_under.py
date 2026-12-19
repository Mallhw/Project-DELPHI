"""Blind picture check: ridge 'whistles' under a human pulse label but with no whistle label (A), vs labelled whistles not under pulses (B), vs unlabelled, not under pulses (C)"""
import sys,glob,os,subprocess,io; sys.dont_write_bytecode=True; D=sys.argv[1]; R=sys.argv[2:]; sys.path.insert(0,D); sys.argv=[sys.argv[0],D]
import numpy as np,pandas as pd,soundfile as sf; from o2_test import A; from whdef import whis; from nulls import merge
import matplotlib; matplotlib.use("Agg"); import matplotlib.pyplot as plt
ov=lambda x,v:len(v)>0 and ((v[:,0]<x[1])&(v[:,1]>x[0])).any(); L=[]
idx={}
for q in R:
    for l in subprocess.run(["/usr/bin/bsdtar","-tf",q],capture_output=True,text=True).stdout.split("\n"):
        if l.endswith(".wav"): idx[os.path.basename(l)[:-4]]=(q,l)
for f in sorted(glob.glob(D+"/out/olt/*.npz")):
    b=os.path.basename(f)[:-4]; z=np.load(f)["ridge"]; a=A[A.file==b]; wl=a[a.k.isin(["W","MW"])][["t0","t1"]].values; pu=a[a.k.isin(["BPS","ECT","FB"])][["t0","t1"]].values
    for x in whis(z):
        if np.std(z[0][int(x[0]/.005):int(x[1]/.005)])<=80 or x[1]-x[0]<.15: continue
        L.append((b,x[0],x[1],{(0,1):"A",(1,0):"B",(0,0):"C",(1,1):"D"}[(int(ov(x,wl)),int(ov(x,pu)))]))
L=pd.DataFrame(L,columns="file a b c".split()); print(L.c.value_counts().to_dict()); P=pd.concat([L[(L.c==c)&L.file.isin(idx)].sample(n,random_state=2) for c,n in (("A",24),("B",8),("C",8))]).sample(frac=1,random_state=3).reset_index(drop=True); P.to_csv(D+"/out/olt_under_key.csv",index=False)
fig,ax=plt.subplots(5,8,figsize=(18,15)); ax=ax.flat
for b,g in P.groupby("file"):
    z,sr=sf.read(io.BytesIO(subprocess.run(["/usr/bin/bsdtar","-xOf",*idx[b]],capture_output=True).stdout),dtype="int16")
    for i,p in g.iterrows():
        m=(p.a+p.b)/2; s=max(0,int((m-.75)*sr)); y=z[s:s+int(1.5*sr)].astype(float)/32768; ax[i].specgram(y,NFFT=4096,Fs=sr,noverlap=3500,cmap="gray_r",vmin=-130,vmax=-75); ax[i].set_ylim(2500,26000); ax[i].plot([p.a-s/sr,p.b-s/sr],[25000]*2,"r",lw=3); ax[i].set_title(i,fontsize=10); ax[i].set_xticks([]); ax[i].set_yticks([])
plt.tight_layout(pad=.3); plt.savefig(D+"/out/olt_under.png",dpi=72)
