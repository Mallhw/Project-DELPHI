"""Oltremare labels -> tidy table, then primary test (file-wise shift 60-240 s; interval permutation) and sensitivities."""
import glob,os,re,sys,numpy as np,pandas as pd,datetime as dt
D=sys.argv[1]; L="/Users/matt/Worker/data/oltremare_labels/x/Vocalization_Labels/"
fix={"w":"W","W'":"W","WW":"MW","W+NOISE":"W","RUMORE CON FISCHIO":"W","PbS":"BPS","PSB":"BPS","ct":"ECT","CR":"ECT","NOIS":"NOISE","M":"MW"}
o=[]; raw=[]
for i,f in enumerate(sorted(glob.glob(L+"*.txt"))):
    b=os.path.basename(f)[:-4]; T=dt.datetime.strptime(b[:15],"%Y%m%d_%H%M%S")
    for l in open(f,errors="replace"):
        p=l.rstrip("\n").split("\t")
        if len(p)<3: continue
        k=fix.get(p[2].strip(),p[2].strip()); o.append((b,T,float(p[0]),float(p[1]),k)); raw.append(p[2].strip())
A=pd.DataFrame(o,columns="file T t0 t1 k".split()); A.to_csv(D+"/out/olt_labels.csv",index=False)
fs=sorted(os.path.basename(f)[:-4] for f in glob.glob(L+"*.txt")); print("files",len(fs),"labels",len(A)); print(A.k.value_counts().to_dict())
A["len"]=A.t1-A.t0; print(A.groupby("k").len.describe().round(2)); print("max t1",A.groupby("file").t1.max().max(),"neg len",(A.len<=0).sum())
st=[dt.datetime.strptime(f[:15],"%Y%m%d_%H%M%S") for f in fs]; g=np.diff([s.timestamp() for s in st]); print("file step s",pd.Series(g).describe().to_dict())
# overlap structure among all labels
import itertools
K=["W","MW","ECT","BPS","FB","NOISE"]; M=pd.DataFrame(0,index=K,columns=K)
for f,d in A.groupby("file"):
    v=d[["t0","t1"]].values;k=d.k.values
    for i,j in itertools.permutations(range(len(d)),2):
        if k[i] in K and k[j] in K and v[j,0]<=v[i,0]<v[j,1]: M.loc[k[i],k[j]]+=1
print("row label STARTS inside column label"); print(M)
