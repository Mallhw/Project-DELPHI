"""Two-hydrophone delay check, signature loop period by map autocorrelation, labelled NSW_1 with enough lead time."""
import sys,os;sys.path.insert(0,os.path.dirname(os.path.abspath(__file__)))
from vtemp import *;from lib import *;from scipy.signal import butter,sosfiltfilt
c=pd.read_pickle(H+'/work/allforms.pkl');fi=lambda *b:butter(4,b,'bp',fs=96000,output='sos')
def lag(a,b,mx):
    n=1<<int(np.ceil(np.log2(len(a)+len(b))));x=np.fft.irfft(np.fft.rfft(a,n)*np.conj(np.fft.rfft(b,n)),n);x=np.r_[x[-mx:],x[:mx+1]];x=np.abs(x)/np.sqrt((a*a).sum()*(b*b).sum()+1e-20);j=x.argmax();return (j-mx)/96.,float(x[j]),float(np.median(x))
print('two-hydrophone copies: lag (ms) of burst1, burst2, falling whistle, with peak corr')
D2=c[(c.dup_of>=0)]
for r in D2.itertuples():
    o=c.loc[r.dup_of]
    if o.hyd==r.hyd: continue
    k=r if r.form=='1V2F' else o if o.form=='1V2F' else None
    if k is None: continue
    sg=lambda q,a,b,s:sosfiltfilt(s,np.nan_to_num(seg(q.file,q.row,k.start+a-q.start,k.start+b-q.start)))
    try: 
        out=[]
        for a,b,s in ((k.on1,k.off1,fi(4000,40000)),(k.on2,k.off2,fi(4000,40000)),(k.off2+.01,k.off2+.35,fi(7000,13500))): out.append(lag(sg(r,a,b,s),sg(o,a,b,s),9600))
        print(' ',r.year,r.form,o.form,r.hyd,o.hyd,round(k.start+k.on1,1),' '.join('%.2f(%.2f/%.2f)'%z for z in out))
    except FileNotFoundError: pass
# labelled loops
import pyarrow.parquet as pq
rng=np.random.default_rng(0);R={}
nm=['NSW_3','NSW_2','NSW_1','SW_Dana','SW_Luna','SW_Nana','SW_Neo','SW_Nikita','SW_Shy','SW_Yosefa']
for f in sorted(glob.glob(D+'classification/unbalanced/train*.parquet'))[:4]:
    p=pq.ParquetFile(f)
    for g in range(p.num_row_groups):
        t=p.read_row_group(g,columns=['audio','label','duration']);au=t.column(0)
        for i,(l,du) in enumerate(zip(t.column(1).to_pylist(),t.column(2).to_pylist())):
            if l in (0,1,2) or du<1.0 or len(R.setdefault(l,[]))>=150: continue
            x,fr=sf.read(io.BytesIO(au[i].as_py()['bytes']),dtype='float32');L=lmap(resample_poly(x,320,147).astype('f4'));n=len(L);S=(L*L).sum(1);cs=np.r_[0,np.cumsum(S)];a=[]
            for k in range(40,min(360,n-80)): a.append((L[:-k]*L[k:]).sum()/np.sqrt((cs[n-k])*(cs[n]-cs[k])+1e-9))
            a=np.array(a)
            if len(a)<5: continue
            j=a[20:].argmax()+20 if len(a)>30 else a.argmax()
            if a[j]>.45 and 0<j<len(a)-1: R[l].append((j+40)*2.5)
print('signature loop period from long labelled clips (autocorrelation peak >0.45, lag 150-900 ms):')
for l,v in R.items():
    v=np.array(v)
    if len(v)>=10: 
        m=np.median(v);w=v[abs(v/m-1)<.3];print('  ',nm[l],'n',len(v),'median %.0f ms, CV %.3f; within 30%% of median n=%d CV %.3f'%(m,v.std()/v.mean(),len(w),w.std()/w.mean()))
# labelled NSW_1
d=pd.read_pickle(H+'/work/lab_census.pkl');W=pd.read_csv('/Users/matt/Worker/projects/Project-DELPHI/data/whistles.csv').set_index('whistle_id');n=W[W.type=='NSW_1'];z=d[d.type=='NSW_1'];rank=['1V2F','1-2F','-V2F','--2F','1V-F','-V-F','---F'];z=z[z.form.isin(rank)].copy();z['k']=z.form.map(rank.index);b=z.sort_values('k').drop_duplicates('wid');print('best form per NSW_1 clip (n=%d clips):'%len(n),b.form.value_counts().to_dict(),'no match',len(n)-len(b))
late=b[b.tf>=.5];print('falling part starts >=0.5 s into clip:',len(late),late.form.value_counts().to_dict());early=b[b.tf<.5];print('<0.5 s:',len(early),early.form.value_counts().to_dict())
mt=pd.read_csv(H+'/work/match.csv').set_index('type');tot=W.groupby('type').size();x=d[d.form.isin(['1V2F'])].groupby('type').wid.nunique();print('full-call clips by type',x.to_dict(),'of',tot.to_dict())
