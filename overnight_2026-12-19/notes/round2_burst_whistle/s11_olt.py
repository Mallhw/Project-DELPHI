"""Q3: Oltremare. D1 clusters on odd files, tested on even files; D2 frozen NSW_1 matcher. Also label coverage."""
from common import *; from clf import *; from burst import bursts; from s5_clf import pp; from s4_templates import medoids; import pickle
from scipy.ndimage import percentile_filter
LO,HI=-30,20; LB="/Users/matt/Worker/data/oltremare/labels/Vocalization_Labels/"
def labels():
    D=[]
    for q in sorted(glob.glob(LB+"*.txt")):
        if os.path.getsize(q): d=pd.read_csv(q,sep="\t",header=None,names=["a","b","l"]); d["f"]=os.path.basename(q)[:-4]; D.append(d)
    D=pd.concat(D); D["l"]=D.l.astype(str).str.strip().str.upper().replace({"W'":"W","WW":"W","PSB":"BPS","PBS":"BPS","B":"BPS","CT":"ECT"}); return D
def flat(l):
    k=l[:len(l)//200*200].reshape(-1,200); r=np.percentile(k,20,axis=1); r=np.minimum.reduce([np.r_[r[:1],r[:-1]],r,np.r_[r[1:],r[-1:]]]); from scipy.ndimage import uniform_filter1d as u   # local floor (1 s blocks, 3 s minimum, 15 s mean)
    r=u(percentile_filter(r,20,size=15),5); return l-np.interp(np.arange(len(l)),np.arange(len(r))*200+100,r)
def segs(L,v):
    e=np.flatnonzero(np.diff(np.r_[0,v.astype(int),0])); M=[]
    for a,b in zip(e[::2],e[1::2]):
        if b-a<6: continue
        if M and a-M[-1][1]<=30 and abs(L[a]-L[M[-1][1]-1])<.35: M[-1][1]=b
        else: M.append([a,b])
    return [(a,b) for a,b in M if 30<=b-a<=600 and v[a:b].mean()>.6]
def W(B,n):
    w=np.zeros(n,bool)
    for a,b,_ in B: w[np.arange(int(max(a+1,b-HI)),int(b-LO)+1)%n]=True
    return w
def shift(G,WS,N,ns=2000,seed=0):
    r=np.random.default_rng(seed); z=np.zeros(ns); ob=0
    for f,g in G.groupby("f"):
        w=WS[f]; n=N[f]; s=g.s.values; ob+=w[s].sum(); z+=w[(s[None]-r.integers(400,n-400,ns)[:,None])%n].sum(1)
    return ob,z
pv=lambda o,z:min(1,2*min((1+(z>=o).sum())/(1+len(z)),(1+(z<=o).sum())/(1+len(z))))
if __name__=="__main__":
    D=labels(); F=sorted(glob.glob(OUT+"olt/*.npy")); TT=pickle.load(open(OUT+"templates.pkl","rb")); MD=pickle.load(open(OUT+"clf.pkl","rb")); S=[];X=[];BB={"lo":{},"hi":{}};N={};R=[]
    for k,q in enumerate(F):
        f=os.path.basename(q)[:-4]; a=np.load(q); L,v=prep(a[0],a[1]/100); n=N[f]=len(L); lab=D[D.f==f]; wl=lab[lab.l.isin(["W","MW"])]
        for nm,row in (("lo",2),("hi",3)): BB[nm][f]=bursts(flat(a[row]/100.),ref=0.)
        for s,e in segs(L,v):
            y=L[s:e]; w=v[s:e]>0; j=np.arange(e-s); y=np.interp(np.linspace(0,e-s-1,32),j[w],y[w]); X.append(y); ov=((wl.a<e*.005)&(wl.b>s*.005)); S.append((f,k,s,e-s,bool(ov.any()),float(np.median(a[1][s:e][w])/100)))
        for s,d,c in cand(L,v,TT["NSW_1"]):
            x=feats(L,v,s,d,c)
            if x is not None: R.append((f,s,d,c,pp(MD["NSW_1"],x[None])[0],bool(((wl.a<(s+d)*.005)&(wl.b>s*.005)).any())))
    S=pd.DataFrame(S,columns="f k s d human db".split()); X=np.array(X); R=pd.DataFrame(R,columns="f s d c p human".split())
    print("files",len(F),"tracked segments",len(S),"overlapping a human whistle label",S.human.sum(),"| human W/MW labels",D.l.isin(["W","MW"]).sum())
    # coverage of labels against our burst finder, by 3-hour block
    bl=D[D.l.isin(["BPS","FB","ECT"])]; D["blk"]=D.f.str[6:11]; o=pd.DataFrame([dict(blk=f[6:11],f=f,auto=len(b),autohi=len(BB["hi"][f]),auto_s=sum(z-a for a,z,_ in b)*.005,hit=sum(((bl.f==f)&(bl.a<z*.005)&(bl.b>a*.005)).any() for a,z,_ in b)) for f,b in BB["lo"].items()])
    h=o.groupby("blk").agg(files=("f","size"),auto=("auto","sum"),autohi=("autohi","sum"),auto_in_label=("hit","sum")); h=h.join(D.pivot_table(index="blk",columns="l",values="a",aggfunc="size",fill_value=0)[["W","MW","BPS","FB","ECT","NOISE"]]); print(h.to_string())
    bp=D[D.l=="BPS"]; print("human BPS found by our finder:",np.mean([any(a*.005<q.b and z*.005>q.a for a,z,_ in BB["lo"].get(q.f,[])) for q in bp.itertuples() if q.f in N]).round(3))
    WS={f:W(b,N[f]) for f,b in BB["lo"].items()}; WH={f:W(b,N[f]) for f,b in BB["hi"].items()}
    Q=S[S.human]; Y=X[S.human.values]; odd=Q.k%2==1
    ob,z=shift(Q,WS,N); print(f"all whistles: linked {ob}/{len(Q)} shifted {z.mean():.1f} p {pv(ob,z):.4f}")
    act=set(h.index[(h.BPS>0)]); qa=Q[Q.f.str[6:11].isin(act)]; ob,z=shift(qa,WS,N); print(f"  in hours with any burst labels: {ob}/{len(qa)} shifted {z.mean():.1f} p {pv(ob,z):.4f}")
    Z=np.c_[Y,np.log2(Q.d.values*.005)[:,None]*.5]; rng=np.random.default_rng(0); io=np.flatnonzero(odd); sub=rng.permutation(io)[:1500]; K=20; T=medoids(Z[sub],K); cl=np.sqrt(((Z[:,None]-T[None])**2).mean(-1)).argmin(1); Q=Q.assign(cl=cl); tab=[]
    for c in range(K):
        a=Q[(Q.cl==c)&odd]; b=Q[(Q.cl==c)&~odd]
        if len(a)<15: continue
        o1,z1=shift(a,WS,N); o2,z2=shift(b,WS,N) if len(b) else (0,np.zeros(2)); o3,z3=shift(b,WH,N) if len(b) else (0,np.zeros(2)); tab.append(dict(cl=c,n_odd=len(a),link_odd=o1,exp_odd=z1.mean(),p_odd=pv(o1,z1),excess=(o1-z1.mean())/len(a),n_even=len(b),link_even=o2,exp_even=z2.mean(),p_even=pv(o2,z2),even_hi=o3,exp_hi=z3.mean(),f0=2**T[c,0],fmid=2**T[c,16],f1=2**T[c,31],dur=2**(T[c,32]*2)))
    tab=pd.DataFrame(tab).sort_values("excess",ascending=False); print(tab.round(3).to_string()); print("D1 = first row, even-file p")
    tab.to_csv(OUT+"olt_clusters.csv",index=False); Q.to_parquet(OUT+"olt_whistles.parquet"); R.to_parquet(OUT+"olt_nsw1.parquet"); pickle.dump((BB,N,T),open(OUT+"olt_b.pkl","wb"))
    for th in (.8,.5):
        for nm,g in (("all",R[R.p>th]),("in human whistle labels",R[(R.p>th)&R.human])):
            if len(g): ob,z=shift(g,WS,N); print(f"D2 NSW_1-shaped p>{th} {nm}: linked {ob}/{len(g)} shifted {z.mean():.2f} p {pv(ob,z):.4f}")
