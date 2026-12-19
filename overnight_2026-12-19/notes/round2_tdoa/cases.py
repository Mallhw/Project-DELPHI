import matplotlib; matplotlib.use('Agg'); import matplotlib.pyplot as plt
import sys,os; sys.path.insert(0,os.path.dirname(os.path.abspath(__file__)))
import pandas as pd,numpy as np
import wh
from wh import *
t=pd.read_pickle(O+'wh2.pkl')
def panel(ax3,ia,ib,title=''):
    a,b=t.loc[ia],t.loc[ib]; x,y,s=ov(a.i,a.j); S=[stft(x),stft(y)]; L=[snr(q) for q in S]
    u0,u1=min(a.t0,b.t0)-.25,max(a.t1,b.t1)+.25
    for k in (0,1):
        f0=max(0,int((u0-s)/.005)); f1=int((u1-s)/.005); ax3[k].imshow(L[k][f0:f1,LO:HI].T,origin='lower',aspect='auto',vmin=2,vmax=28,cmap='gray_r',extent=[s+f0*.005,s+min(f1,len(L[k]))*.005,LO*DF/1e3,HI*DF/1e3])
        for w_,c in ((a,'tab:blue'),(b,'tab:red')):
            sh=0 if w_.side==k else (-w_.tau if k==1 else w_.tau)*1e-3
            ax3[k].plot(np.linspace(w_.t0,w_.t1,40)+sh,np.array(w_.cont)/1e3,c,lw=.9,alpha=.6)
        ax3[k].tick_params(labelsize=6)
    for w_,c in ((a,'tab:blue'),(b,'tab:red')):
        sg=1-2*w_.side; A,B=(S[0],S[1]) if w_.side==0 else (S[1],S[0]); tt=np.arange(round((w_.t0-s)/.005),round((w_.t1-s)/.005)+1); f=np.interp(np.linspace(0,39,len(tt)),np.arange(40),w_.cont)/DF
        m=mdelay(A,B,tt,f,full=True); ax3[2].plot(sg*m['lg'],m['c'],c,lw=.6); 
    ax3[2].tick_params(labelsize=6); ax3[0].set_title(title,fontsize=7); ax3[2].set_title(f'{a.tau:.1f} / {b.tau:.1f} ms',fontsize=7)
def sheet(L,fn,nc=2):
    nr=-(-len(L)//nc); F,ax=plt.subplots(nr,3*nc,figsize=(10*nc,2.1*nr),squeeze=False,gridspec_kw=dict(width_ratios=[3,3,2]*nc))
    for q,(ia,ib,ti) in enumerate(L): panel(ax[q//nc,3*(q%nc):3*(q%nc)+3],ia,ib,f'{q}: {ti}')
    plt.tight_layout(); plt.savefig(os.path.dirname(O[:-1])+'/plots/'+fn,dpi=80); plt.close()
if __name__=='__main__':
    from main1 import con,VC,margin
    q=con(t[t.good]); q['J']=q.d>VC*q.dt+margin; j=q[q.J]; o=pd.read_pickle(O+'ovl.pkl'); o=o[o.d>6]
    sheet([(r.a,r.b,f'JUMP clip{r.i}/{r.j} dt{r.dt:.2f} d{r.d:.1f}') for r in j.itertuples()]+[(r.a,r.b,f'OVERLAP clip{r.i}/{r.j} d{r.d:.1f}') for r in o.itertuples()]+[(r.a,r.b,f'mid d{r.d:.1f}/{r.dm:.1f} dt{r.dt:.2f}') for r in q[(q.dm>3)&~q.J&(q.dt<1.2)].itertuples()],'jumps.png')
    r=q[(q.dt<6)].sample(32,random_state=5); L=[(k.a,k.b,f'clip{k.i}/{k.j} dt{k.dt:.2f} d{k.d:.1f}/{k.dm:.1f}') for k in r.itertuples()]
    sheet(L[:16],'rand1.png'); sheet(L[16:],'rand2.png')
