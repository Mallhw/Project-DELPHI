"""Whistle slots for burst pairs inside vs outside the interval peak; by interval bin, by year; chance = whistle times moved within the clip."""
import sys,os;sys.path.insert(0,os.path.dirname(os.path.abspath(__file__)))
from lib import *
p=pd.read_pickle(H+'/work/pairs.pkl');p=p[(p.d1.between(.08,.25))&(p.d2>=.08)&(p.on2-p.on1-p.d1>=.05)].copy()
W=pd.concat([pd.read_csv(f) for f in glob.glob(H+'/work/wh/*.csv') if '/lab_' not in f]);G={k:g for k,g in W.groupby(['file','row'])};rng=np.random.default_rng(9)
def has(r,kind,th,a,b,sh=0):
    g=G.get((r.file,r.row))
    if g is None: return False
    g=g[(g.kind==kind)&(g.score>=th)];t=(g.t.values+sh)%r.clip_s;return bool(((t>=a)&(t<=b)).any())
R=[]
for r in p[(p.iv>=180)&(p.iv<1000)].itertuples():
    v=(r.on1+r.d1-.03,r.on2+.02);f=(r.on2+r.d2-.08,r.on2+r.d2+.12);s=rng.uniform(1.2,r.clip_s-1.2,2)
    R.append((r.Index,has(r,'V',.2,*v),has(r,'Vr',.2,*v),has(r,'V',.2,*v,s[0]),has(r,'F',8,*f),has(r,'Fr',8,*f),has(r,'F',8,*f,s[1]),has(r,'F',8,r.on1+r.d1-.08,r.on1+r.d1+.12),has(r,'V',.2,r.on2+r.d2,r.on2+r.d2+.25),has(r,'F',8,r.on1-.5,r.on1-.25)))
R=pd.DataFrame(R,columns='i V Vrev Vshift F Frev Fshift F_after_b1 V_after_b2 F_before_b1'.split()).set_index('i');p=p.join(R,how='inner');p['VF']=p.V&p.F;p['VFshift']=p.Vshift&p.Fshift
from scipy.stats import beta
p['bin']=pd.cut(p.iv,[180,230,290,370,430,500,700,1000],right=False);c=['V','Vrev','Vshift','F','Frev','Fshift','VF','VFshift','F_after_b1','V_after_b2','F_before_b1']
t=p.groupby('bin',observed=True)[c].mean().mul(100).round(1);t.insert(0,'n',p.groupby('bin',observed=True).size());pd.set_option('display.width',250,'display.max_columns',40);print(t)
q=p[p.iv.between(290,369.9)];t=q.groupby('year')[c].mean().mul(100).round(1);t.insert(0,'n',q.groupby('year').size());print('inside peak by year');print(t);print('by half');print(q.groupby('half')[['V','F','VF']].agg(['mean','size']).round(3))
o=p[~p.iv.between(290,369.9)]
for k in ['V','F','VF']:
    for nm,z in (('in',q),('out',o)): a,n=z[k].sum(),len(z);print(k,nm,f'{a}/{n} = {a/n:.1%} [{beta.ppf(.025,a,n-a+1):.1%},{beta.ppf(.975,a+1,n-a):.1%}]')
# interval histogram with and without pairs carrying V+F
e=np.arange(180,601,10);print('VF pairs by 10 ms',np.histogram(p[p.VF].iv,e)[0].tolist());print('not VF        ',np.histogram(p[~p.VF].iv,e)[0].tolist());print('neither V nor F',np.histogram(p[~p.V&~p.F].iv,e)[0].tolist())
