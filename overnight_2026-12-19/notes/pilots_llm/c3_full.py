"""Full stream: every unit = [gap bin][duration bin][shape code]; GPT and count model on the interleaved stream; then D: sampling and comparison."""
import pickle,time
from lib import *
from c2_gpt import data
V=75; CTX=48; D=pd.read_parquet(OUT+'/units.parquet'); D=D[D.split!='drop'].reset_index(drop=True)
Y=np.c_[D.gbin,D.dbin+6,D.tok64+11].reshape(-1); D3=D.loc[np.repeat(np.arange(len(D)),3),['segment','block','grp','year','split']].reset_index(drop=True); D3['y']=Y; sp=D3.split.to_numpy()
tr,va,te=[data(D3,sp==s,V,CTX) for s in ('train','val','test')]; ye,yv=te.y,va.y; un=te.n//3; kind=te.n%3; ok=un>0; R=dict(meta=te.df[['segment','block','grp','year']].assign(unit=un,kind=kind,y=ye).reset_index(drop=True),note={})
t0=time.time(); sc=lambda P:bits(P,yv)[va.n>=3].mean(); best=None
for o in [1,2,3,4,5,6,7,8,10]:
    g=min([NGram(o,V,'mp',s).fit(tr.Q) for s in [5,20,50,100,200]],key=lambda g:sc(g.pred(va.Q))); v=sc(g.pred(va.Q)); R[f'ngram{o}']=bits(g.pred(te.Q),ye).astype(np.float32); print('order',o,g.s,round(v,4),[R[f'ngram{o}'][ok&(kind==k)].mean().round(4) for k in range(3)],flush=True)
    if best is None or v<best[0]: best=(v,g)
G=best[1]; R['note']['ngram']=(G.o,G.s); NET=[]
for s in range(2):
    net=TF(V,ctx=CTX,**pickle.load(open(OUT+'/c2_main64.pkl','rb'))['note']['cfg'][0]); v=train(net,tr,va,epochs=20,bs=1024,seed=s,pat=3,bucket=True,lr=1e-3); P=predict(net,te); R[f'tf_s{s}']=bits(P,ye).astype(np.float32); NET.append(net)
    print('tf',s,v,[R[f'tf_s{s}'][ok&(kind==k)].mean().round(4) for k in range(3)],round(time.time()-t0),flush=True)
    for k in [3,6,9,12,24]: R[f'tf_s{s}_k{k}']=bits(predict(net,te,k),ye).astype(np.float32)     # k counts tokens back from the target
    torch.save({a:b.cpu() for a,b in net.state_dict().items()},f'{OUT}/net_full_s{s}.pt')
pickle.dump(R,open(OUT+'/c3_full.pkl','wb'))
# ---- D sampling. lengths copied from real held-out segments (tuning+test blocks); no length is learned
real=[q for w in (va,te) for q in w.Q]; real=[q[:90] for q in real]; L=np.array([len(q) for q in real]); rng=np.random.default_rng(0)
def allowed(i): a=np.zeros(V,bool); a[[slice(0,6),slice(6,11),slice(11,75)][i%3]]=True; return a
def samp(prob):
    X=np.zeros((len(L),L.max()),int)
    for i in range(L.max()):
        ix=np.flatnonzero(L>i); P=prob(X[ix,:i],i)*allowed(i); lost=1-P.sum(1); P/=P.sum(1,keepdims=True); X[ix,i]=np.minimum((P.cumsum(1)<rng.random((len(ix),1))).sum(1),V-1)
        if i<6: print('mass on wrong token kind',i,lost.mean().round(5))
    return [x[:l] for x,l in zip(X,L)]
@torch.no_grad()
def ptf(C,i):
    NET[0].eval(); W=np.c_[np.full(len(C),V),C][:, :] if i<=CTX else np.c_[np.full(len(C),V),C[:,-CTX:]]; return np.concatenate([torch.softmax(NET[0](torch.tensor(W[a:a+2048],device=DEV)),-1).cpu().numpy() for a in range(0,len(W),2048)]).astype(float)
png=lambda C,i:np.stack([G.p(tuple(([-1]+list(map(int,c)))[-(G.o-1):])) for c in C])
Gu=min([NGram(1,V)],key=lambda g:0); cnt=np.zeros((3,V)); 
for q in tr.Q: np.add.at(cnt,(np.arange(len(q))%3,q),1)
puni=lambda C,i:np.repeat((cnt[i%3]/cnt[i%3].sum())[None],len(C),0)
S=dict(gpt=samp(ptf),ngram=samp(png),unigram=samp(puni)); pick=rng.choice(len(tr.Q),len(tr.Q),replace=False); by={}
for i in pick: by.setdefault(len(tr.Q[i][:90]),[]).append(i)          # real training segments of the same lengths = reference for real-vs-real
S['real_train']=[tr.Q[by[l][rng.integers(len(by[l]))]][:90] if l in by else tr.Q[pick[0]][:90] for l in L]; S['real']=real
pickle.dump(S,open(OUT+'/d_samples.pkl','wb')); print('samples done',round(time.time()-t0),flush=True)
def mi(a,b,K=64):
    c=np.zeros((K,K)); np.add.at(c,(a,b),1); N=c.sum(); e=c.sum(1,keepdims=True)*c.sum(0,keepdims=True)/N**2; p=c/N; m=p>0; return (p[m]*np.log2(p[m]/e[m])).sum()-((c>0).sum()-(c.sum(1)>0).sum()-(c.sum(0)>0).sum()+1)/(2*N*np.log(2))   # Miller-Madow
def jsd(a,b): a,b=a/a.sum(),b/b.sum(); m=(a+b)/2; f=lambda p:(p[p>0]*np.log2(p[p>0]/m[p>0])).sum(); return (f(a)+f(b))/2
def stats(Q):
    sh=[q[2::3]-11 for q in Q]; o={'shape':np.bincount(np.concatenate(sh),minlength=64),'gap':np.bincount(np.concatenate([q[3::3] for q in Q]),minlength=6),'dur':np.bincount(np.concatenate([q[1::3]-6 for q in Q]),minlength=5)}
    r={}; a=np.concatenate([s[:-1] for s in sh]); b=np.concatenate([s[1:] for s in sh]); r['repeat rate']=(a==b).mean()
    for l in (1,2,3,5): r[f'MI lag {l} (bits)']=mi(np.concatenate([s[:-l] for s in sh if len(s)>l]),np.concatenate([s[l:] for s in sh if len(s)>l]))
    run=np.concatenate([np.diff(np.flatnonzero(np.r_[True,s[1:]!=s[:-1],True])) for s in sh]); r['share of runs >=3']=(run>=3).mean(); r['mean run']=run.mean(); r['distinct shapes / segment (6+ units)']=np.mean([len(set(s))/len(s) for s in sh if len(s)>=6])
    r['A-B-A share']=np.mean([s[i]==s[i+2] and s[i]!=s[i+1] for s in sh for i in range(len(s)-2)]); r['MI gap->repeat']=mi(np.concatenate([q[3::3] for q in Q]),(a==b).astype(int),6); return r,o
ref=stats(real)[1]; T={}
for m,Q in S.items(): r,o=stats(Q); T[m]={**r,**{f'JSD {k} vs real':jsd(o[k],ref[k]) for k in ref}}
T=pd.DataFrame(T)[['real','real_train','gpt','ngram','unigram']]; print(T.round(4).to_string()); T.to_csv(OUT+'/d_stats.csv')
# ---- can a classifier tell them apart? 5-fold, segments of >=3 units, folds by index pair (same length)
from sklearn.metrics import roc_auc_score
keep=L>=9; U={}
for m in ['gpt','ngram','unigram','real_train']:
    A=[q for q,k in zip(real,keep) if k]; B=[q for q,k in zip(S[m],keep) if k]; fo=rng.permutation(len(A))%5; pr=np.zeros(2*len(A)); y=np.r_[np.ones(len(A)),np.zeros(len(B))].astype(int); fo2=np.r_[fo,fo]
    X=np.full((2*len(A),91),V+1); 
    for i,q in enumerate(A+B): X[i,-len(q)-1]=V; X[i,-len(q):]=q
    for k in range(5):
        torch.manual_seed(k); net=TF(V,d=64,L=2,drop=.2,ctx=91).to(DEV); net.o=nn.Linear(64,2).to(DEV); opt=torch.optim.AdamW(net.parameters(),1e-3,weight_decay=.05); it=np.flatnonzero((fo2!=k)&(fo2!=(k+1)%5)); iv=np.flatnonzero(fo2==(k+1)%5); ie=np.flatnonzero(fo2==k); bst=(0,None)
        pp=lambda ix:(net.eval(),np.concatenate([torch.softmax(net(torch.tensor(X[ix[a:a+1024]],device=DEV)),-1)[:,1].detach().cpu().numpy() for a in range(0,len(ix),1024)]))[1]
        for ep in range(12):
            net.train(); p=rng.permutation(it)
            for a in range(0,len(p),256): l=F.cross_entropy(net(torch.tensor(X[p[a:a+256]],device=DEV)),torch.tensor(y[p[a:a+256]],device=DEV)); opt.zero_grad(); l.backward(); opt.step()
            with torch.no_grad(): a=roc_auc_score(y[iv],pp(iv)); 
            if a>bst[0]:
                with torch.no_grad(): bst=(a,pp(ie))
        pr[ie]=bst[1]
    b=[roc_auc_score(y[r],pr[r]) for r in (lambda z:[np.r_[i,i+len(A)] for i in z])([rng.integers(0,len(A),len(A)) for _ in range(300)])]; U[m]=(roc_auc_score(y,pr),*np.quantile(b,[.025,.975])); print('real vs',m,np.round(U[m],3),'n segments',len(A),flush=True)
pickle.dump(U,open(OUT+'/d_auc.pkl','wb'))
