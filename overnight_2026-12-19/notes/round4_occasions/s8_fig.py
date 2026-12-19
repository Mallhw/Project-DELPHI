import os,pandas as pd,matplotlib;matplotlib.use('Agg');import matplotlib.pyplot as plt
H=os.path.dirname(os.path.abspath(__file__));t=pd.read_csv(H+'/by_date.csv');x=range(len(t));b=0*t.n;fig,a=plt.subplots(figsize=(12,4.2))
for k,l,c in (('F','Full form','#1b4f8a'),('P','Both bursts, dip hidden','#7fb0de'),('one','One burst','#e0a03c'),('none','No burst','#b5482f'),('U','Unclear','#c4c4c4')):
    a.bar(x,t[k],bottom=b,label=l,color=c,edgecolor='white',lw=.6);b=b+t[k]
a.set_xticks(list(x));a.set_xticklabels(t.date,rotation=90,fontsize=8);a.set_ylabel('Testable NSW_1 whistles');a.set_title('Full calls were read on 29 of 41 dates with testable whistles',loc='left');a.legend(frameon=False,ncol=3,fontsize=9);a.spines[['top','right']].set_visible(False);plt.tight_layout();plt.savefig(H+'/dates.png',dpi=130)
