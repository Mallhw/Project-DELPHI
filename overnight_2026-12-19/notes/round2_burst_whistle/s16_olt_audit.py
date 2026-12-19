import sys,os; sys.path.insert(0,os.path.dirname(os.path.abspath(__file__)))
from plotu import *; import pickle
BB,N,T=pickle.load(open(OUT+"olt_b.pkl","rb")); Q=pd.read_parquet(OUT+"olt_whistles.parquet"); R=pd.read_parquet(OUT+"olt_nsw1.parquet"); r=np.random.default_rng(4); W={os.path.basename(f)[:-4]:f for f in glob.glob("/Users/matt/Worker/data/oltremare/wav/*/*.wav")}
lk=lambda f,s:any(a<s and -30<=b-s<=20 for a,b,_ in BB["lo"][f]); Q["lk"]=[lk(f,s) for f,s in zip(Q.f,Q.s)]; R["lk"]=[lk(f,s) for f,s in zip(R.f,R.s)]
def fig(L,tag,nr):
    f,a=plt.subplots(nr,5,figsize=(25,4.1*nr))
    for ax in a.flat: ax.axis("off")
    for ax,q in zip(a.flat,L.itertuples()):
        t=q.s*.005; u=max(0,t-.7); x,sr=sf.read(W[q.f],start=int(u*192000),stop=int((t+q.d*.005+.3)*192000),dtype="float32"); ax.axis("on"); sg(ax,x[::1],sr,u-t,fmax=40000,n=512); ax.axvline(0,color="c",ls=":",lw=.8); ax.set_title(f"{q.f[4:15]} {t:.1f}s {getattr(q,'cl','')} {'L' if q.lk else '-'} p={getattr(q,'p',0):.2f}",fontsize=11)
    plt.tight_layout(); plt.savefig(IMG+tag+".png",dpi=42); plt.close()
k=Q.k%2==0
A=Q[k&Q.lk&(Q.cl==0)]; fig(A.iloc[r.permutation(len(A))[:12]],"olt_c0",3)
A=Q[k&Q.lk&Q.cl.isin([18,9,11,19])]; fig(A.iloc[r.permutation(len(A))[:28]],"olt_other",6)
A=Q[k&~Q.lk&Q.cl.isin([0,18,9,11,19])]; fig(A.iloc[r.permutation(len(A))[:40]],"olt_ctrl",8)
B=R[R.p>.8]; fig(pd.concat([B[B.lk],B[~B.lk].sort_values("p",ascending=False)[:18]]),"olt_nsw1",5)
