"""Does prediction error line up with gaps, type switches or NSW_1 bursts? AUC .5 = no relation. Intervals resample recordings / time blocks."""
import pickle
from an_a import *
from scipy.stats import rankdata
def auc(s,y,g):
    num=den=0
    for v in np.unique(g):
        m=g==v; a=y[m]; n1=a.sum(); n0=m.sum()-n1
        if n1 and n0: r=rankdata(s[m]); num+=r[a].sum()-n1*(n1+1)/2; den+=n1*n0
    return num/den if den else np.nan
def rep(lab,S,y,m,unit,strat=None,B=400):
    g=np.zeros(len(y),int) if strat is None else strat; ix=np.flatnonzero(m); u,inv=np.unique(unit[ix],return_inverse=True); by=[ix[inv==i] for i in range(len(u))]; rng=np.random.default_rng(0); res=[np.concatenate([by[i] for i in rng.integers(0,len(u),len(u))]) for _ in range(B)]
    print(f'\n{lab}  (n={m.sum()}, positives={y[m].sum()})')
    for k,s in S.items(): b=[auc(s[r],y[r],g[r]) for r in res]; print(f'   {k:34s} AUC {auc(s[ix],y[ix],g[ix]):.3f} [{np.nanquantile(b,.025):.3f},{np.nanquantile(b,.975):.3f}]')
y=y0; m=n>0; gap=j.gap.fillna(0).to_numpy(); sw=m&(y!=np.r_[0,y[:-1]]); pr=np.r_[0,y[:-1]]
S={'unigram':get('real','unigram')['b'],'bigram':get('real','ngram2')['b'],'renewal':get('real','renewal')['b'],'trigram':get('real','ngram3')['b'],'lstm (3-seed mean)':get('real','lstm_ens')['b'],'transformer (3-seed mean)':get('real','tf_ens')['b']}
S['transformer minus bigram']=S['transformer (3-seed mean)']-S['bigram']
rep('TYPE SEQUENCES: surprise -> type switch',S,sw,m,rec)
for t in (1,10): 
    rep(f'surprise -> silence before whistle > {t} s',S,gap>t,m,rec); rep(f'  same, split by switch/repeat (removes the switch effect)',S,gap>t,m,rec,sw.astype(int)); rep(f'  same, within previous-type x next-type pairs',S,gap>t,m,rec,pr*10+y)
X='/Users/matt/Worker/projects/openwhistle-explorer/cache/'; Bu=pd.read_parquet(X+'labelled_bursts.parquet'); Me=pd.read_parquet(X+'labelled_meta.parquet',columns=['whistle_name','label']); assert (Bu.label.to_numpy()==Me.label.to_numpy()).all(); Bu['id']=Me.whistle_name.to_numpy()
bu=j.id0.map(dict(zip(Bu.id,Bu.nb>0))).to_numpy(bool); print('burst share by type',pd.Series(bu).groupby(j.type).mean().round(2).to_dict())
rep('surprise -> burst on this whistle, within type',S,bu,m,rec,y); rep('  NSW_1 only',S,bu,m&(y==T.index('NSW_1')),rec)
rep('  NSW_1 only, split by switch/repeat',S,bu,m&(y==T.index('NSW_1')),rec,sw.astype(int))
pb=np.r_[False,bu[:-1]]; rep('previous whistle had a burst -> surprise of THIS whistle, within previous type',S,pb,m,rec,pr)
# shape tokens on the labelled recordings
R4=pickle.load(open(OUT+'/c4_transfer.pkl','rb')); J=R4['meta']; nn_=R4[('recording','n')]; t=J.tok64.to_numpy(); P4=lambda p:np.mean([bits(P,t) for z,P in R4.items() if isinstance(z,tuple) and z[0]=='recording' and z[1].split('_s')[0]==p],0); r4=J.recording.to_numpy()
C=np.load(OUT+'/lab_c.npy'); JJ=pd.read_parquet(OUT+'/lab_units.parquet'); JJ['i']=np.arange(len(JJ)); ii=JJ[JJ.has].sort_values(['recording','start']).i.to_numpy(); c=C[ii]; dist=np.r_[0,np.sqrt(((c[1:]-c[:-1])**2).mean(1))]; ty=J.type.to_numpy(); sw4=(nn_>0)&(ty!=np.concatenate([np.array([''],dtype=object),ty[:-1].astype(object)])); g4=(J.ta-J.groupby('recording').tb.shift()).fillna(0).to_numpy()
S4={'unigram':P4('unigram'),'bigram':P4('ngram2'),'GPT fine-tuned':P4('tf 2124 fine-tuned'),'GPT pretrained zero-shot':P4('tf 2124 zero-shot'),'pitch distance to previous (no model)':dist}; S4['GPT minus unigram']=S4['GPT fine-tuned']-S4['unigram']
rep('SHAPE TOKENS, labelled: surprise -> expert type switch',S4,sw4,nn_>0,r4); rep('shape tokens, labelled: surprise -> silence >10 s',S4,g4>10,nn_>0,r4); rep('  same, split by switch/repeat',S4,g4>10,nn_>0,r4,sw4.astype(int))
# 114 h
R=pickle.load(open(OUT+'/c2_main64.pkl','rb')); M=R['meta']; U=pd.read_parquet(OUT+'/units.parquet'); U=U[U.split=='test'].reset_index(drop=True); assert (U.tok64.to_numpy()==M.y.to_numpy()).all(); b=M.block.to_numpy(); mu=(M.n>0).to_numpy(); gp=U.gap.fillna(0).to_numpy()
SU={'unigram':R['unigram']['b'],'bigram':R['ngram2']['b'],'GPT':np.mean([R[f'tf_s{s}']['b'] for s in range(3)],0)}; SU['GPT minus unigram']=SU['GPT']-SU['unigram']; SU['GPT minus bigram']=SU['GPT']-SU['bigram']
yr=U.year.to_numpy(); rep('114 h TEST: surprise -> gap >1.6 s vs shorter, within year',SU,gp>1.6,mu,b,yr); rep('  same, excluding gaps <0.8 s (detector grid)',SU,gp>1.6,mu&(gp>.8),b,yr); rep('  same, within token repeat/not',SU,gp>1.6,mu&(gp>.8),b,yr*2+(M.y==M.prev).to_numpy())
for q,v in [('duration',U.dur),('voiced fraction',U.voiced),('pieces joined',U.n),('gap',U.gap)]:
    print('Spearman GPT surprise vs',q,round(pd.Series(SU['GPT'][mu]).corr(v[mu].reset_index(drop=True),method='spearman'),3),'| vs extra surprise over unigram',round(pd.Series(SU['GPT minus unigram'][mu]).corr(v[mu].reset_index(drop=True),method='spearman'),3))
