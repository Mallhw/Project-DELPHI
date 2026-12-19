"""Look at human BPS labels against the detector"""
import sys,subprocess,io,numpy as np,pandas as pd,soundfile as sf; D,R,b=sys.argv[1:4]
import matplotlib; matplotlib.use("Agg"); import matplotlib.pyplot as plt
L=subprocess.run(["/usr/bin/bsdtar","-tf",R],capture_output=True,text=True).stdout.split("\n"); l=[q for q in L if b in q][0]; z,sr=sf.read(io.BytesIO(subprocess.run(["/usr/bin/bsdtar","-xOf",R,l],capture_output=True).stdout),dtype="int16")
A=pd.read_csv(D+"/out/olt_labels.csv"); a=A[A.file==b]; e=np.load(D+f"/out/olt/{b}.npz")["ev"]; S=a[a.k=="BPS"].head(8); fig,ax=plt.subplots(8,1,figsize=(15,26)); c={"W":"r","MW":"m","BPS":"g","ECT":"b","FB":"c","NOISE":"y"}
for x,(_,s) in zip(ax,S.iterrows()):
    t=max(0,s.t0-1.5); y=z[int(t*sr):int((t+5)*sr)].astype(float)/32768; x.specgram(y,NFFT=2048,Fs=sr,noverlap=1700,cmap="gray_r",vmin=-135,vmax=-75); x.set_ylim(0,96000)
    for _,q in a[(a.t1>t)&(a.t0<t+5)].iterrows(): x.plot([q.t0-t,q.t1-t],[80000+3000*list(c).index(q.k)%5]*2,c[q.k],lw=5); x.text(q.t0-t,84000,q.k,color=c[q.k])
    for q in e: 
        if t<q[0]/1000<t+5: x.plot([q[0]/1000-t,q[1]/1000-t],[70000]*2,"k",lw=5)
    x.set_xlim(0,5); x.set_title(f"{b} {t:.1f}",fontsize=8)
plt.tight_layout(); plt.savefig(D+"/out/olt_pics.png",dpi=58)
