import sys,os;os.environ['OMP_NUM_THREADS']='3';os.environ['OPENBLAS_NUM_THREADS']='3';os.environ['VECLIB_MAXIMUM_THREADS']='3'
sys.path.insert(0,sys.argv[1]);from core import *
import pyarrow.parquet as pq,glob,io,soundfile as sf,cv2
from scipy.signal import stft
from sklearn.svm import SVC;from sklearn.pipeline import make_pipeline;from sklearn.preprocessing import StandardScaler;from sklearn.decomposition import PCA;from sklearn.model_selection import GroupKFold
cv2.setNumThreads(1)
d=load();F={};names=list(pd.Categorical(d.type).categories)
for f in sorted(glob.glob('/Users/matt/Worker/data/openwhistle/classification/unbalanced/*.parquet')):
    Q=pq.ParquetFile(f)
    for k in range(Q.num_row_groups):
        t=Q.read_row_group(k,columns=['whistle_name','audio'])
        for n,a in zip(t['whistle_name'].to_pylist(),t['audio']):
            y,sr=sf.read(io.BytesIO(a.as_py()['bytes']));y=y if y.ndim==1 else y[:,0]
            if len(y)<1200:y=np.pad(y,(0,1200-len(y)))
            fr,_,Z=stft(y,sr,nperseg=1024,noverlap=768);m=(fr>3000)&(fr<21500);Z=10*np.log10(np.abs(Z[m])**2+1e-14);Z-=np.median(Z,1,keepdims=True);Z-=np.median(Z,0,keepdims=True)
            F[n]=np.r_[cv2.resize(np.clip(Z,0,25).astype('f4'),(32,48),interpolation=cv2.INTER_AREA).ravel(),np.full(20,len(y)/sr*20)]
X=np.array([F[i] for i in d.whistle_id]);print(X.shape)
c=d.t.values;P=np.zeros((len(d),10));
for tr,te in GroupKFold(5).split(X,c,d.date):
    m=make_pipeline(PCA(120,random_state=0),StandardScaler(),SVC(C=5,class_weight='balanced',decision_function_shape='ovr')).fit(X[tr],c[tr]);P[np.ix_(te,m.classes_)]=m.decision_function(X[te])
pred=P.argmax(1);ok=pred==c;print('date-held-out accuracy',ok.mean());print(pd.Series(ok).groupby(d.type.values).mean().round(3).to_string())
d['ok']=ok;d['pred']=pred;d[['whistle_id','type','ok','pred']].to_csv(sys.argv[1]+'/clf.csv',index=False)
# agreement at cross pairs, by gap
A=[]
for r,g in d.groupby('recording'):
    s,e,t=g.start_s.values,g.end_s.values,g.t.values;ev=join(s,e,t);S,E,T=events(s,e,t);k=g.ok.values;pr=g.pred.values
    for i in range(len(S)-1):
        if T[i]!=T[i+1]:
            a=np.where(ev==i)[0];b=np.where(ev==i+1)[0];a=a[np.argmax(e[a])];b=b[0];A.append((S[i+1]-E[i],k[a]&k[b],pr[a]==pr[b]))
A=np.array(A,float)
for lo,hi in[(-2,0),(0,.5),(.5,1),(1,2),(2,4),(4,10)]:
    m=(A[:,0]>=lo)&(A[:,0]<hi);print('cross pairs gap',lo,hi,'n',m.sum(),'both labels confirmed %.2f'%A[m,1].mean(),'classifier calls both the SAME type %.2f'%A[m,2].mean())
dt=d.groupby('recording').date.first().values
R=run(recs_of(d),'bout',nrep=500);print('all',summ(R,dt),contrast(R,dt))
def test(dd,n):
    q=dd.groupby('recording').date.first().values
    for W in(5.,1.5):
        R=run(recs_of(dd),'bout',W=W,nrep=1000);print(n,'labels',len(dd),'W',W,summ(R,q),'contrast',contrast(R,q),'bins',{b:summ(R,q,0,*b)['ratio'] for b in[(0,.5),(1,1.5),(1.5,2),(2,3)]})
test(d[d.ok],'classifier-confirmed only')
d2=d.copy();d2['t']=pred;test(d2,'classifier labels instead of human labels')
rng=np.random.default_rng(0);test(d[rng.random(len(d))<ok.mean()],'random same-size drop (reference)')
