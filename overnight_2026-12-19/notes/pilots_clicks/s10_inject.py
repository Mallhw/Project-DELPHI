"""Artefact test for pilot 3: plant real bursts at random times, rerun BOTH detectors, and see what 'during whistle' ratio random bursts would give."""
import sys,os,io,time,resource; os.environ["HF_HUB_OFFLINE"]="1"; sys.dont_write_bytecode=True; sys.path.insert(0,os.path.dirname(os.path.abspath(__file__)))
from common import *
from multiprocessing import Pool
from scipy.signal import butter,sosfiltfilt,find_peaks
from s2_events import clean,runs,jit
from s9_whistles import stat,NB
SOS=butter(4,15000,"hp",fs=96000,output="sos"); LO=butter(4,3000,"hp",fs=96000,output="sos"); B=12
def peaks(x):
    h=sosfiltfilt(SOS,x); e=np.abs(h); n=len(e)//B; e=e[:n*B].reshape(n,B).max(1); m=np.median(e)+1e-9; pk,_=find_peaks(e,height=8*m,distance=6,prominence=5*m)
    return np.array([j*B+np.argmax(np.abs(h[j*B:(j+1)*B])) for j in pk])/96.,e[pk]/m,m
def prep(a):
    cid,bc,b0,b1,kind,seed=a; r=np.random.default_rng(seed); x=load(cid); y=load(bc); s=y[max(0,int(b0*96)-200):int(b1*96)+200].copy(); my=peaks(y)[2]; mx=peaks(x)[2]
    s=sosfiltfilt(LO,s)*np.hanning(len(s)).clip(0,.02)/.02*mx/my; st=int(r.uniform(4800,len(x)-len(s)-100)); z=x.copy(); z[st:st+len(s)]+=s
    t,h,_=peaks(z); k=clean(t,h); t,h=t[k],h[k]; ok=[]
    for u,v in runs(t,h):
        g=np.diff(t[u:v+1])
        if v-u+1>=12 and jit(g)<.15 and np.median(g)>=2 and t[u]>=st/96-5 and t[v]<=(st+len(s))/96+5: ok.append(t[u])
    return x,z.astype("f4"),(st+200)/96000,(st+len(s)-200)/96000,(min(ok)/1000 if ok else np.nan)
if __name__=="__main__":
    sys.path.insert(0,"/Users/matt/Worker/projects/Project-DELPHI/ext/OpenWhistle/cnn")
    import torch; from pathlib import Path
    from inference import load_inference_model,predict_batch; from utils.model import build_spectrogram_plan,make_spectrogram_batch; from huggingface_hub import hf_hub_download
    det=load_inference_model(Path(hf_hub_download("dolphinteam/OpenWhistle-CNN-VGG16","model_vgg_final_best.pt")),cpu_only=not torch.backends.mps.is_available()); SC=det.spectrogram_config; FS=SC.target_fs; WIN=round(SC.sliding_window*FS); plan=build_spectrogram_plan(FS,SC); print("fs",FS,"win",SC.sliding_window)
    def score(x): n=len(x)//WIN; im,_=make_spectrogram_batch(x,FS,0,n,SC,plan); return np.concatenate([predict_batch(det,im[i:i+32]) for i in range(0,len(im),32)])
    def ev(s): p=np.r_[0,(s>=.5).astype(int),0]; d=np.flatnonzero(np.diff(p)).reshape(-1,2)*.4; return d
    r=np.random.default_rng(0); R=pd.read_parquet(OUT+"runs.parquet"); c=pd.read_parquet(OUT+"clips.parquet").set_index("cid"); wh={k:g[["t0","t1"]].values for k,g in pd.read_parquet(OUT+"whistles.parquet").groupby("cid")}
    S=strict(R); S=S[(S.gap<15)&(S.t0>60)]; free=[k for k in S.index if not ((S.cid[k] in wh) and ((wh[S.cid[k]][:,0]<S.t1[k]/1000)&(wh[S.cid[k]][:,1]>S.t0[k]/1000)).any())]; S=S.loc[free]
    bz=buzz(); bad=set(R[R.shuf==0].cid)|bz; pool=[k for k in c.index if k not in bad and 6<c.dur[k]<25]; N=600; T=r.choice(pool,N,replace=False); J=[]
    for i,q in enumerate(T):
        y=S[(S.year<2022)==(c.year[q]<2022)]; b=y.iloc[r.integers(len(y))]; J.append((q,b.cid,b.t0,b.t1,0,i))
    print("burst sources",len(S),"host clips",N); D=[];F=[];t0=time.time()
    import gc; gc.collect()   # one process, one clip at a time (shared-machine memory rules)
    if True:
        for (x,z,a,e,on),j in ((prep(j),j) for j in J):
            s0,s1=score(x),score(z); w0,w1=ev(s0),ev(s1); i0,i1=int(a/.4),min(int(e/.4),len(s0)-1); F+=[(s0[i]>=.5,s1[i]>=.5) for i in range(i0,i1+1) if i<len(s0)]
            if len(D)%50==0: torch.mps.empty_cache(); print(len(D),round(time.time()-t0),'peak RSS GB',round(resource.getrusage(resource.RUSAGE_SELF).ru_maxrss/1e9,2),'mps GB',round(torch.mps.driver_allocated_memory()/1e9,2),flush=True)
            D.append((j[0],len(x)/96000,on,a,w0,w1,((w0[:,0]<=a)&(w0[:,1]>a)).any() if len(w0) else False))
    F=np.array(F); print("time",round(time.time()-t0)); print("windows touched by a planted burst: whistle kept",F[F[:,0],1].mean(),F[:,0].sum(),"| no-whistle window turned into whistle",F[~F[:,0],1].mean(),(~F[:,0]).sum())
    ins=np.array([d[6] for d in D]); f=np.array([np.isfinite(d[2]) for d in D]); print("planted burst found again: inside whistle",f[ins].mean(),ins.sum(),"outside",f[~ins].mean(),(~ins).sum())
    def ratio(X):
        rr=np.random.default_rng(1); o=np.array([stat(np.array([t]),w) for t,w,du in X]); n=np.mean([sum(stat(np.array([(t+rr.uniform(0,du))%du]),w) for t,w,du in X) for _ in range(40)],0); bs=np.array([o[rr.integers(0,len(o),len(o))].sum(0) for _ in range(400)])/n; return o.sum(0)/n,np.quantile(bs,.025,0),np.quantile(bs,.975,0)
    for nm,X in (("true plant time, original whistles (should be 1)",[(d[3],d[4],d[1]) for d in D if len(d[4])]),("found bursts, rerun whistles = artefact-only ratio",[(d[2],d[5],d[1]) for d in D if len(d[5]) and np.isfinite(d[2])]),("found bursts, original whistles",[(d[2],d[4],d[1]) for d in D if len(d[4]) and np.isfinite(d[2])])):
        o,l,h=ratio(X); print(nm,len(X)); print(pd.DataFrame(dict(bin=NB,ratio=o.round(2),lo=l.round(2),hi=h.round(2))).T.to_string(header=False))
