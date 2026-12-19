import pandas as pd,glob,os
O=os.path.dirname(os.path.abspath(__file__))+'/cache/'
I=set(pd.read_parquet(O+'index.parquet').segment)
c='segment seg_start t0 t1 det_conf p_NSW_1 p_SW_Luna p_SW_Nana p_SW_Neo p_SW_Nikita p_SW_Yosefa'.split()
o=[]
for f in sorted(glob.glob('/Users/matt/Worker/data/delphi-labels/*.parquet')):
    x=pd.read_parquet(f,columns=c); o.append(x[x.segment.isin(I)])
x=pd.concat(o); x.to_parquet(O+'labels.parquet'); print(len(x),x.segment.nunique()); print((x.t1-x.t0).describe()); print(x.head())
