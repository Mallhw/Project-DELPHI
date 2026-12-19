import pickle,glob,sys
from lib import *
N=['main64','shuf64','k16','k256','embn','embr','loyo2021','loyo2023','loyo2024']; f3=lambda x:f'{x[0]:+.3f} [{x[1]:+.3f},{x[2]:+.3f}]'
for nm in N:
    fn=f'{OUT}/c2_{nm}.pkl'
    if not os.path.exists(fn): continue
    R=pickle.load(open(fn,'rb')); M=R['meta']; m=(M.n>0).to_numpy(); sw=m&(M.y!=M.prev).to_numpy(); u=M.block.to_numpy(); G={}
    import re
    for k,v in R.items():
        if k in('meta','note'): continue
        b=re.sub(r'_s\d','',k); b=re.sub(r'_z\d','',b); G.setdefault(b,[]).append(v)
    S={k:{q:np.mean([z[q] for z in v],0) for q in('b','bs','acc','accs')} for k,v in G.items()}
    print(f'\n=== {nm}: {m.sum()} test items, {sw.sum()} switches, {len(np.unique(u))} time blocks, {M.segment.nunique()} segments; config {R["note"].get("cfg")}')
    for k in S:
        if '_k' in k: continue
        s=S[k]; print(f'  {k:20s} bits {boot(s["b"][m],u[m])[0]:.3f} [{boot(s["b"][m],u[m])[1]:.3f},{boot(s["b"][m],u[m])[2]:.3f}] acc {s["acc"][m].mean():.3f} | switches: which-code bits {s["bs"][sw].mean():.3f} acc {s["accs"][sw].mean():.3f}')
    def d(a,b,q='b',mm=m):
        if a in S and b in S: print(f'  {a} - {b}: all {f3(boot((S[a]["b"]-S[b]["b"])[m],u[m]))} | switches {f3(boot((S[a]["bs"]-S[b]["bs"])[sw],u[sw]))}')
    for a,b in [('tf','ngram3'),('tf_ens','ngram3'),('tf','ngram2'),('ngram3','ngram2'),('ngram+cache','ngram3'),('tf','ngram+cache'),('tf_ens','ngram+cache'),('unigram|condition','unigram'),('swap','unigram'),('swap','unigram|condition'),('bag-all','swap'),('bag-butlast','bag-all'),('tf','bag-butlast'),('tf','bag-all'),('tf_k32','tf_k1'),('tf_k32','tf_k2'),('tf_k32','tf_k3'),('tf_k32','tf_k6'),('tf_k1','tf_k0')]: d(a,b)
    print('  context length',{int(k.split('_k')[1]):round(S[k]['b'][m].mean(),3) for k in S if '_k' in k}); l=m&(M.n>=8).to_numpy(); print('  items with >=8 earlier units, n',l.sum(),{int(k.split('_k')[1]):round(S[k]['b'][l].mean(),3) for k in S if '_k' in k},'ngram3',S['ngram3']['b'][l].mean().round(3) if 'ngram3' in S else '')
    print('  by year tf - unigram|condition:',{int(y):round((S['tf']['b']-S['unigram|condition']['b'])[m&(M.year==y)].mean(),3) for y in M.year.unique()},' tf - ngram3:',{int(y):round((S['tf']['b']-S['ngram3']['b'])[m&(M.year==y)].mean(),3) for y in M.year.unique()}) if 'ngram3' in S else None
