from plotu import *; from v0_nsw1 import get
R=pd.read_parquet("out/lab_scores.parquet"); H=R[(R.split!="train")&(R.snr>8)&(R.NSW_1_c<.04)]; r=np.random.default_rng(3); I=[]
for t,n in (("NSW_1",8),("SW_Luna",16),("SW_Neo",16),("SW_Dana",8)): q=H[H.label==t]; I+=list(q.index[r.permutation(len(q))[:n]])
C=get(set(I)); f,a=plt.subplots(6,8,figsize=(26,18))
for ax,i in zip(a.flat,I): q=R.loc[i]; sg(ax,*C[i]); ax.axvspan(q.NSW_1_s*.005,(q.NSW_1_s+q.NSW_1_d)*.005,ymin=0,ymax=.06,color="c"); ax.set_title(f"{q.label}{q['sub']} c={q.NSW_1_c:.3f} on={q.NSW_1_on:.1f}",fontsize=9)
plt.tight_layout(); plt.savefig("img/v1.png",dpi=50)
