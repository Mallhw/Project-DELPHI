"""paired transfer contrasts (recordings resampled) and full-stream contrasts"""
import pickle
from lib import *
R=pickle.load(open(OUT+'/c4_transfer.pkl','rb')); J=R['meta']; y=J.tok64.to_numpy(); rec=J.recording.to_numpy()
for cut in ['recording','bout']:
    n=R[(cut,'n')]; m=n>0; B=lambda p:np.mean([bits(P,y) for z,P in R.items() if isinstance(z,tuple) and z[0]==cut and z[1].split('_s')[0]==p],0); print(cut,'n',m.sum(),'recordings',len(np.unique(rec[m])))
    for a,b in [('tf 2124 fine-tuned','tf scratch'),('tf all fine-tuned','tf scratch'),('tf all fine-tuned','tf 2124 fine-tuned'),('tf 2124 fine-tuned','ngram2'),('tf 2124 fine-tuned','ngram3 adapted from 2124'),('tf scratch','ngram2'),('ngram3 adapted from 2124','ngram3'),('tf 2124 zero-shot','unigram')]: print('  ',a,'-',b,np.round(boot((B(a)-B(b))[m],rec[m]),3))
R=pickle.load(open(OUT+'/c3_full.pkl','rb')); M=R['meta']; u=M.block.to_numpy(); ok=(M.unit>0).to_numpy(); k=M.kind.to_numpy(); T=np.mean([R[f'tf_s{s}'] for s in (0,1)],0); print(R['note'])
for i,nm in enumerate(['gap bin','duration bin','shape']):
    q=ok&(k==i); print(nm,'n',q.sum(),'unigram-of-kind ref (order1 is over all kinds)',[R[f'ngram{o}'][q].mean().round(3) for o in (2,3,4,5,7)],'GPT',T[q].mean().round(3),'GPT-4gram',np.round(boot((T-R['ngram4'])[q],u[q]),3),'context in tokens',{c:np.mean([R[f'tf_s{s}_k{c}'][q].mean() for s in (0,1)]).round(3) for c in (3,6,9,12,24)})
