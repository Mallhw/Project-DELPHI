"""Cut ridge-independent evidence around every burst onset and 2 chance times in the same clips (whistle_perm-like chance: burst times rotated). Saves levels and a small picture BEFORE onset only."""
import sys,os; sys.dont_write_bytecode=True; D=sys.argv[1]; sys.path[:0]=[D,D+"/../pilots_clicks"]; sys.argv=[sys.argv[0],D,"real","0","1"]
from w1_ridge import *; A0=.05
B=pd.read_csv(D+"/out/bursts.csv"); T=D+"/out/slices/"; os.makedirs(T,exist_ok=True)
for i in range(len(FILES)):
    g=B[B.cid//1000==i]
    if not len(g) or os.path.exists(T+f"{i:03d}.npz"): continue
    M=[];S=[];LV=[];Z=np.load(D+f"/out/real/{i:03d}.npz")
    for cid,x in fetch(i,set(g.cid)):
        r=np.random.default_rng(cid); L=len(x)/96000; t=g.t0[g.cid==cid].values/1000; R=Z[str(cid)]; f,lv=rc.spec(x,96000,512); lo=np.median(lv[:,(f>6000)&(f<18000)],1); hi=np.median(lv[:,(f>24000)&(f<44000)],1); sp=None; f2,sp=rc.spec(x,96000,2048); k=(f2>2500)&(f2<24000); sp=sp[:,k]
        for kind,tt in (("burst",t),("chance",A0+(t-A0+r.uniform(0,L-.11))%(L-.11)),("chance",A0+(t-A0+r.uniform(0,L-.11))%(L-.11))):
            for u in tt:
                j=int(u/.005); a=j-200; n=len(sp)
                if a<0 or j+40>=n or j+40>=R.shape[1]: continue
                q=sp[a:j-5:3,::2]; S.append(((q-np.percentile(q,20))*5).clip(0,255).astype("u1")); LV.append(np.r_[lo[j-100:j+40],hi[j-100:j+40],R[1][j-100:j+40]/100.].astype("f4")); M.append((cid,kind,u))
    np.savez_compressed(T+f"{i:03d}.npz",S=np.array(S),LV=np.array(LV),cid=[m[0] for m in M],kind=[m[1] for m in M],t=[m[2] for m in M]); print(i,len(M),flush=True)
