"""Burst test on unlabelled audio with each whistle's first 0.15 s hidden, so the classifier cannot be reacting to the burst."""

from common import *;from unlabelled_tests_lib import lead
import torch
from train_classifier import CLASSES,DEV,Net,OUT,predict
e=pd.read_parquet(OUT/"events_all.parquet");w=e[(e.kind=="whistle")&(e.a>.35)].copy()
nets=[]
for k in range(5):
    n=Net(len(CLASSES)).to(DEV);n.load_state_dict(torch.load(OUT/f"net{k}.pt",map_location=DEV));nets.append(n.eval())
res=[]
for f,q in w.groupby("file"):
    A=np.load(OUT/f"events/{f}.npy",mmap_mode="r")[q.pic.astype(int).to_numpy()].astype("f4")/255
    ink=A.sum(1)>0;first=ink.argmax(1)            # first non-empty column
    for i,s in enumerate(first):A[i,:,s:s+15]=0   # blank the first 15 frames: nothing a burst could leave behind survives
    P=np.mean([predict(n,A) for n in nets],0);q=q.copy();q["t2"]=np.array(CLASSES)[P.argmax(1)];q["c2"]=P.max(1);res.append(q)
w=pd.concat(res);rng=np.random.default_rng(0);w["sure2"]=w.c2>=.8
for n,yy in (("2019-20",(2019,2020)),("2021",(2021,)),("2023-24",(2023,2024))):
    for t in ("NSW_1","SW_Luna","SW_Neo","SW_Nikita"):
        q=w[w.year.isin(yy)&w.sure2&(w.t2==t)]
        if len(q)>=10:print(n,t,len(q),"real",lead(e,q).mean().round(3),"random",np.mean([lead(e,q,rng).mean() for _ in range(5)]).round(3))
w[["file","seg","a","t2","c2"]].to_parquet(OUT/"events_start_blanked.parquet")
