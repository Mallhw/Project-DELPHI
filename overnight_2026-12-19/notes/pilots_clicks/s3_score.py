"""Ratings were written by eye (Claude, from the five check images) before the key was opened. R real regular clicks, U unclear, N not."""
import sys,os; sys.path.insert(0,os.path.dirname(os.path.abspath(__file__)))
from common import *
V="RURRNNRNRRUN NRRRRNNNRRRR NRNNNRNNRRNR RNNNRRRNRNNR RRRRNNRNRURR".replace(" ","")
k=pd.read_csv(OUT+"picture_key.csv",index_col=0); k["rating"]=list(V); k.to_csv(OUT+"picture_key_rated.csv")
k["g"]=k.kind.str.replace("decoy.*","decoy",regex=True); print(pd.crosstab(k.g,k.rating))
print("decoys rated R:",k[(k.g=="decoy")&(k.rating=="R")].index.tolist(),"groups rated R/U:",k[(k.g=="group")&(k.rating!="N")].index.tolist(),"detections rated N/U",k[k.g.isin(["burst","train"])&(k.rating!="R")].index.tolist())
x=load(k.cid[36]); print("exact-zero samples in #36 clip",(x==0).mean(), np.abs(x[:60000]).max())
Z=[]
for cid in pd.read_parquet(OUT+"clips.parquet").cid.sample(150,random_state=0):
    x=load(cid); z=np.abs(x[:len(x)//960*960].reshape(-1,960)).max(1); Z.append((z<2e-5).mean())
print("share of sampled clips with >1% near-silent 10ms blocks",(np.array(Z)>.01).mean())
