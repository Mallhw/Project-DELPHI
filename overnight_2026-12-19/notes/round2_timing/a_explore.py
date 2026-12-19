import sys;sys.path.insert(0,sys.argv[1])
from lib import *
d=load();names=pd.Categorical(d.type).categories
rows=[]
for r,g in d.groupby('recording'):
    S,E,T=events(g.start_s.values,g.end_s.values,g.t.values)
    for i in range(len(S)-1): rows.append((r,g.date.iloc[0],S[i],E[i],T[i],S[i+1],E[i+1],T[i+1]))
p=pd.DataFrame(rows,columns='rec date s1 e1 t1 s2 e2 t2'.split());p['gap']=p.s2-p.e1;p['ioi']=p.s2-p.s1
b=[-5,-1,-.5,-.25,0,.25,.5,.75,1,1.25,1.5,2,3,4,5,10]
c=p[p.t1!=p.t2];s=p[p.t1==p.t2]
print(len(p),len(c));print(pd.DataFrame({'lo':b[:-1],'cross':np.histogram(c.gap,b)[0],'same':np.histogram(s.gap,b)[0]}).to_string())
b=np.r_[0,np.arange(.4,3.1,.2)];print(pd.DataFrame({'ioi':b[:-1].round(2),'cross':np.histogram(c.ioi,b)[0],'same':np.histogram(s.ioi,b)[0]}).to_string())
w=c[(c.gap>=.5)&(c.gap<1)];print(len(w),w.rec.nunique(),w.date.nunique());print(w.rec.value_counts().head(8))
print(pd.crosstab(names[w.t1],names[w.t2]))
w=c[(c.gap>=2)&(c.gap<4)];print(pd.crosstab(names[w.t1],names[w.t2]))
p.to_pickle(sys.argv[1]+'/pairs.pkl')
