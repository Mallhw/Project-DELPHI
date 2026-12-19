"""Pilot burst detector + ridge + paired planted bursts on Oltremare wavs streamed out of the rar files (nothing unpacked to disk). Resumable per wav.
usage o3_audio.py D rar [rar...]"""
import sys,subprocess,io,os; sys.dont_write_bytecode=True; D=sys.argv[1]; RAR=sys.argv[2:]; sys.path[:0]=[D,D+"/../pilots_clicks"]; sys.argv=[sys.argv[0],D,"plant","0","1"]
from w1_ridge import *
from scipy.signal import resample_poly
A=pd.read_csv(D+"/out/olt_labels.csv"); lib=np.load(D+"/out/burstlib.npz"); lib=[lib[k].astype("f4") for k in lib.files]; T=D+"/out/olt/"; os.makedirs(T,exist_ok=True)
BL=15*96000; PAD=48000
def one(b,x):
    r=np.random.default_rng(int(b[9:15])); n=len(x); ev=[]; med=np.zeros(n//BL+1)
    for q,a in enumerate(range(0,n,BL)):       # 15 s blocks, own noise median, 0.5 s margins; keep bursts that start inside the block
        s=max(0,a-PAD); y=x[s:a+BL+PAD]; 
        if len(y)<9600: continue
        h,e=env(y); m=med[q]=np.median(e)+1e-9
        ev+=[(s/96+d[0],s/96+d[1],d[2],d[3],m) for d in det(h,e,m,200) if a<=s+d[0]*96<a+BL]
    w=A[(A.file==b)&A.k.isin(["W","MW"])][["t0","t1"]].values; pl=[]
    if len(w):
        for j in r.integers(0,len(w),min(60,3*len(w))):
            s=lib[r.integers(len(lib))]; t=r.uniform(*w[j]); lv=r.choice([.6,1.,2.]); u=None
            for _ in range(50):
                v=t+r.choice([-1,1])*r.uniform(3,30)
                if 2<v<n/96000-3 and not ((w[:,0]<v+.6)&(w[:,1]>v-.1)).any(): u=v;break
            if u is None or not 2<t<n/96000-3: continue
            for inside,v in ((1,t),(0,u)):
                st=int(v*96000)-200; a0=st-96000; m=med[min(st//BL,len(med)-1)]; y=x[a0:st+len(s)+96000].copy(); base=det(*env(y),m); y[96000:96000+len(s)]+=s*m*lv; dd=det(*env(y),m)
                f=any(abs(d[0]-(96000+200)/96)<60 for d in dd); pl.append((inside,lv,v,j,f,any(abs(d[0]-(96000+200)/96)<60 for d in base)))
    np.savez(T+b+".npz",ev=np.array(ev).reshape(-1,5),pl=np.array(pl,float).reshape(-1,6),ridge=rdg(x),n=n)
for R in RAR:
    L=[l for l in subprocess.run(["/usr/bin/bsdtar","-tf",R],capture_output=True,text=True).stdout.split("\n") if l.endswith(".wav")]
    for l in L:
        b=os.path.basename(l)[:-4]
        if os.path.exists(T+b+".npz"): continue
        q=subprocess.run(["/usr/bin/bsdtar","-xOf",R,l],capture_output=True).stdout
        try: z,sr=sf.read(io.BytesIO(q),dtype="int16")
        except Exception as ex: print("bad",b,ex,flush=True); continue
        del q; z=z if z.ndim==1 else z[:,0]; assert sr==192000,(b,sr)
        x=np.concatenate([resample_poly(z[max(0,a-1920):a+9600000+1920].astype("f4")/32768,1,2)[(960 if a else 0):][:min(4800000,(len(z)-a)//2)] for a in range(0,len(z),9600000)]).astype("f4"); del z
        one(b,x); print(b,len(x)/96000,flush=True)
