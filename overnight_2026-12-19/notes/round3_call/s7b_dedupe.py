import sys,os;sys.path.insert(0,os.path.dirname(os.path.abspath(__file__)))
from lib import *
d=pd.read_pickle(H+'/work/census.pkl');d['anchor']=d[['on1','dip','on2','tf']].bfill(axis=1).iloc[:,0]
B=['1V2F','1V2-','-V2F','1-2F','1-2-','1V--','1V-F','-V2-','-V-F','--2F'];c=d[d.form.isin(B)].copy()
c['abs']=c.start+c.on1.fillna(c.dip-.18).fillna(c.on2-.33).fillna(c.tf-.5);c['nparts']=c.form.map(lambda f:sum(x!='-' for x in f));c=c.sort_values(['year','abs']).reset_index(drop=True);c['dup_of']=-1;c['hyds']=c.hyd
for i in range(len(c)):
    if c.dup_of[i]>=0: continue
    for j in range(i+1,len(c)):
        if c.year[j]!=c.year[i] or c['abs'][j]-c['abs'][i]>.15: break
        if (c.file[i],c.row[i])==(c.file[j],c.row[j]) or c.dup_of[j]>=0: continue
        near=abs(c['abs'][j]-c['abs'][i])<.12
        if near and (c.hyd[i]!=c.hyd[j]): c.loc[j if c.nparts[j]<=c.nparts[i] else i,'dup_of']=i if c.nparts[j]<=c.nparts[i] else j
        elif near: # same hydrophone: need the same samples
            s=lambda k:np.nan_to_num(seg(c.file[k],c.row[k],c['abs'][k]-c.start[k]-.05,c['abs'][k]-c.start[k]+.5)) 
            try:
                a,b=s(i),s(j);n=1<<18;x=np.fft.irfft(np.fft.rfft(a,n)*np.conj(np.fft.rfft(b,n)));v=abs(x).max()/np.sqrt((a*a).sum()*(b*b).sum()+1e-12)
            except FileNotFoundError: v=0
            if v>.5: c.loc[j,'dup_of']=i;print('same-hydrophone copy',c.year[i],round(v,3))
print('duplicates',(c.dup_of>=0).sum(),c[c.dup_of>=0].groupby(['year','form']).size().to_dict())
c.to_pickle(H+'/work/allforms.pkl');u=c[c.dup_of<0];u.to_pickle(H+'/work/calls.pkl');print(pd.crosstab(u.form,u.year,margins=True))
