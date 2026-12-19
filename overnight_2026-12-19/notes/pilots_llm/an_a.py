"""Tables for A and B. All models scored on the same items (every whistle except the first of its recording)."""
import pickle,json,sys
from lib import *
j,T=labelled(); K=len(T); y0=j.y.to_numpy(); rec=j.recording.to_numpy(); date=j.date.to_numpy(); n=np.concatenate([np.arange(len(q)) for q in seqs(y0,rec)]); out=[]
def score(Ps,y):
    prev=np.r_[0,y[:-1]]; m=(n>0)&~np.isnan(Ps[0][:,0]); sw=m&(y!=prev); z=lambda fn:np.mean([fn(P) for P in Ps],0)
    return dict(m=m,sw=sw,b=z(lambda P:bits(np.nan_to_num(P),y)),acc=z(lambda P:(P.argmax(1)==y)*1.),bs=z(lambda P:bits(noprev(np.nan_to_num(P),prev),y)),accs=z(lambda P:(noprev(P,prev).argmax(1)==y)*1.))
def load(tag=''):
    R={k:v for k,v in pickle.load(open(f'{OUT}/a_pred{tag}.pkl','rb')).items() if k[1]!='done'}; R.update(pickle.load(open(f'{OUT}/a_renewal{tag}.pkl','rb'))); return R
R=load(sys.argv[1] if len(sys.argv)>1 else ''); tag=sys.argv[1] if len(sys.argv)>1 else ''
def get(D,m):
    y=y0 if D=='real' else shuffle_within(y0,rec,101+int(D[4:])); import re
    Ps=[P for (d,x),P in R.items() if d==D and (x==m or re.fullmatch(re.escape(m)+r'(_s\d)?(_z\d)?',x) or (('_k' in m) and re.fullmatch(re.escape(m.split('_k')[0])+r'_s\d_k'+m.split('_k')[1],x)))]
    return score(Ps,y)
MOD=['unigram','cache','repeat-last','ngram2','renewal','renewal-full','ngram3','ngram4','ngram5','ngram6','ngram7','ngram+cache','hmm','lstm','lstm_ens','tf','tf_ens','tf_bag-butlast','tf_bag-all','lstm+ngram+cache','tf+ngram+cache','bigram+gap','tf+time']
unit=rec if not tag else date
if __name__=='__main__':
    S={}
    for D in sorted({k[0] for k in R}):
        for m in MOD:
            try: s=get(D,m)
            except Exception: continue
            if not len(s['b']): continue
            S[D,m]=s; a=boot(s['b'][s['m']],unit[s['m']]); ac=boot(s['acc'][s['m']],unit[s['m']]); b=boot(s['bs'][s['sw']],unit[s['sw']]); out.append(dict(data=D,model=m,n=s['m'].sum(),bits=a[0],lo=a[1],hi=a[2],acc=ac[0],acc_lo=ac[1],acc_hi=ac[2],n_switch=s['sw'].sum(),raw_bits_on_switch=s['b'][s['sw']].mean(),raw_acc_on_switch=s['acc'][s['sw']].mean(),which_type_bits=b[0],wl=b[1],wh=b[2],which_type_acc=s['accs'][s['sw']].mean()))
    X=pd.DataFrame(out); X.to_csv(f'{OUT}/a_table{tag}.csv',index=False); print(X.round(3).to_string())
    def d(a,b,lab=''):
        A,B=S[a],S[b]; m=A['m']&B['m']; q=boot(A['b'][m]-B['b'][m],unit[m]); sw=A['sw']&m; r=boot(A['bs'][sw]-B['bs'][sw],unit[sw]); rw=boot(A['b'][sw]-B['b'][sw],unit[sw]); rp=m&~sw; e=boot(A['b'][rp]-B['b'][rp],unit[rp]); f=lambda x:f'{x[0]:+.3f} [{x[1]:+.3f},{x[2]:+.3f}]'
        print(f'{a[1]:18s} - {b[1]:14s} ({a[0]}) all {f(q)} | switches, raw {f(rw)} | switches, which type {f(r)} | repeats {f(e)}')
    for a,b in [('tf','ngram3'),('lstm','ngram3'),('tf_ens','ngram3'),('lstm_ens','ngram3'),('hmm','ngram3'),('ngram+cache','ngram3'),('ngram5','ngram3'),('tf','ngram+cache'),('lstm','ngram+cache'),('tf_ens','ngram+cache'),('lstm_ens','ngram+cache'),('tf+ngram+cache','ngram+cache'),('lstm+ngram+cache','ngram+cache'),('ngram3','ngram2'),('renewal','ngram2'),('renewal-full','ngram2'),('ngram3','renewal'),('ngram5','renewal'),('ngram+cache','renewal'),('lstm','renewal'),('tf','renewal'),('lstm_ens','renewal'),('tf_ens','renewal'),('tf','tf_bag-butlast'),('tf_bag-butlast','tf_bag-all'),('tf+time','tf'),('bigram+gap','ngram2'),('tf+time','bigram+gap')]:
        if ('real',a) in S and ('real',b) in S: d(('real',a),('real',b))
    for m in MOD:
        if ('real',m) in S and ('shuf0',m) in S:
            A,B=S['real',m],S['shuf0',m]; q=boot(A['b'][n>0]-B['b'][n>0],unit[n>0]); print(f'real minus shuffled within recording, {m:18s}',np.round(q,3))
    print('context length (one net, scored with the last k whistles)')
    for mm in ['tf','lstm']:
        for D in ['real','shuf0']:
            if (D,mm) not in S: continue
            z={k:get(D,f'{mm}_k{k}') for k in [0,1,2,3,5,10,20,64]}; print(D,mm,{k:round(v['b'][n>0].mean(),3) for k,v in z.items()},'| which type at switches',{k:round(v['bs'][v['sw']].mean(),3) for k,v in z.items()})
            for a,b in [(64,1),(64,2),(64,3),(64,5),(64,10)]: print('   k',a,'minus k',b,np.round(boot(z[a]['b'][n>0]-z[b]['b'][n>0],unit[n>0]),3))
