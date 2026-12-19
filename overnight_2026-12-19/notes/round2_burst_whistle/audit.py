"""Picture audit. Stage 1: contour only, everything before the whistle start blanked, classes mixed and unlabelled.
Stage 2: the same items with the 0.7 s before the start shown."""
from plotu import *
def sheets(Q,tag,getx,per=20,pre=.7):
    "Q: DataFrame cid,s,d; writes stage 1 and 2 sheets"
    for stage in (1,2):
        for k in range(0,len(Q),per):
            f,a=plt.subplots(4,5,figsize=(25,17))
            for ax in a.flat: ax.axis("off")
            for j,(ax,q) in enumerate(zip(a.flat,Q.iloc[k:k+per].itertuples())):
                x,sr=getx(q.cid); t=q.s*.005; p=0.02 if stage==1 else pre; u=max(0,t-p); z=min(len(x)/sr,t+q.d*.005+.25); y=x[int(u*sr):int(z*sr)]; ax.axis("on"); sg(ax,y,sr,u-t,n=512); ax.set_xlim(-p,.95 if stage==1 else z-t)
                ax.set_title(f"{k+j}",fontsize=14)
                if stage==2: ax.axvline(0,color="c",lw=.8,ls=":")
            plt.tight_layout(); plt.savefig(IMG+f"audit_{tag}_s{stage}_{k//per}.png",dpi=42); plt.close()
