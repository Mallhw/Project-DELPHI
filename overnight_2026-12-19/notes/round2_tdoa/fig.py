import matplotlib; matplotlib.use('Agg'); import matplotlib.pyplot as plt, matplotlib as mpl
import sys,os; sys.path.insert(0,os.path.dirname(os.path.abspath(__file__)))
import main1 as M; from main1 import *; import wh
from pairs_lib import feat_S
mpl.rcParams.update({'font.family':'Helvetica Neue','font.size':9,'axes.spines.top':False,'axes.spines.right':False,'axes.edgecolor':'#c3c2b7','text.color':'#0b0b0b','axes.labelcolor':'#52514e','xtick.color':'#52514e','ytick.color':'#52514e','axes.titlesize':10,'axes.titleweight':'bold','axes.titlelocation':'left'})
C=['#2a78d6','#1baf7a','#eda100']; BG='#fcfcfb'
T=pd.read_pickle(O+'clean.pkl'); G=(6,.25,300); g=T[wok(T,G)].copy(); g['good']=True; h=halves(T,G); m=np.quantile(h.d,.99); q=con(g); cand=pd.read_pickle(O+'cand.pkl')
F,ax=plt.subplots(2,2,figsize=(11,7.6),facecolor=BG); ax=ax.ravel()
[a.set_facecolor(BG) for a in ax]
t,n=feat_S(0),feat_S(-97); b=np.arange(-1,12.1,.5); 
ax[0].hist(np.clip(t,-1,11.9),b,histtype='step',color=C[0],lw=2,label='Same nominal time'); ax[0].hist(np.clip(n,-1,11.9),b,histtype='step',color='#898781',lw=2,label='Deliberately shifted by 39 s'); ax[0].set_yscale('log'); ax[0].axvline(1.95,color='#52514e',lw=1,ls=(0,(3,3))); ax[0].text(2.15,2e5,'cut-off 1.95\n894 pairs vs 17 false',va='top',fontsize=8.5); ax[0].legend(frameon=False,loc='upper right',bbox_to_anchor=(1,.82)); ax[0].set_xlabel('Pair score (last bin includes all higher)'); ax[0].set_ylabel('Clip pairs'); ax[0].set_title('a  Simultaneous pairs stand out from chance')
x=g.sample(frac=1,random_state=0).drop_duplicates('cl').tau.values; rr=abs(x[:,None]-x[None])[np.triu_indices(len(x),1)]; k=q[q.dt<2.5].d
for v,c_,l,yx in ((h.d,C[1],f'Two halves of one whistle (n={len(h)})',0),(k,C[0],f'Next whistle, within 2.5 s (n={len(k)})',0),(rr,C[2],f'Whistles from unrelated recordings',0)):
    s=np.sort(v); ax[1].plot(s,np.arange(1,len(s)+1)/len(s)*100,color=c_,lw=2,label=l)
ax[1].set_xlim(0,30); ax[1].set_ylim(0,101); ax[1].legend(frameon=False,loc='lower right'); ax[1].set_xlabel('Difference in delay between hydrophones (ms)'); ax[1].set_ylabel('Cumulative share (%)'); ax[1].set_title('b  The next whistle almost always has a similar delay')
o=q[~((q.d>VC*q.dt+m))]; jv=q[(q.d>VC*q.dt+m)]
ax[2].scatter(o.dt,o.d,s=9,color=C[0],alpha=.45,lw=0,label='Within reach of one animal'); bad=jv.i.isin([8564,11291,10694]).values; print(bad.sum(),len(jv)); ax[2].scatter(jv.dt[~bad],jv.d[~bad],s=45,color='#e34948',marker='D',edgecolor=BG,lw=1,label=f'Too far for one animal, real whistles ({(~bad).sum()} of {len(q)})'); ax[2].scatter(jv.dt[bad],jv.d[bad],s=40,facecolor='none',edgecolor='#e34948',marker='D',lw=1.3,label=f'Too far, but noise or unclear on inspection ({bad.sum()})'); u=np.linspace(0,3,50); ax[2].plot(u,VC*u+m,color='#52514e',lw=1.2); ax[2].text(1.75,26,'limit: 10 m/s\nalong the hydrophone\nline + error margin',fontsize=8.5,va='top')
ax[2].set_xlim(0,5); ax[2].set_ylim(0,46); ax[2].legend(frameon=True,facecolor=BG,edgecolor='none',framealpha=1,loc='upper right'); ax[2].set_xlabel('Time between whistle centres (s)'); ax[2].set_ylabel('Difference in delay (ms)'); ax[2].set_title('c  Few jumps exceed what a swimming animal could do')
r=cand[(cand.i==11290)]; ids=sorted(set(r.a)|set(r.b)); X,Y,s=wh.ov(11290,9944); L=wh.snr(wh.stft(X)); a0=int((2481.8-s)/.005); a1=int((2485.3-s)/.005)
ax[3].imshow(L[a0:a1,LO:HI].T if 'LO' in globals() else L[a0:a1,wh.LO:wh.HI].T,origin='lower',aspect='auto',cmap='gray_r',vmin=4,vmax=34,extent=[0,3.5,wh.LO*wh.DF/1e3,wh.HI*wh.DF/1e3])
for z in ids:
    w_=t0=T.loc[z]; ct=np.array(w_.cont)/1e3; co=C[0] if w_.tau<0 else C[2]; xx=np.linspace(w_.t0,w_.t1,40)-2481.8; ax[3].plot(xx,ct,color=co,lw=3); ax[3].text(xx[-1]+.04,ct[-1]+.35,f'{w_.tau:+.1f} ms'.replace('-','−'),fontsize=8.5,fontweight='bold',bbox=dict(fc=BG,ec='none',pad=1,alpha=.8))
ax[3].set_xlabel('Time (s)'); ax[3].set_ylabel('Frequency (kHz)'); ax[3].set_title('d  A clear case: whistles alternating between two directions')
plt.tight_layout(h_pad=2,w_pad=2); plt.savefig(os.path.dirname(O[:-1])+'/figure_tdoa.png',dpi=160,facecolor=BG)
