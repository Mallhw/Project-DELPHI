"""Claude's blind ratings (made before opening the key): whistle present at the last ~60 ms before the reference time"""
import sys,numpy as np,pandas as pd; D=sys.argv[1]
Y=[1,2,4,5,6,7,15,16,17,18,20,21,23,24,25,37,38,39,40,41,43,44,45,47,48,49,50,52,53,54,55,58,59,60,63,65,66,67,69,73,85,88,90,91,92,95,98,101,105,107,108,109,111,115,116]
P=pd.read_csv(D+"/out/panel_key.csv"); P["w"]=P.index.isin(Y); P.to_csv(D+"/out/panel_rated.csv",index=False); q=P.groupby(["cat","kind"]).w.agg(["sum","size","mean"]); print(q)
sh={"burst":dict(strong=487,mid=212,none=1070),"chance":dict(strong=1115,mid=320,none=2050)}; r=np.random.default_rng(0)
def est(s): 
    e={k:sum(v[c]*s[(c,k)] for c in v)/sum(v.values()) for k,v in sh.items()}; return e["burst"]/e["chance"],e
print("rating-corrected share of onsets with a whistle in progress",est(q["mean"].to_dict()))
b=[est({i:r.beta(a+.5,n-a+.5) for i,(a,n) in zip(q.index,q[["sum","size"]].values)})[0] for _ in range(5000)]; print("ratio interval (rating error only)",np.quantile(b,[.025,.5,.975]).round(2))
