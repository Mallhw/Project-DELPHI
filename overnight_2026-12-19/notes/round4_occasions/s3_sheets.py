"""Blind sheets. Part 1 (labelled) -> blind/L*.png ; part 2 (unlabelled) -> blind/H*.png, repeats blind/R*.png"""
import os,io,sys
H=os.path.dirname(os.path.abspath(__file__));R3=os.path.join(os.path.dirname(H),'round3_call')
import numpy as np,pandas as pd,soundfile as sf,pyarrow.parquet as pq,matplotlib;matplotlib.use('Agg');import matplotlib.pyplot as plt
from scipy.signal import spectrogram
def spec(x,fr,n,hop):
    ok=np.isfinite(x);f,t,S=spectrogram(np.nan_to_num(x),fr,window='hann',nperseg=n,noverlap=n-hop,mode='psd');D=10*np.log10(S+1e-13)
    c=(t*fr).astype(int);D[:,~ok[np.clip(c,0,len(x)-1)]]=np.nan;return f,t,D
def sheets(X,fr,pre,post,tag,n,hop,fmax,mark):
    cm=matplotlib.colormaps['magma'].copy();cm.set_bad('#667788')
    for s in range(0,len(X),9):
        fig,ax=plt.subplots(3,3,figsize=(21,15))
        for a in ax.flat[len(X)-s:] if len(X)-s<9 else []: a.axis('off')
        for k,a in enumerate(ax.flat):
            if s+k>=len(X): break
            f,t,S=spec(X[s+k],fr,n,hop);S=S[f<fmax];v=S[np.isfinite(S)]
            a.imshow(S,origin='lower',aspect='auto',extent=[-pre,post,0,fmax/1000],cmap=cm,vmin=np.percentile(v,35),vmax=np.percentile(v,99.7),interpolation='nearest')
            if mark: a.plot([0,0],[fmax/1000*.96,fmax/1000],color='cyan',lw=4)
            a.set_xticks(np.arange(-round(pre,1),post,.1));a.set_xticklabels([]);a.set_title(f'{tag}{s+k}',fontsize=20)
        plt.tight_layout();plt.savefig(H+f'/blind/{tag}{s//9:02d}.png',dpi=62);plt.close()
def cut(x,fr,t0,pre,post):
    n=int((pre+post)*fr);y=np.full(n,np.nan,'f4');i=int(round((t0-pre)*fr));a=max(i,0);b=min(len(x),i+n)
    if b>a: y[a-i:b-i]=x[a:b]
    return y
def part1():
    rng=np.random.default_rng(404);E=pd.read_pickle(H+'/work/events.pkl');e=E[E.elig];n=e[e.type=='NSW_1'];big=['SW_Luna','SW_Neo']
    o=e[~e.type.isin(big+['NSW_1'])];c=pd.concat([e[e.type==t].sample(30,random_state=4) for t in big]+[o.sample(60,random_state=4)]);T=pd.concat([n,c]);T=T.iloc[rng.permutation(len(T))].reset_index(drop=True)
    T[['event']].to_csv(H+'/work/KEY_L_do_not_open.csv');X=[]
    for r in T.itertuples():
        z=np.load(H+f'/work/seg/{r.rec}_{r.seg:03d}.npz');X.append(cut(z['x']/32768,44100,r.anchor-r.seg_t0,.95,.55))
    sheets(X,44100,.95,.55,'L',512,96,22050,True);print('L',len(T))
def part2():
    rng=np.random.default_rng(405);c=pd.read_pickle(R3+'/work/calls.pkl');al=pd.read_pickle(R3+'/work/allforms.pkl');ce=pd.read_pickle(R3+'/work/census.pkl');p=pd.read_pickle(R3+'/work/pairs.pkl')
    f=c[c.form=='1V2F'].sample(frac=1,random_state=1).groupby(['file','row']).head(1).sample(60,random_state=2)
    full=al[al.form=='1V2F'];FK={}
    for r in full.itertuples(): FK.setdefault((r.file,r.row),[]).append(r.on1)
    notfull=lambda f,r,t:all(abs(t-u)>.5 for u in FK.get((f,r),[]))
    def ym(x,n):
        x=x.sample(frac=1,random_state=3).groupby(['file','row']).head(1);q=f.year.value_counts(normalize=True);w=x.year.map(q).fillna(0)/x.year.map(x.year.value_counts());return x.sample(n,weights=w,random_state=3)
    p=p[p.d1.between(.08,.25)&(p.d2>=.08)&(p.gap==1)&p.iv.between(290,370)];p=p[[notfull(a,b,t) for a,b,t in zip(p.file,p.row,p.on1)]]
    F=ce[(ce.fs>=11)&ce.form.isin(['---F','--2F'])&(ce.tf>.7)];F=F[[notfull(a,b,t-.53) for a,b,t in zip(F.file,F.row,F.tf)]]
    g1=ym(F[F.form=='--2F'],20);g0=ym(F[F.form=='---F'],20);q=ym(p,60)
    T=[(r.file,r.row,r.on1,'full') for r in f.itertuples()]+[(r.file,r.row,r.on1,'pair') for r in q.itertuples()]+[(r.file,r.row,r.tf-.53,'fall_one') for r in g1.itertuples()]+[(r.file,r.row,r.tf-.53,'fall_none') for r in g0.itertuples()]
    T=pd.DataFrame(T,columns=['file','row','t','kind']).iloc[rng.permutation(160)].reset_index(drop=True);T.to_csv(H+'/work/KEY_H_do_not_open.csv');print('pool pairs',len(p))
    A={}
    for fn,g in T.groupby('file'):
        P=pq.ParquetFile(f'/Users/matt/Worker/data/openwhistle/pretraining/data/{fn}.parquet');b=0
        for k in range(P.num_row_groups):
            m=P.metadata.row_group(k).num_rows;h=g[(g.row>=b)&(g.row<b+m)]
            if len(h):
                col=P.read_row_group(k,columns=['audio']).column(0)
                for i,r in h.iterrows():
                    x,fr=sf.read(io.BytesIO(col[r.row-b].as_py()['bytes']),dtype='float32');assert fr==96000;A[i]=cut(x,fr,r.t,1.2,2.2)
            b+=m
    def mk(ix,tag):
        X=[]
        for i in ix: j=rng.uniform(-.12,.12);s=int((1.2-.45+j)*96000);X.append(A[i][s:s+int(1.6*96000)])
        sheets(X,96000,.45,1.15,tag,1024,192,32000,False)
    mk(range(160),'H');rp=rng.permutation(160)[:54];pd.DataFrame(dict(H=rp)).to_csv(H+'/work/KEY_R_do_not_open.csv');mk(rp,'R')
part1();part2()
