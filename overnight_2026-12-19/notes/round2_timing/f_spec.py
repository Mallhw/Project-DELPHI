import sys;sys.path.insert(0,sys.argv[1]);from lib import *
import pyarrow.parquet as pq,pyarrow.compute as pc,glob,io,soundfile as sf
from scipy.signal import spectrogram
import matplotlib;matplotlib.use('Agg');import matplotlib.pyplot as plt
D=sys.argv[1];d=load();rows=[]
for r,g in d.groupby('recording'):
    s,e,t=g.start_s.values,g.end_s.values,g.t.values;ev=join(s,e,t);S,E,T=events(s,e,t);id=g.whistle_id.values
    for i in range(len(S)-1):
        gap=S[i+1]-E[i];a=np.where(ev==i)[0];a=a[np.argmax(e[a])];b=np.where(ev==i+1)[0][0]
        rows.append((r,g.date.iloc[0],id[a],id[b],T[i],T[i+1],gap))
p=pd.DataFrame(rows,columns='rec date a b ta tb gap'.split());x=p.ta!=p.tb
q=pd.concat([p[x&(p.gap>=.5)&(p.gap<1)].sample(50,random_state=5).assign(cls='near'),p[x&(p.gap>=2)&(p.gap<4)].sample(50,random_state=6).assign(cls='control'),p[~x&(p.gap>=.5)&(p.gap<1)].sample(20,random_state=7).assign(cls='same')])
q=q.sample(frac=1,random_state=8).reset_index(drop=True);q.to_csv(D+'/spec/key.csv')
need=set(q.a)|set(q.b);A={}
for f in sorted(glob.glob('/Users/matt/Worker/data/openwhistle/classification/unbalanced/*.parquet')):
    P=pq.ParquetFile(f)
    for k in range(P.num_row_groups):
        t=P.read_row_group(k,columns=['whistle_name','audio'])
        for i,n in enumerate(t['whistle_name'].to_pylist()):
            if n in need and n not in A:A[n]=sf.read(io.BytesIO(t['audio'][i].as_py()['bytes']))
print(len(need),len(A),list(A.values())[0][1])
def sp(n):
    y,sr=A[n];y=y if y.ndim==1 else y[:,0];f,t,Z=spectrogram(y,sr,nperseg=1024,noverlap=896);m=(f>2000)&(f<21500);Z=10*np.log10(Z[m]+1e-14);return f[m],t,Z-np.median(Z,1,keepdims=True),len(y)/sr
for g in range(0,len(q),12):
    fig,ax=plt.subplots(3,4,figsize=(19,12))
    for k,a in enumerate(ax.flat):
        if g+k>=len(q):a.axis('off');continue
        off=0
        for n in(q.a[g+k],q.b[g+k]):
            f,t,Z,L=sp(n);a.imshow(Z,origin='lower',aspect='auto',extent=[off,off+L,f[0]/1e3,f[-1]/1e3],vmin=0,vmax=25,cmap='gray_r');off+=L+.15
        a.set_xlim(0,max(off-.15,1.8));a.set_ylim(2,21.5);a.set_title(f'#{g+k}')
    plt.tight_layout();plt.savefig(D+f'/spec/grid_{g//12:02d}.png',dpi=72);plt.close()
