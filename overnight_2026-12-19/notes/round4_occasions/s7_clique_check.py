"""Re-check 'different audio' with a 3-11 kHz band and a positive control (two-hydrophone copies and self-overlaps)."""
import os,io,numpy as np,pandas as pd,soundfile as sf,pyarrow.parquet as pq
from scipy.signal import resample_poly,butter,sosfiltfilt
H=os.path.dirname(os.path.abspath(__file__));R3=os.path.dirname(H)+'/round3_call';c=pd.read_pickle(R3+'/work/calls.pkl');c=c[c.form=='1V2F'];m=pd.read_csv(R3+'/meta.csv');m['file']=m.file.str[:-8]
C=c.groupby(['file','row']).size().rename('calls').reset_index().merge(m,on=['file','row']);A={};so=butter(4,[3000,11000],'band',fs=24000,output='sos')
def aud(f,r):
    if (f,r) not in A:
        P=pq.ParquetFile(f'/Users/matt/Worker/data/openwhistle/pretraining/data/{f}.parquet');b=0
        for g in range(P.num_row_groups):
            k=P.metadata.row_group(g).num_rows
            if b<=r<b+k: A[(f,r)]=sosfiltfilt(so,resample_poly(sf.read(io.BytesIO(P.read_row_group(g,columns=['audio']).column(0)[r-b].as_py()['bytes']),dtype='float32')[0],1,4)).astype('f4');break
            b+=k
    return A[(f,r)]
def cor(p,q):
    a,b=max(p.start_time,q.start_time),min(p.end_time,q.end_time);X=aud(p.file,p.row)[int((a-p.start_time)*24000):int((b-p.start_time)*24000)];Y=aud(q.file,q.row)[int((a-q.start_time)*24000):int((b-q.start_time)*24000)]
    k=1<<int(np.ceil(np.log2(len(X)+len(Y))));z=np.fft.irfft(np.fft.rfft(X,k)*np.conj(np.fft.rfft(Y,k)));i=int(np.abs(z).argmax());return abs(z[i])/np.sqrt((X@X)*(Y@Y)),(i if i<k/2 else i-k)/24000
out=[]
for y,g in C.groupby('year'):
    L=list(g.sort_values('start_time').itertuples());N=len(L);adj=np.zeros((N,N),bool);cs=[]
    for i in range(N):
        for j in range(i+1,N):
            if L[i].hydrophone==L[j].hydrophone and min(L[i].end_time,L[j].end_time)-max(L[i].start_time,L[j].start_time)>=1.5:
                r,lag=cor(L[i],L[j]);cs.append((round(float(r),3),round(lag,2)));adj[i,j]=adj[j,i]=r<.2
    best=[]
    def grow(cl,cand):
        global best
        if len(cl)>len(best): best=cl
        for q,x in enumerate(cand): grow(cl+[x],[z for z in cand[q+1:] if adj[x,z]])
    grow([],list(range(N)));print(y,'pairs',len(cs),'highest',sorted(cs)[-6:],'min recordings',len(best),[(L[b].start_time,L[b].end_time,L[b].calls) for b in best])
# positive control: any same-year same-hydrophone clips with overlapping time among ALL clips: how often same audio?
s=m[m.year==2021].sample(frac=1,random_state=1);rng=np.random.default_rng(0);P=[]
t=m[(m.year==2021)&(m.hydrophone=='channel_0')].sort_values('start_time');t=t[(t.duration<20)].reset_index(drop=True)
for i in rng.permutation(len(t)-1)[:60]:
    p,q=t.loc[i],t.loc[i+1]
    if min(p.end_time,q.end_time)-max(p.start_time,q.start_time)>=1.5: P.append(round(float(cor(p,q)[0]),3))
print('random overlapping same-hydrophone 2021 pairs',len(P),sorted(P)[-8:])
h=m[m.year==2023].sort_values('start_time').reset_index(drop=True);h=h[h.duration<20];a=h[h.hydrophone=='channel_0'].merge(h[h.hydrophone=='channel_1'],on=['start_time','end_time'],suffixes=('','_q')).sample(15,random_state=1)
print('two-hydrophone same start/end',sorted(round(float(cor(p,pd.Series(dict(file=p.file_q,row=p.row_q,start_time=p.start_time,end_time=p.end_time)))[0]),2) for _,p in a.iterrows()))
