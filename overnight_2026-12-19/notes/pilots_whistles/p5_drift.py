import sys,os; sys.path.insert(0,os.path.dirname(os.path.abspath(__file__)))
from common import *
j,S=load(); Y=['pitch','fstart','fend','frange','ldur','endslope']; rng=np.random.default_rng(0)
j['day']=(pd.to_datetime(j.date)-pd.Timestamp('2019-11-13')).dt.days; j['hour']=j.recording.str.extract(r'(\d{2})\d{2}(?:am|pm)?$')[0].astype(float)
print('days',j.day.min(),j.day.max(),'hours',sorted(j.hour.dropna().unique()))
print('SNR/contrast vs day (recording means):',j[j.clean].groupby('recording')[['snr','contrast','day']].mean().corr(method='spearman').day.round(3).to_dict())
def run(typ,y,half,did):
    q=j[j.clean&j.type.isin(MAIN)]; q=q if half=='all' else q[q.half==half]; q=q.copy()
    A=demean(q[[y,'snr','contrast']].to_numpy(),q['sub'].to_numpy()); q['r']=resid(A[:,0],A[:,1:])
    a=q[q.type==typ].groupby('date').agg(r=('r','mean'),n=('r','size'),day=('day','first'))
    if did:   # subtract same-date mean of the other types (equal weight per type)
        o=q[q.type!=typ].groupby(['date','type']).r.mean().groupby('date').mean(); a['r']-=o.reindex(a.index); a=a.dropna()
    sd=q[q.type==typ].r.std(); w=a.n/(a.n+3.); x=a.day-np.average(a.day,weights=w); z=a.r-np.average(a.r,weights=w)
    b=lambda z:(w*x*z).sum()/(w*x*x).sum(); T=b(z); wk=(a.day//7).to_numpy()
    # null: permute dates; and whole-week blocks (keeps slow day-to-day dependence)
    zz=z.to_numpy();xx=x.to_numpy();ww=w.to_numpy(); 
    def null(block):
        N=[]
        for _ in range(3000):
            if block: u=rng.permutation(np.unique(wk)); o=np.concatenate([np.flatnonzero(wk==k) for k in u])
            else: o=rng.permutation(len(zz))
            v=zz[o]; vw=ww[o]; m=np.average(v,weights=vw); mx=np.average(xx,weights=vw); N.append((vw*(xx-mx)*(v-m)).sum()/(vw*(xx-mx)**2).sum())
        return (1+(np.abs(N)>=abs(T)).sum())/3001
    return dict(type=typ,y=y,half=half,did=did,beta=T*100/sd,raw100=T*100,p=max(null(False),null(True)),n=len(a),nw=int(a.n.sum()))
pd.set_option('display.width',250)
R=pd.DataFrame([run(t,y,h,d) for d in [False,True] for t in MAIN for y in Y for h in ['disc','held','all']])
for d in [False,True]:
    r=R[R.did==d]; W=combine(r,['type','y'],name='P5 drift, SD per 100 days'+(' minus other types same date' if d else '')); W['raw100']=r[r.half=='all'].set_index(['type','y']).raw100; print(W.round(4).head(12).to_string()); W.to_csv(O+f'/p5_drift{"_did" if d else ""}.csv')
# does the dominant-subtype share drift?
out=[]
for t in MAIN:
    q0=j[j.type==t]; 
    for s in q0['sub'].value_counts().index[:3]:
        for h in ['disc','held','all']:
            q=q0 if h=='all' else q0[q0.half==h]; a=q.assign(v=(q['sub']==s)*1.).groupby('date').agg(v=('v','mean'),n=('v','size'),day=('day','first')); w=(a.n/(a.n+3)).to_numpy(); x=a.day.to_numpy(float); v=a.v.to_numpy(); wk=x//7
            f=lambda v,w:np.polyfit(x,v,1,w=np.sqrt(w))[0]; T=f(v,w); N=[]
            for k in range(1500):
                u=rng.permutation(np.unique(wk)); o=np.concatenate([np.flatnonzero(wk==i) for i in u]) if k%2 else rng.permutation(len(v)); N.append((k%2,abs(f(v[o],w[o]))>=abs(T)))
            N=np.array(N); out.append(dict(type=t,sub=s,half=h,beta=T*100,p=max((1+N[N[:,0]==i,1].sum())/751 for i in (0,1)),n=len(a)))
W=combine(pd.DataFrame(out),['type','sub'],name='P5 subtype share per 100 days'); print(W.round(3).head(8).to_string()); W.to_csv(O+'/p5_subshare.csv')
