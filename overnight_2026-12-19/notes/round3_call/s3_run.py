import sys,os;sys.path.insert(0,os.path.dirname(os.path.abspath(__file__)))
from s3_peak import *
b,why=None,None;b0=load();b,why=dedupe(b0);print('bursts',len(b0),'after clip dedupe',len(b));print(pd.DataFrame(why,columns=['y','a','b','same']).value_counts())
b.to_pickle(H+'/work/b_dedup.pkl')
print(b.groupby('year').agg(n=('on','size')))
print('SYNTH');Cd=clips(b[b.half==0])
for fr in [0,.02,.05]:
    ps=[];w=[]
    for s in range(30 if fr==0 else 10): o=test(synth(Cd,fr),'B',100);ps.append(o['p']);w.append(edges[o['best']])
    print(fr,'reject .05:',np.mean(np.array(ps)<.05),'.01:',np.mean(np.array(ps)<=.01),'loc',w[:10],flush=True)
for mode in 'AB':
    d=test(Cd,mode);h=test(clips(b[b.half==1]),mode,win=d['best']);print(mode,'disc best',edges[d['best']],'z',d['zmax'],'p',d['p'],'| held z',h['zwin'],'p',h['pwin'],'obs/exp',h['obs'],h['exp'],'held own best',edges[h['best']],h['zmax'])
    top=np.argsort(-d['z'])[:15];print('  top windows',[(int(edges[i]),round(float(d['z'][i]),1)) for i in top])
    al=test(clips(b),mode);np.savez(H+f'/work/peak_{mode}.npz',**{k:np.asarray(v) for k,v in al.items()});print('  all',al['h'].tolist());print('  null',al['nullmean'].round(1).tolist())
    for y in sorted(b.year.unique()):
        o=test(clips(b[b.year==y]),mode,200,win=d['best']);print('  ',y,'obs',o['obs'],'exp',round(o['exp'],1),'z',round(o['zwin'],1),'own best',edges[o['best']],round(o['zmax'],1),'p',o['p'],flush=True)
