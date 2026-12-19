import sys;sys.path.insert(0,sys.argv[1]);from lib import *
from scipy.stats import fisher_exact
# blind ratings #0..#119: S=two separate whistles of clearly different contour; L=look-alike (same contour or a piece of it); U=unclear/fragment
R="LLLSSLLLSLLS SLSUSUSSLSLU SUUUSLSLSLUL USSLLUULLSLS USUSLLLSUULL LSLLLSLLUSUS SUSLUSSLLSSS SSUSLSLSLULU SLSUSSSSUSLS SLSLLLSULLLL".replace(' ','')
assert len(R)==120,len(R)
q=pd.read_csv(sys.argv[1]+'/spec/key.csv',index_col=0);q['rating']=list(R);n=pd.Categorical(load().type).categories;q['A']=n[q.ta];q['B']=n[q.tb];q.to_csv(sys.argv[1]+'/spec/ratings.csv')
t=pd.crosstab(q.cls,q.rating);print(t);print((t.div(t.sum(1),axis=0)).round(2))
for a,b in(('near','control'),('near','same'),):print(a,b,'S vs rest',fisher_exact([[t.S[a],t.sum(1)[a]-t.S[a]],[t.S[b],t.sum(1)[b]-t.S[b]]]),'L vs rest',fisher_exact([[t.L[a],t.sum(1)[a]-t.L[a]],[t.L[b],t.sum(1)[b]-t.L[b]]]))
from scipy.stats import binomtest
for c in t.index:
  for r in'SL':print(c,r,binomtest(int(t[r][c]),int(t.loc[c].sum())).proportion_ci(method='wilson'))
print(q[(q.cls!='same')&(q.rating!='S')][['cls','rating','A','B','gap']].sort_values(['cls','rating','A']).to_string())
