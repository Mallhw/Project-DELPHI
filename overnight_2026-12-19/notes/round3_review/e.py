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
calls=pd.read_csv(P+'candidate_calls.csv');A=calls[calls.tier=='A_all_four'].copy();A['file']=A.file.str[:-8]
real=collections.defaultdict(list)
for x in A.itertuples(): real[(x.file,x.row)].append((x.burst1_on_s,x.burst2_on_s,x.burst1_off_s,x.burst2_off_s,x.v_score,x.fall_score))
cmpV=[];cmpF=[];hit={'mirror_both':[0,0]}
for tag,r,B,g in S.groups():
    if len(B)<2: continue
    V,F,Vr,Fr=g('V'),g('F'),g('Vr'),g('Fr');y,T=M[(tag,r)];k=(tag,r,y,half[tag])
    for (a1,a2,o1,o2,vs,fs_) in real.get((tag,r),[]):
        v=Vr[(Vr[:,0]>=o1-.03)&(Vr[:,0]<=a2+.02)];f=Fr[(Fr[:,0]>=o2-.08)&(Fr[:,0]<=o2+.12)]
        cmpV.append((vs,v[:,1].max() if len(v) else 0));cmpF.append((fs_,f[:,1].max() if len(f) else 0))
    for x in S.census(B,Vr,Fr):
        if x['form']=='1V2F': hit['mirror_both'][any(abs(x['on1']-q[0])<.06 for q in real.get((tag,r),[]))]+=1
    if len(V)==0 or len(F)==0: continue
    for s_ in range(NS):
        sh=lambda X,a:(lambda Z:Z[(Z[:,0]>0)&(Z[:,0]<T)])(np.c_[X[:,0]+a,X[:,1]])
        for nm,lo,hi in (('lock_0.25-0.7',.25,.7),('lock_0.5-1.1',.5,1.1),('lock_1.7-5',1.7,5)):
            a=rng.uniform(lo,hi)*rng.choice([-1,1]);go(nm,s_,k,S.census,B,sh(V,a),sh(F,a))
for n,v in out.items():
    q=pd.DataFrame(v,columns='s file row year half on1 iv'.split());per=q.groupby('s').size();cl=q.drop_duplicates(['s','file','row']).groupby('s').size();print(n,per.mean().round(1),per.max(),'clips',cl.mean().round(1),cl.max())
print('mirror_both [not at a real call, at a real call]',hit)
V=np.array(cmpV);F=np.array(cmpF);print('n',len(V),'real V score > mirrored in',(V[:,0]>V[:,1]).sum(),'F',(F[:,0]>F[:,1]).sum(),'both',((V[:,0]>V[:,1])&(F[:,0]>F[:,1])).sum(),'mirrored F passes 8:',(F[:,1]>=8).sum(),'mirr V passes .2',(V[:,1]>=.2).sum(),'medians',np.median(V,0),np.median(F,0))
