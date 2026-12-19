import sys,os; sys.path.insert(0,os.path.dirname(os.path.abspath(__file__)))
import main1 as M; from main1 import *; from cases import sheet
T=pd.read_pickle(O+'clean.pkl'); G=(6,.25,300); g=T[wok(T,G)].copy(); g['good']=True; h=halves(T,G); m=np.quantile(h.d,.99); ms=np.quantile(h.dm,.99)
q=con(g); K=q[(q.dm>4*q.dt+ms)|(q.d>2*5/1.5*q.dt+m)|(q.dm>2*5/1.5*q.dt+ms)]; K=K.sort_values('i'); K.to_pickle(O+'cand.pkl')
K=K.assign(v10=(K.d>VC*K.dt+m)); print(K.round(2).to_string())
sheet([(r.a,r.b,f'clip{r.i}/{r.j} dt{r.dt:.2f} d{r.d:.1f}/{r.dm:.1f} {"V10" if r.v10 else ""}') for r in K.itertuples()],'cand.png')
