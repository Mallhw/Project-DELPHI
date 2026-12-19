import sys,os; sys.path.insert(0,os.path.dirname(os.path.abspath(__file__)))
from common import *
from multiprocessing import Pool
j,S=load(); Y=['pitch','fstart','fend','endslope','frange','ldur','loops']
def one(a):
    typ,y,pred,half=a; rng=np.random.default_rng(abs(hash((1,Y.index(y),len(typ),len(pred),len(half))))%2**32)
    q=j if half=='all' else j[j.half==half]
    if typ!='ALL': q=q[q.type==typ]
    else: q=q[q.type.isin(MAIN)]
    q=q[q.clean] if y!='loops' else q[~q.ov]
    lg=np.log(q.gap.clip(lower=.05)); cov=['snr','contrast'] if y!='loops' else ['snr']
    if pred=='position': x=np.log(q.pos.to_numpy(float)); k=q.blen>0; Z=q[cov].to_numpy()
    else:
        k=q.gap.between(.25,10); diff=(q.ptype!=q.type).to_numpy(float)
        x=diff if pred=='prev_diff' else lg.to_numpy(); Z=np.c_[q[cov].to_numpy(),lg if pred=='prev_diff' else diff]
    k=k.to_numpy(); q=q[k]; x=x[k]; Z=Z[k]; c=q.cell.to_numpy(); yy=q[y].to_numpy()
    n=pd.Series(c).map(pd.Series(c).value_counts()).to_numpy(); m=n>1; q,x,Z,c,yy=q[m],x[m],Z[m],c[m],yy[m]
    if len(q)<40: return dict(type=typ,y=y,pred=pred,half=half,beta=np.nan,p=np.nan,n=len(q),r=np.nan)
    A=demean(np.c_[yy,x,Z],c); ry,rx=resid(A[:,0],A[:,2:]),resid(A[:,1],A[:,2:])
    if rx@rx<1e-9 or ry@ry<1e-9: return dict(type=typ,y=y,pred=pred,half=half,beta=np.nan,p=np.nan,n=len(q),r=np.nan)
    return dict(type=typ,y=y,pred=pred,half=half,beta=rx@ry/(rx@rx),r=rx@ry/np.sqrt((rx@rx)*(ry@ry)),p=flip_p(rx*ry,q.recording.to_numpy(),rng),n=len(q))
def cat(a):
    """identity of a DIFFERENT previous type: R2 vs permuting the previous type inside recording x own type"""
    typ,y,half=a; rng=np.random.default_rng(5)
    q=j if half=='all' else j[j.half==half]; q=q[(q.type==typ)&q.clean&q.gap.between(.25,10)&(q.ptype!=q.type)&q.ptype.isin(MAIN)]
    # reference level: cell mean from ALL clean whistles of that subtype x recording
    ref=j[j.clean].groupby('cell')[y].agg(['mean','size']); q=q[q.cell.map(ref['size'])>1]; z=(q[y]-q.cell.map(ref['mean'])).to_numpy()
    pt=pd.factorize(q.ptype)[0]; 
    if len(q)<40: return dict(type=typ,y=y,half=half,r2=np.nan,p=np.nan,n=len(q))
    z=z-z.mean()
    def st(p): n=np.bincount(p); s=np.bincount(p,z); return (s**2/np.maximum(n,1)).sum()/(z@z)
    # permutation across recordings would mix; permute within date-block: within recording when possible
    r=pd.factorize(q.recording)[0]; o=np.argsort(r,kind='stable'); T=st(pt); c=0;B=4000;nul=[]
    for _ in range(B):
        p=np.empty_like(pt); p[o]=pt[np.lexsort((rng.random(len(r)),r))]; v=st(p); nul.append(v); c+=v>=T-1e-12
    return dict(type=typ,y=y,half=half,r2=T,null=np.mean(nul),p=(c+1)/(B+1),n=len(q))
if __name__=='__main__':
    print('clean singles',j.clean.sum(),'of',len(j),'; overlap flagged',j.ov.sum())
    T=[(t,y,p,h) for t in ['ALL']+MAIN for y in Y for p in ['prev_diff','loggap','position'] for h in ['disc','held','all']]
    with Pool(6) as P: R=pd.DataFrame(P.map(one,T)); K=pd.DataFrame(P.map(cat,[(t,y,h) for t in MAIN for y in Y[:-1] for h in ['disc','held','all']]))
    W=combine(R,['type','y','pred'],name='P1 context (within subtype x recording)'); r=R[R.half=='all'].set_index(['type','y','pred']).r; W['r_all']=r
    pd.set_option('display.width',250); print(W.round(4).head(25).to_string()); print(W.loc['ALL'].round(4).to_string())
    print('replicated:\n',W[W.replicated].round(4).to_string()); W.to_csv(O+'/p1_context.csv')
    K['beta']=K.r2; V=combine(K,['type','y'],name='P1 previous-type identity'); V['null_all']=K[K.half=='all'].set_index(['type','y']).null; print(V.round(4).head(8).to_string()); V.to_csv(O+'/p1_prevtype.csv')
