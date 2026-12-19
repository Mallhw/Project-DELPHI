"""Cut 100 five-second clips of unlabelled OpenWhistle audio for marking by hand -> labelling/.

    python scripts/make_marking_clips.py <pretraining folder>
60 clips are random moments (these measure what the finders miss); 20 hold an automatic click train and 20 an automatic
burst (these measure false alarms). Which is which is only in labelling/clips_key.csv: don't open it before marking."""
import glob, io, json, sys, wave
from concurrent.futures import ProcessPoolExecutor
from pathlib import Path
import numpy as np, pandas as pd, pyarrow.parquet as pq, soundfile as sf
from PIL import Image
from scipy.signal import resample_poly, spectrogram
O=Path(__file__).resolve().parent.parent/"labelling"; C=O/"clips"; L=5.; FS=96000
STOPS=np.array([[4,24,30],[10,66,78],[50,140,146],[176,222,206],[255,255,240]],float)
EXAMPLES=[("whistle","train-00014-of-00142.parquet",157,5.94,.7),("clicks","train-00098-of-00142.parquet",123,10.9,1.2),("burst","train-00014-of-00142.parquet",157,5.1,1.2)]
def picture(x,w,h,path,q=80):
    f,t,S=spectrogram(x,FS,window="hann",nperseg=512,noverlap=384,nfft=1024); D=10*np.log10(S[1:]+1e-14); D-=np.median(D,1,keepdims=True)
    e=np.linspace(0,D.shape[1],w+1).astype(int); D=np.stack([D[:,a:max(b,a+1)].max(1) for a,b in zip(e[:-1],e[1:])],1)
    v=np.clip((D-6)/32,0,1)[::-1]; rgb=np.stack([np.interp(v,np.linspace(0,1,5),STOPS[:,i]) for i in range(3)],-1).astype(np.uint8); Image.fromarray(rgb).resize((w,h),Image.BILINEAR).save(path,quality=q)
def audio(src,f,row,s,n):
    p=pq.ParquetFile(f"{src}/data/{f}"); k=0
    for g in range(p.metadata.num_row_groups):
        m=p.metadata.row_group(g).num_rows
        if row<k+m: b=p.read_row_group(g,columns=["audio"]).slice(row-k,1).to_pylist()[0]["audio"]["bytes"]; break
        k+=m
    x,sr=sf.read(io.BytesIO(b)); assert sr==FS; return x[int(s*FS):int(s*FS)+int(n*FS)]
def cut(a):
    src,r=a; x=audio(src,r["file"],r["row"],r["start"],L); x=x-x.mean(); picture(x,2400,400,C/f"{r['id']}.webp",95)
    y=resample_poly(x,1,2); y=y/np.percentile(np.abs(y),99.95)*.5; w=wave.open(str(C/f"{r['id']}.wav"),"wb"); w.setnchannels(1); w.setsampwidth(2); w.setframerate(48000); w.writeframes((np.clip(y,-1,1)*32767).astype("<i2").tobytes()); w.close(); return len(x)
def example(a): src,(n,f,row,s,d)=a; picture(audio(src,f,row,s,d),600,300,C/f"example-{n}.webp")
if __name__=="__main__":
    src=sys.argv[1]; C.mkdir(parents=True,exist_ok=True); rng=np.random.default_rng(20261218)
    M=pd.concat([pq.read_table(f,columns=["duration","year","hydrophone"]).to_pandas().assign(file=f.split("/")[-1]).reset_index(names="row") for f in sorted(glob.glob(src+"/data/*.parquet"))]); tot=M.duration.sum(); M=M[M.duration>=L+.1]
    print(f"clips long enough: {len(M)}, {M.duration.sum()/tot:.1%} of the audio")
    ex={(f,r) for _,f,r,_,_ in EXAMPLES}; used=set(ex); R=pd.read_csv(O/"click_runs_all.csv").merge(M[["file","row","duration"]],on=["file","row"]); G={"random":[],"click train":[],"burst pulse":[]}
    for i in rng.choice(len(M),200,replace=False,p=M.duration/M.duration.sum()):
        r=M.iloc[i]
        if len(G["random"])<60 and (r.file,r.row) not in used: used.add((r.file,r.row)); G["random"].append(dict(file=r.file,row=int(r.row),start=round(rng.uniform(0,r.duration-L-.05),3),year=int(r.year),hydrophone=r.hydrophone))
    for g in ("click train","burst pulse"):
        for r in R[(R.group==g)&(R.end-R.start<4)].sample(frac=1,random_state=7).itertuples():
            if len(G[g])<20 and (r.file,r.row) not in used: used.add((r.file,r.row)); lo,hi=max(0,r.end-L),min(r.start,r.duration-L-.05); G[g].append(dict(file=r.file,row=int(r.row),start=round(rng.uniform(lo,max(lo,hi)),3),year=int(r.year),hydrophone=r.hydrophone))
    rows=[]
    for b in range(10):      # every ten clips hold the same mix, so stopping early still gives a usable sample
        k=[("random",x) for x in G["random"][b*6:b*6+6]]+[(g,x) for g in ("click train","burst pulse") for x in G[g][b*2:b*2+2]]; rows+=[dict(group=k[i][0],**k[i][1]) for i in rng.permutation(10)]
    rows=[dict(id=f"c{i+1:03d}",**r) for i,r in enumerate(rows)]; assert len(rows)==100; pd.DataFrame(rows).to_csv(O/"clips_key.csv",index=False)
    with ProcessPoolExecutor(9) as p: n=list(p.map(cut,[(src,r) for r in rows])); list(p.map(example,[(src,e) for e in EXAMPLES]))
    assert min(n)==L*FS,min(n)
    for b in range(10):      # the page loads ten clips at a time: one tall picture and one long WAV
        ids=[q["id"] for q in rows[b*10:b*10+10]]; im=Image.new("RGB",(2400,4000)); w=wave.open(str(C/f"pack{b}.wav"),"wb"); w.setnchannels(1); w.setsampwidth(2); w.setframerate(48000)
        for j,q in enumerate(ids): im.paste(Image.open(C/f"{q}.webp"),(0,400*j)); v=wave.open(str(C/f"{q}.wav")); w.writeframes(v.readframes(v.getnframes()))
        w.close(); im.save(C/f"pack{b}.webp",quality=80)
    print(pd.DataFrame(rows).groupby(["group","year"]).size().unstack(fill_value=0).to_string())
