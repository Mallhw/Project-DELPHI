import sys;sys.path.insert(0,'.')
from lib import *
k=pd.read_csv('KEY3_do_not_open.csv').merge(pd.read_csv('ratings3.csv'));P=pd.read_csv('pairs_auto.csv')
s=k[k.kind=='syn'].copy();d=pd.read_csv('syn_heldout.csv');s['truth']=d.truth.values[s.id];s['got']=d.got.values[s.id]>=.08
print('rater sens by dB');print(s.groupby('db').agg(rater=('rating',lambda r:(r=='2').sum()),auto=('got','sum'),n=('got','size')))
print('rater by truth',s.groupby(s.truth>=.12).rating.value_counts().unstack());print(s[s.rating!='2'])
r=k[k.kind!='syn'].merge(P,left_on='id',right_on='pid');r['big']=r.ov>.3
print(pd.crosstab([r.kind,r.big,r.same],r.rating));print(r[(r.rating=='2')&r.same].sort_values('ov')[['panel','pid','recording','lag','ov','ta','two_s']].to_string())
k1=pd.read_csv('KEY_do_not_open.csv').merge(pd.read_csv('ratings1.csv'));j=k1[k1.kind!='C'].merge(r,on='pid');print('rated twice',pd.crosstab(j.rating_x,j.rating_y));print(j[(j.rating_x=='2')!=(j.rating_y=='2')][['panel_x','panel_y','kind_x','rating_x','rating_y']])
