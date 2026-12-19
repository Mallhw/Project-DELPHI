import pandas as pd,matplotlib; matplotlib.use('Agg'); import matplotlib.pyplot as plt
from an_b import *
S=pd.read_csv(OUT+'/a_size.csv'); INK,MUT='#222222','#6b6b6b'; C={'HMM':('#009E73','s'),'LSTM':('#0072B2','o'),'Transformer':('#D55E00','^'),'Qwen 27B':('#7A3E9D','D')}
plt.rcParams['font.family']='Helvetica'; fig,ax=plt.subplots(1,2,figsize=(13.5,6.4),sharey=True)
for a,D,dd,ti in [(ax[0],'real','real','Real order'),(ax[1],'shuffled','shuf0','Control: whistles shuffled within each recording')]:
    for m,nm in [('unigram','Type frequency'),('ngram2','Bigram'),('ngram3','Trigram'),('ngram+cache','Count model +\nrecently heard types')]:
        v=get(dd,m); v=v['b'][v['m']].mean(); a.axhline(v,color='#b5b5b5',lw=1,zorder=0); dy={('real','ngram+cache'):-.008,('shuf0','ngram2'):.008,('shuf0','ngram3'):-.008}.get((dd,m),0); a.text(5e11,v+dy,f'{nm}\n{v:.2f}' if m=='ngram+cache' else f'{nm} {v:.2f}',fontsize=9,color=MUT,va='center' if m!='ngram+cache' else 'top' if D=='real' else 'center')
    for k in ['HMM','LSTM','Transformer']:
        q=S[(S.data==D)&(S.kind==k)].sort_values('params'); c,mk=C[k]; a.plot(q.params,q.bits,color=c,lw=1.6,marker=mk,ms=8,mec='white',mew=1.2,label=k,zorder=3)
    c,mk=C['Qwen 27B']; ls=[('primed_m1','training examples in prompt',1)]+([('primed_m2',None,1)] if D=='real' else [])+[('zero_m1','no examples',0)] if D=='real' else [('primed_shuf_m1','training examples in prompt',1),('zero_shuf_m1','no examples',0)]
    for i,(n_,lab,fill) in enumerate(ls):
        y=y0 if D=='real' else shuffle_within(y0,rec,101); s=score([L[n_]],y); b=boot(s['b'][s['m']],rec[s['m']]); x=2.73e10*(1.7 if n_=='primed_m2' else 1)
        a.errorbar(x,b[0],yerr=[[b[0]-b[1]],[b[2]-b[0]]],color=c,marker=mk,ms=9,mfc=c if fill else 'white',mec=c if not fill else 'white',mew=1.4,elinewidth=1.4,zorder=4,label='Qwen 27B (95% interval)' if i==0 else None)
        if lab: a.text(x*1.3,b[2]+.02,f'Qwen, {lab}: {b[0]:.2f}',ha='right',va='bottom',fontsize=9.5,color=INK)
    a.set_xscale('log'); a.set_xlim(10,3e11); a.set_title(ti,loc='left',fontsize=12,weight='bold',color=INK); a.set_xlabel('Model size (number of parameters, log scale)',color=INK); [a.spines[s].set_visible(False) for s in ('top','right')]; a.grid(axis='y',color='#eeeeee',lw=.6); a.set_axisbelow(True)
ax[0].set_ylabel('Prediction error: bits per whistle (lower is better)',color=INK)
ax[0].set_ylim(1.8,2.85); fig.suptitle('A 27-billion-parameter model predicts the next whistle type about as well as a simple count model',x=.06,ha='left',fontsize=14,weight='bold',color=INK); fig.tight_layout(rect=(0,.05,1,.98)); fig.legend(*ax[0].get_legend_handles_labels(),frameon=False,loc='lower center',ncol=4,fontsize=11); fig.savefig(H+'/fig_llm.png',dpi=160,bbox_inches='tight')
