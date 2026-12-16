"""Are sub-types partly where a looping whistle was cut? Compares sub-type with position inside a cut-up whistle."""
from common import *
from scipy.stats import chi2_contingency
rng=np.random.default_rng(0);w=whistles()
w["after"]=w.gap;w["before_next"]=w.gap.shift(-1)
same_prev=(w.type==w.type.shift())&(w.gap<.1);same_next=same_prev.shift(-1,fill_value=False)
w["pos"]=np.select([same_prev&same_next,same_prev,same_next],["mid","last","first"],"alone")
print(w.groupby("type").pos.value_counts(normalize=True).unstack().round(2).to_string())
for t in ["SW_Luna","SW_Neo","SW_Nikita","SW_Nana","NSW_1"]:
    d=w[w.type==t];k=d.subtype.value_counts();d=d[d.subtype.isin(k[k>=40].index)]
    T=pd.crosstab(d["subtype"],d.pos);x=chi2_contingency(T);V=np.sqrt(x[0]/(T.values.sum()*(min(T.shape)-1)))
    print("\n",t,"cramersV",V.round(2),"p",x[1]);print(T.div(T.sum(1),axis=0).round(2).assign(n=T.sum(1),dur=d.groupby("subtype").duration_s.median()).to_string())
