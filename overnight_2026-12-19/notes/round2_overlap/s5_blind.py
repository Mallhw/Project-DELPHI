import sys;sys.path.insert(0,'.')
from lib import *;from det import spec,SR
import matplotlib;matplotlib.use('Agg');import matplotlib.pyplot as plt
rng=np.random.default_rng(20261219);P=pairs();P=P[P.ov>.1].reset_index(drop=True);P['pid']=P.index
def pick(m,n): return list(P[m].sample(n,random_state=int(rng.integers(1e9))).pid)
K=[('S300',q) for q in pick(P.same&(P.ov>.3),100)]+[('S100',q) for q in pick(P.same&(P.ov<=.3),30)]+[('D300',q) for q in pick(~P.same&(P.ov>.3),38)]+[('D100',q) for q in pick(~P.same&(P.ov<=.3),22)]
s=singles();s=s[(s.duration_s>.95)];K+=[('C',q) for q in s.sample(40,random_state=3).index]
rng.shuffle(K);rows=[];segs=[]
for n,(k,q) in enumerate(K):
    q=int(q)
    if k=='C':
        x=clip(q);L=len(x)/SR;o=rng.uniform(.15,.5);o=min(o,L-.6);a=rng.uniform(.25,L-o-.25);b=a+o
    else:
        r=P.loc[q];x=stitch(r);a=r.k/SR;b=a+r.nov/SR
    rows.append((n+1,k,q,a,b));segs.append((x,a,b))
pd.DataFrame(rows,columns='panel kind pid a b'.split()).to_csv('KEY_do_not_open.csv',index=False)
def sheet(ids,name,lab):
    for m in range(0,len(ids),12):
        F,ax=plt.subplots(4,3,figsize=(19.5,17.6))
        for z in ax.flat: z.axis('off')
        for z,i,l in zip(ax.flat,ids[m:m+12],lab[m:m+12]):
            x,a,b=segs[i];lo=max(0,a-.5);hi=min(len(x)/SR,b+.5);f,t,S=spec(x);S=S-np.median(S,1,keepdims=True);u=(t>=lo)&(t<=hi)
            z.axis('on');z.imshow(S[:,u],origin='lower',aspect='auto',extent=[lo-a,hi-a,f[0]/1e3,f[-1]/1e3],cmap='gray_r',vmin=2,vmax=32,interpolation='nearest')
            z.axvline(0,c='tab:blue',lw=1);z.axvline(b-a,c='tab:blue',lw=1);z.set_title(f'#{l}',fontsize=14,pad=2);z.tick_params(labelsize=8)
        plt.tight_layout(pad=.4);plt.savefig(f'{name}_{m//12+1:02d}.png',dpi=80);plt.close()
sheet(list(range(len(K))),'blind1',[i+1 for i in range(len(K))])
re=rng.permutation(len(K))[:60];pd.DataFrame(dict(rpanel=range(1,61),panel=re+1)).to_csv('KEY2_do_not_open.csv',index=False)
sheet(list(re),'blind2',[f'R{i+1}' for i in range(60)])
