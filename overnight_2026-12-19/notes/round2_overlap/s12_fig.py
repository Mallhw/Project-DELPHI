import sys;sys.argv=['x','1'];from syn import *
import matplotlib;matplotlib.use('Agg');import matplotlib.pyplot as plt
from scipy.stats import fisher_exact
print('fisher S300 0/100 vs D300 5/38',fisher_exact([[0,100],[5,33]])[1])
def W(k,n): 
    z=1.96;p=k/n;c=(p+z*z/2/n)/(1+z*z/n);h=z*np.sqrt(p*(1-p)/n+z*z/4/n/n)/(1+z*z/n);return f'{k}/{n} {p:.3f} [{c-h:.3f},{c+h:.3f}]'
for a in [(0,100),(9,460),(0,121),(48,100),(52,100),(5,38),(6,60),(4,40),(0,30),(49,60),(43,48),(6,12),(11,19),(9,41),(24,400),(21,60)]: print(W(*a))
P=pd.read_csv('pairs_auto.csv').astype({'k':int,'nov':int});P['pid']=P.index
K=pd.read_csv('KEY_do_not_open.csv').set_index('panel')
def ok(n): return K.kind[n],int(K.pid[n])
for n in(5,12,16,17,18,20,22,30,44,53,55,65,70,79,96,119,125,135,145,186,209): print(n,ok(n),end='; ')
h=pd.read_csv('syn_heldout.csv');h=h[(h.kind=='same')&(h.db==-5)&(h.truth>.3)&(h.got>.2)];h=h[h.i.map(w.type)=='SW_Luna']
def draw(a,x,bars,ti,tr=True,s=None):
    f,t,S=spec(x);S=S-np.median(S,1,keepdims=True)
    a.imshow(S,origin='lower',aspect='auto',extent=[0,t[-1],f[0]/1e3,f[-1]/1e3],cmap='gray_r',vmin=2,vmax=32)
    for q,(u,v,l) in enumerate(bars): c=['#2a78d6','#eb6834'][q];a.plot([u,v],[3.9-.9*q]*2,lw=5,c=c,solid_capstyle='butt')
    a.set_ylim(2.2,21);a.set_title(ti,fontsize=10,loc='left');a.set_xlabel('seconds',fontsize=8);a.set_ylabel('kHz',fontsize=8);a.tick_params(labelsize=8)
if __name__=='__main__':
    F,ax=plt.subplots(3,3,figsize=(16,12));ax=ax.flat
    ex=[(ok(N1)[1],t) for N1,t in EX] if 'EX' in globals() else []
    sel=[(5,'A. Two labels, one continuing loop series'),(22,'B. Two labels, repeated whistles in a row'),(12,'C. Two labels on one whistle'),(18,'D. Two labels, next whistle starts after the first ends'),(70,'E. Two labels, one loop series')]
    sel=[s for s in sel]
    i=0
    for n,ti in sel+[('p497','F. Same label: only candidate for two similar whistles'),('p509','G. Same label, but second track is a different whistle'),(209,'H. Different labels, two whistles at once')]:
        p=int(n[1:]) if isinstance(n,str) else ok(n)[1];
        if not isinstance(n,str) and ok(n)[0]=='C': print('CONTROL',n);continue
        r=P.loc[p];x=stitch(r);draw(ax[i],x,[(0,w.n[r.i]/SR,r.ta),(r.k/SR,r.k/SR+w.n[r.j]/SR,r.tb)],f'{ti}\n{r.ta} / {r.tb}');i+=1
    r=h.iloc[0];x=clip(r.i);y=clip(r.j);_,lx=lead(x);_,ly=lead(y);k=int(r.lag*SR)
    draw(ax[8],mix(x,y,k,10**((r.db+lx-ly)/20)),[(0,len(x)/SR,''),(r.lag,r.lag+len(y)/SR,'')],'I. Synthetic: two real Luna whistles mixed\nsecond 5 dB quieter')
    plt.tight_layout();plt.savefig('overlap_examples.png',dpi=90)
