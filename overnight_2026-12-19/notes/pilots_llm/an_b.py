"""B: Qwen versus count models on the same items"""
from an_a import *
import re
F={'primed_m1':'real','primed_m2':'real','primed_shuf_m1':'shuf0','zero_m1':'real','zero_shuf_m1':'shuf0'}; f=folds(j); L={}; Pst={}
for nm,D in F.items():
    fn=f'{OUT}/b_{nm}.jsonl'
    if not os.path.exists(fn): continue
    P=np.full((len(y0),K),np.nan); lp=np.full((len(y0),K),np.nan)
    for l in open(fn): d=json.loads(l); ix=np.flatnonzero(rec==d['rec']); lp[ix[1:]]=d['lp']
    m=~np.isnan(lp[:,0]); e=np.exp(np.where(lp<-90,-25,lp)); mass=e[m].sum(1); P[m]=e[m]/e[m].sum(1,keepdims=True); L[nm]=P; y=y0 if D=='real' else shuffle_within(y0,rec,101)
    Pt=np.full_like(P,np.nan)                                    # one temperature, fitted on the other folds
    for k in range(NF):
        tr=m&(f!=k); te=m&(f==k)
        if not te.any() or not tr.any(): continue
        g=lambda a,q:(lambda z:z/z.sum(1,keepdims=True))(q**a); a=min(np.arange(.4,1.61,.05),key=lambda a:bits(g(a,P[tr]),y[tr]).mean()); Pt[te]=g(a,P[te])
    L[nm+' +temp']=Pt; print(nm,'items',m.sum(),'probability on the 10 symbols: mean',mass.mean().round(4),'min',mass.min().round(3),'| missing from top-80:',(lp[m]<-90).mean().round(4))
rows=[]
for nm,P in L.items():
    D=F[nm.split(' ')[0]]; y=y0 if D=='real' else shuffle_within(y0,rec,101); s=score([P],y); m=s['m']; sw=s['sw']; r=dict(llm=nm,n=m.sum(),bits=boot(s['b'][m],rec[m]),acc=s['acc'][m].mean(),n_sw=sw.sum(),which_bits=s['bs'][sw].mean(),which_acc=s['accs'][sw].mean())
    for q in ['unigram','cache','repeat-last','ngram2','renewal','ngram3','ngram+cache','lstm_ens','tf_ens']:
        t=get(D,q); r['vs '+q]=boot((s['b']-t['b'])[m],rec[m])
        if q in('ngram3','renewal','ngram+cache'): r['switch which-type vs '+q]=boot((s['bs']-t['bs'])[sw],rec[sw]); r[q+' acc']=t['acc'][m].mean(); r['acc vs '+q]=boot((s['acc']-t['acc'])[m],rec[m])
    rows.append(r); print('\n'+nm); [print('   ',a,np.round(b,3)) for a,b in r.items() if a!='llm']
    c=n[m]; B=s['b'][m]-get(D,'ngram3')['b'][m]; print('    LLM-trigram by position in recording',{f'{a}-{b}':round(B[(c>=a)&(c<b)].mean(),3) for a,b in [(1,5),(5,10),(10,20),(20,50),(50,200)]})
if 'primed_m1' in L and 'primed_m2' in L:
    a,b=score([L['primed_m1']],y0),score([L['primed_m2']],y0); m=a['m']&b['m']; print('mapping 1 - mapping 2 bits',np.round(boot((a['b']-b['b'])[m],rec[m]),3),'same top guess',(L['primed_m1'][m].argmax(1)==L['primed_m2'][m].argmax(1)).mean().round(3))
    P=(L['primed_m1']+L['primed_m2'])/2; s=score([P],y0)
    for q in ['ngram3','ngram+cache','tf_ens','lstm_ens']: print('mean of two mappings vs',q,np.round(boot((s['b']-get('real',q)['b'])[m],rec[m]),3))
    for q in ['ngram+cache','lstm_ens']: t=get('real',q); Z=[P_ for (d,x),P_ in R.items() if d=='real' and x==q][0]; mix=.5*P+.5*Z; print('50/50 mix LLM+',q,'minus',q,np.round(boot((score([mix],y0)['b']-t['b'])[m],rec[m]),3))
pickle.dump(L,open(OUT+'/b_probs.pkl','wb'))
