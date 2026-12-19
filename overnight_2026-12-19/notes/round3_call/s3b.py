"""Calibration of the jitter test on synthetic clustered bursts with NO fixed interval (200 sets), power with planted 330 ms pairs, and the follow-up >=80 ms test (post hoc filter, chosen after seeing the all-burst histogram by duration)."""
import sys,os;sys.path.insert(0,os.path.dirname(os.path.abspath(__file__)))
from s3_peak import *
b=pd.read_pickle(H+'/work/b_dedup.pkl');N=60
for nm,q in [('all>=40ms',b),('>=80ms',b[b.off-b.on>=.08])]:
    C0,C1,CA=[clips(x) for x in (q[q.half==0],q[q.half==1],q)]
    z=np.array([test(synth(C0,0),'B',N)['zmax'] for _ in range(150)]);q95,q99=np.percentile(z,[95,99]);print(nm,'clips',len(C0),len(C1),'synthetic no-peak max z: median %.1f 95%% %.1f 99%% %.1f'%(np.median(z),q95,q99),flush=True)
    for fr in (.02,.05,.1):
        o=[test(synth(C0,fr),'B',N) for _ in range(25)];hit=[(t['zmax']>q99) and abs(edges[t['best']]+20-330)<=40 for t in o];print('  planted',fr,'found at calibrated 1%:',np.mean(hit),flush=True)
    for mode in 'AB':
        d=test(C0,mode);h=test(C1,mode,win=d['best']);print(' ',mode,'disc best',edges[d['best']],'z %.1f'%d['zmax'],'p',d['p'],'held z %.1f'%h['zwin'],'obs/exp',h['obs'],round(h['exp'],1),'held own best',edges[h['best']],'%.1f'%h['zmax'])
        print('   windows',[(int(edges[i]),round(float(d['z'][i]),1),round(float(h['z'][i]),1)) for i in np.argsort(-d['z'])[:14]])
        al=test(CA,mode);np.savez(H+f'/work/peak_{nm[2:4]}_{mode}.npz',**{k:np.asarray(v) for k,v in al.items()})
        for y in sorted(q.year.unique()):
            o=test(clips(q[q.year==y]),mode,200,win=d['best']);i3=int(np.searchsorted(edges,310));print('    ',y,'at best: obs',o['obs'],'exp',round(o['exp'],1),'z %.1f'%o['zwin'],'| own best',edges[o['best']],'%.1f'%o['zmax'],'| z at 310-350 %.1f'%o['z'][i3],flush=True)
