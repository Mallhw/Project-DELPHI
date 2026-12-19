import sys,pandas as pd; R=pd.read_csv(sys.argv[1]+'/fpr_sims.csv'); R['any']=R.bh>0
print(R.groupby(['world','shrink','null']).agg(n=('bh','size'),any=('any','mean'),bh=('bh','mean'),bhmax=('bh','max'),raw=('raw','mean'),strict=('strict','mean'),zmean=('zmean','mean'),zsd=('zsd','mean'),nd=('nd','mean'),dn=('dn','mean'),ny=('ny','mean')).round(3).to_string())
