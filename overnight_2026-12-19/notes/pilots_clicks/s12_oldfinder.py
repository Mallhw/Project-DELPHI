"""How much of the earlier finder's list is the 100 Hz buzz?"""
import sys,os; sys.path.insert(0,os.path.dirname(os.path.abspath(__file__)))
from common import *
z=pd.read_csv(W+"click_runs_all.csv"); z["cid"]=z.file.map(FILES.index)*1000+z.row; z=z[~z.cid.isin(reserved())]; b=buzz(); z["ten"]=(z.gap_ms-10).abs()<.2; z["bz"]=z.cid.isin(b); z["era"]=np.where(z.year<2022,"19-21","23-24")
print(z.groupby(["group","era"])[["ten","bz"]].agg(["sum","mean","size"]).round(3).to_string())
c=pd.read_parquet(OUT+"clips.parquet"); c["bz"]=c.cid.isin(b); print(c.groupby(["year","hyd"]).bz.agg(["sum","size"]))
x=z[z.ten&(z.clicks>40)].sort_values("clicks").cid.iloc[-1]; 
P=pd.read_parquet(OUT+"peaks.parquet"); g=P[P.cid==x].s.sort_values().diff()/96; g=g[g.between(9.8,10.2)]; print("example clip gap mean/sd ms",g.mean(),g.std(),len(g))
