import sys;sys.dont_write_bytecode=True
import importlib.util,inspect,numpy as np,pandas as pd,collections
P='/Users/matt/Worker/research/research_notes/OpenWhistle breakthrough methods/round3_call/'
s=importlib.util.spec_from_file_location('s7',P+'s7_calls.py');S=importlib.util.module_from_spec(s);s.loader.exec_module(S)
src=inspect.getsource(S.census);assert '-(abs(iv-.33))' in src
ns={'np':np,'TV':S.TV,'TF':S.TF,'TVs':S.TVs,'TFs':S.TFs};exec(src.replace('-(abs(iv-.33))','-iv'),ns);cen2=ns['census']
m=pd.read_csv(P+'meta.csv');m['file']=m.file.str[:-8];M={(a,b):(y,d) for a,b,y,d in zip(m.file,m.row,m.year,m.duration)}
fs=sorted(m.file.unique());half={f:i%2 for i,f in enumerate(fs)}
rng=np.random.default_rng(11);NS=20;out=collections.defaultdict(list)
def go(name,s,key,fn,B,V,F):
    c=[x for x in fn(B,V,F) if x['form']=='1V2F']
    for x in c: out[name].append((s,)+key+(x['on1'],x['on2']-x['on1']))
for tag,r,B,g in S.groups():
    d=B[:,1]-B[:,0] if len(B) else np.empty(0)
    if len(B)<2: continue
    V,F,Vr,Fr=g('V'),g('F'),g('Vr'),g('Fr');y,T=M[(tag,r)];k=(tag,r,y,half[tag])
    go('real',0,k,S.census,B,V,F);go('real_notie',0,k,cen2,B,V,F);go('mirror_both',0,k,S.census,B,Vr,Fr);go('mirrorF',0,k,S.census,B,V,Fr);go('mirrorV',0,k,S.census,B,Vr,F)
    if len(V)==0 or len(F)==0: continue
    for s_ in range(NS):
        a,b=rng.uniform(1.2,T-1.2,2) if T>2.4 else rng.uniform(0,T,2)
        sh=lambda X,a:np.c_[(X[:,0]+a)%T,X[:,1]]
        go('null_indep',s_,k,S.census,B,sh(V,a),sh(F,b))
        go('null_locked',s_,k,S.census,B,sh(V,a),sh(F,a))
        go('null_Fonly',s_,k,S.census,B,V,sh(F,b))
        go('null_Vonly',s_,k,S.census,B,sh(V,a),F)
C='s file row year half on1 iv'.split()
for n,v in out.items():
    q=pd.DataFrame(v,columns=C);ns_=q.s.nunique() if not n.startswith('null') else NS
    per=q.groupby('s').size();cl=q.drop_duplicates(['s','file','row']).groupby('s').size()
    print(n,'calls/set %.1f'%(len(q)/ns_),'max',per.max(),'clips/set %.1f'%(cl.sum()/ns_),'max',cl.max(),'half',(q.groupby('half').size()/ns_).round(1).to_dict(),'yr',(q.groupby('year').size()/ns_).round(1).to_dict(),'iv med',round(q.iv.median(),3),'iqr',q.iv.quantile([.25,.75]).round(3).tolist(),'clips>=2 %.1f'%(q.groupby(['s','file','row']).size().gt(1).sum()/ns_),flush=True)
