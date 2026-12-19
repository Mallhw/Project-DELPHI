"""Anchors, events, lead-in, automatic reading."""
import sys,os
H=os.path.dirname(os.path.abspath(__file__));sys.path.insert(0,os.path.join(os.path.dirname(H),'round3_call'));sys.dont_write_bytecode=True
import numpy as np,pandas as pd
from s2_bursts import bursts
W=pd.read_csv('/Users/matt/Worker/projects/Project-DELPHI/data/whistles.csv').merge(pd.read_csv(H+'/work/segmap.csv').drop(columns='rec'),left_on='whistle_id',right_on='wid')
P=pd.read_csv(H+'/work/peaks.csv');G={k:g for k,g in P.groupby(['rec','seg','kind'])};Z={}
def Zs(rec):
    if rec not in Z:
        Z.clear();import glob;Z[rec]={}
        fs=sorted(glob.glob(H+f'/work/seg/{rec}_[0-9][0-9][0-9].npz'));E=[np.load(f)['e'][:,:13].astype('f4')/2 for f in fs];fl=np.percentile(np.concatenate(E),25,axis=0)
        for k,e in enumerate(E): x=np.percentile(e-fl,30,axis=1) if len(e) else np.zeros(1);Z[rec][k]=(x,bursts(x,dmin=.06))
    return Z[rec]
R=[]
for r in W.sort_values(['recording','start_s']).itertuples():
    g=G.get((r.recording,r.seg,'F'));a=np.nan;s=np.nan
    if g is not None:
        g=g[(g.t>=r.start_s-.1)&(g.t<=r.end_s)]
        if len(g): q=g.loc[g.score.idxmax()];a,s=q.t,q.score
    d=dict(wid=r.wid,rec=r.recording,date=r.date,type=r.type,start=r.start_s,end=r.end_s,snr=r.snr_db,seg=r.seg,seg_t0=r.seg_t0,anchor=a,fscore=s)
    if s>=8:
        x,B=Zs(r.recording)[r.seg];t=a-r.seg_t0;v=G.get((r.recording,r.seg,'V'))
        b2=[b for b in B if b[1]-b[0]>=.08 and -.12<=t-b[1]<=.10];on2=b2[0][0] if b2 else np.nan
        ref=on2 if b2 else t-.2
        b1=[b for b in B if b[1]<=ref+.01 and .22<=ref-b[0]<=(.45 if b2 else .50)]
        vv=v[(v.t-r.seg_t0>=ref-.25)&(v.t-r.seg_t0<=ref+.02)].score.max() if v is not None else np.nan
        d|=dict(nb=len(b1[:1])+len(b2[:1]),b1=bool(b1),b2=bool(b2),iv=on2-b1[0][0] if b1 and b2 else np.nan,vs=vv if vv==vv else 0)
        sl=lambda p,q:float(np.median(x[max(0,int((t+p)/.005)):max(1,int((t+q)/.005))])) if t+p>=0 else np.nan
        d|=dict(slot1=sl(-.50,-.42),gap=sl(-.33,-.22),slot2=sl(-.17,-.05))
    R.append(d)
d=pd.DataFrame(R);d['lead']=d.anchor-d.seg_t0;d['ownlead']=d.anchor-d.start;d['located']=d.fscore>=8
d['auto']=np.where(~d.located,'',np.where(d.nb==2,np.where(d.vs>=.2,'F','P'),d.nb.fillna(0).astype(int).astype(str)))
# events: anchors within 0.3 s in a recording, same type class
d=d.sort_values(['rec','anchor','fscore']).reset_index(drop=True);ev=[];e=-1;last=(None,None,-9)
for r in d.itertuples():
    k=(r.rec,r.type)
    if not r.located: ev.append(-1);continue
    if not(k==last[:2] and r.anchor-last[2]<.3): e+=1
    last=(*k,r.anchor);ev.append(e)
d['event']=ev;d.to_pickle(H+'/work/labels.pkl')
L=d[d.located].sort_values(['event','fscore'],ascending=[True,False]);E=L.groupby('event').first().reset_index();g=L.groupby('event');E['lead']=g.lead.max().values;E['ownlead']=g.ownlead.max().values
E['elig']=E.lead>=.6;E['route']=np.where(E.ownlead>=.6,'own',np.where(E.elig,'neighbour','none'));E.to_pickle(H+'/work/events.pkl')
if __name__=='__main__':
    n=d[d.type=='NSW_1'];print('NSW_1 labels',len(n),'located',n.located.sum(),'events',(E.type=='NSW_1').sum());print(E.groupby('type').agg(ev=('event','size'),elig=('elig','sum')));x=E[E.elig&(E.type=='NSW_1')];print(x.route.value_counts(),x.date.nunique(),x.rec.nunique())
