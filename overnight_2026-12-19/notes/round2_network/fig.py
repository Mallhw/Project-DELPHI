import sys; sys.path.insert(0,sys.argv[1]); D=sys.argv[1]
from core import *; import matplotlib; matplotlib.use('Agg'); import matplotlib.pyplot as plt, pickle
from matplotlib.colors import LinearSegmentedColormap
plt.rcParams.update({'font.family':'Helvetica Neue','font.size':10,'text.color':'#191919','axes.labelcolor':'#666666','xtick.color':'#666666','ytick.color':'#191919'})
R=pd.read_csv(D+'/fpr_sims.csv'); R=R[R.shrink==0]; R['any']=R.bh>0; M=R.groupby(['null','world'])['any'].mean().unstack(); real=pickle.load(open(D+'/real.pkl','rb'))
N=['global','date','recording','bout','global_runs','date_runs','rec_runs','bout_runs','rotation','jitter5','intervals','each_whistle']
W=['G_iid','D_iid','R_iid','D_runs','R_runs','B_runs','T_rot']; WL=['Same mix\neverywhere','Daily\nmix','Recording\nmix','Daily mix\n+ repeats','Recording\nmix + repeats','10 s bout\nmix + repeats','Independent\ntimelines']
fig,ax=plt.subplots(1,2,figsize=(13,6.4),gridspec_kw=dict(width_ratios=[1.75,1],wspace=.06),facecolor='white')
a=ax[0]; cm=LinearSegmentedColormap.from_list('b',['#f3f7fc','#86b6ef','#256abf','#0d366b']); Z=M.loc[N,W].to_numpy()
a.imshow(Z,cmap=cm,vmin=0,vmax=1,aspect='auto')
for i in range(len(N)):
    for j in range(len(W)): a.text(j,i,f'{100*Z[i,j]:.0f}%',ha='center',va='center',color='white' if Z[i,j]>.45 else '#191919',fontsize=10)
a.set_xticks(range(len(W)),WL,fontsize=9); a.set_yticks(range(len(N)),[NAMES[n] for n in N]); a.xaxis.tick_top(); a.tick_params(length=0)
a.set_xticks(np.arange(-.5,len(W)),minor=True); a.set_yticks(np.arange(-.5,len(N)),minor=True); a.grid(which='minor',color='white',lw=2); a.tick_params(which='minor',length=0)
for s in a.spines.values(): s.set_visible(False)
a.set_title('False alarms: simulated datasets with no interaction\nin which at least one link is declared',loc='left',fontsize=11.5,fontweight='bold',pad=12)
b=ax[1]; LK=[(1,6,'Neo to Dana','#2a78d6','o'),(6,1,'Dana to Neo','#1baf7a','s'),(5,4,'Nana to Yosefa','#eda100','D')]
b.axvline(1,color='#b5b5b5',lw=1)
for i,n in enumerate(N):
    r=real[n]
    for k,(x,y,l,c,mk) in enumerate(LK):
        v=r['obs'][x,y]/r['mean'][x,y]; ok=r['q'][x,y]<.05
        b.plot(v,i+(k-1)*.22,mk,ms=8,color=c if ok else 'white',mec=c,mew=1.6,label=l if i==0 else None,clip_on=False)
b.set_xscale('log'); b.set_xticks([1,1.5,2,3,5,10],['1','1.5','2','3','5','10']); b.minorticks_off(); b.set_xlim(.78,17); b.set_ylim(len(N)-.5,-.5); b.set_yticks([]); b.xaxis.tick_top(); b.xaxis.set_label_position('top'); b.set_xlabel('Times more often than the null expects (log scale)',fontsize=9)
for i in range(len(N)): b.axhline(i+.5,color='#eeeeee',lw=.8,zorder=0)
for s in b.spines.values(): s.set_visible(False)
b.tick_params(length=0); b.set_title('Real data: the links the global shuffle finds\nFilled = declared, open = not declared',loc='left',fontsize=11.5,fontweight='bold',pad=12)
b.legend(loc='upper center',bbox_to_anchor=(.5,-.01),ncol=3,frameon=False,fontsize=9.5,handletextpad=.3,columnspacing=1.2)
fig.savefig(D+'/network_nulls.png',dpi=170,bbox_inches='tight')
