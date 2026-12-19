"""Assemble parts into candidate calls. Windows were set on the discovery half (lags in work/lags + pair examples).
Parts: 1=burst1  V=dip whistle  2=burst2  F=falling whistle."""
import sys,os;sys.path.insert(0,os.path.dirname(os.path.abspath(__file__)))
import numpy as np,pandas as pd,glob
H=os.path.dirname(os.path.abspath(__file__))
TV,TF=.20,8.; TVs,TFs=.25,10.   # thresholds with a burst pair / without it
def census(B,V,F):
    """B: array on,off,level (>=60 ms); V,F: arrays t,score. returns list of dict; each event used once, fullest form first"""
    C=[];ub=set();uv=set();uf=set()
    def bestV(a,b,th): 
        c=[i for i in range(len(V)) if i not in uv and a<=V[i,0]<=b and V[i,1]>=th];return max(c,key=lambda i:V[i,1]) if c else None
    def bestF(a,b,th):
        c=[i for i in range(len(F)) if i not in uf and a<=F[i,0]<=b and F[i,1]>=th];return max(c,key=lambda i:F[i,1]) if c else None
    d=B[:,1]-B[:,0] if len(B) else np.empty(0);P=[]
    for i in range(len(B)):
        for j in range(i+1,len(B)):
            iv=B[j,0]-B[i,0]
            if iv>.5: break
            if .18<=iv and .08<=d[i]<=.25 and d[j]>=.08 and B[j,0]-B[i,1]>=.05 and not any(d[k]>=.08 for k in range(i+1,j)):
                v=bestV(B[i,1]-.03,B[j,0]+.02,TV);f=bestF(B[j,1]-.08,B[j,1]+.12,TF);P.append(((v is not None)+(f is not None),-(abs(iv-.33)),i,j))
    def add(form,i=None,v=None,j=None,f=None):
        if i is not None: ub.add(i)
        if j is not None: ub.add(j)
        if v is not None: uv.add(v)
        if f is not None: uf.add(f)
        C.append(dict(form=form,on1=B[i,0] if i is not None else np.nan,off1=B[i,1] if i is not None else np.nan,lev1=B[i,2] if i is not None else np.nan,dip=V[v,0] if v is not None else np.nan,vs=V[v,1] if v is not None else np.nan,on2=B[j,0] if j is not None else np.nan,off2=B[j,1] if j is not None else np.nan,lev2=B[j,2] if j is not None else np.nan,tf=F[f,0] if f is not None else np.nan,fs=F[f,1] if f is not None else np.nan))
    for want in (2,1,0):
        for n,_,i,j in sorted(P,reverse=True):
            if n!=want or i in ub or j in ub: continue
            v=bestV(B[i,1]-.03,B[j,0]+.02,TV);f=bestF(B[j,1]-.08,B[j,1]+.12,TF)
            if (v is not None)+(f is not None)<want or want==0: continue
            add(('1V2F' if f is not None else '1V2-') if v is not None else '1-2F',i,v,j,f)
    for v in np.argsort(-V[:,1]) if len(V) else []:   # forms without a burst pair, anchored on a strong V
        if v in uv or V[v,1]<TVs: continue
        t=V[v,0];b2=[j for j in range(len(B)) if j not in ub and d[j]>=.06 and t+.07<=B[j,0]<=t+.24];b1=[i for i in range(len(B)) if i not in ub and d[i]>=.06 and t-.12<=B[i,1]<=t+.03]
        if b2:
            j=b2[0];f=bestF(B[j,1]-.08,B[j,1]+.12,TF);add(('1' if b1 else '-')+'V2'+('F' if f is not None else '-'),b1[0] if b1 else None,v,j,f)
        else:
            f=bestF(t+.18,t+.5,TFs);add(('1' if b1 else '-')+'V-'+('F' if f is not None else '-'),b1[0] if b1 else None,v,None,f)
    for n,_,i,j in sorted(P,reverse=True):
        if i not in ub and j not in ub: add('1-2-',i,None,j,None)
    for f in np.argsort(-F[:,1]) if len(F) else []:
        if f in uf or F[f,1]<TFs: continue
        b=[j for j in range(len(B)) if j not in ub and d[j]>=.06 and F[f,0]-.12<=B[j,1]<=F[f,0]+.08]
        add('--2F' if b else '---F',None,None,b[0] if b else None,f)
    return C
def groups(files=None,lab=False):
    b=pd.read_csv(H+'/work/bursts.csv');b=b[b.off-b.on>=.06]
    for p in sorted(glob.glob(H+'/work/wh/*.csv')):
        tag=os.path.basename(p)[:-4]
        if tag.startswith('lab_')!=lab: continue
        w=pd.read_csv(p);bb=b[b.file==tag];gb={r:g[['on','off','level']].values for r,g in bb.groupby('row')};gw={r:g for r,g in w.groupby('row')}
        for r in sorted(set(gb)|set(gw)):
            w=gw.get(r);e=np.empty((0,2));g=lambda k:w[w.kind==k][['t','score']].values if w is not None else e
            yield tag,r,gb.get(r,np.empty((0,3))),g
if __name__=='__main__':
    m=pd.read_csv(H+'/meta.csv');m['file']=m.file.str[:-8];M=m.set_index(['file','row']);rng=np.random.default_rng(5);R=[];N=[];NS=5
    for tag,r,B,g in groups():
        V,F,Vr,Fr=g('V'),g('F'),g('Vr'),g('Fr');q=M.loc[(tag,r)]
        for c in census(B,V,F): R.append(dict(file=tag,row=r,year=q.year,hyd=q.hydrophone,start=q.start_time,clip_s=q.duration,**c))
        for s in range(NS): # null: whistle events moved circularly by 2 s.. relative to bursts, V and F moved independently
            T=q.duration;a,b=rng.uniform(1.2,T-1.2,2);V2,F2=V.copy(),F.copy();V2[:,0]=(V2[:,0]+a)%T;F2[:,0]=(F2[:,0]+b)%T
            for c in census(B,V2,F2): N.append((q.year,c['form']))
    d=pd.DataFrame(R);fs=sorted(m.file.unique());d['half']=d.file.map({f:i%2 for i,f in enumerate(fs)});d.to_pickle(H+'/work/census.pkl')
    n=pd.DataFrame(N,columns=['year','form']);t=pd.crosstab(d.form,d.year,margins=True);u=(pd.crosstab(n.form,n.year,margins=True)/NS).round(1);print(t);print('expected by chance');print(u)
