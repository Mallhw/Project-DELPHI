"""Posters of OpenWhistle drawn from real whistle shapes -> share/posters/.  python scripts/mapall/posters.py
Needs the cached traces from ~/Worker/projects/openwhistle-explorer (phase 2a and the labelled maps)."""
import os,numpy as np,pandas as pd,matplotlib; matplotlib.use('Agg'); import matplotlib.pyplot as plt
from matplotlib.collections import LineCollection
from multiprocessing import Process
H=os.path.expanduser('~'); E=H+'/Worker/projects/openwhistle-explorer/cache/'; T=os.path.dirname(os.path.abspath(__file__))+'/../../share/posters/'
G=np.load(E+'labelled_contours64.npy'); ft=pd.read_parquet(E+'labelled_contour_features.parquet'); me=pd.read_parquet(E+'labelled_meta.parquet',columns=['label','duration']); mp=pd.read_parquet(E+'labelled_maps.parquet')
BG='#050b18'; COL=dict(SW_Luna='#ffd166',SW_Neo='#4cc9f0',SW_Nikita='#ff70a6',SW_Nana='#80ed99',SW_Yosefa='#c792ff',SW_Dana='#ff9f5a',NSW_1='#f1f5f9',SW_Shy='#9aa7ff')
plt.rcParams.update({'font.family':'sans-serif','font.sans-serif':['Helvetica Neue','Arial'],'text.color':'#f1f5f9'})
ok=ft.ok.values.astype(bool); lab=me.label.values; dur=ft.dur.values
def parts(i,x,y):                                  # break the line where the pitch jumps, so no false vertical strokes
    g=G[i]; cut=np.flatnonzero(np.abs(np.diff(g))>1300)+1; return [np.c_[a,b] for a,b in zip(np.split(x,cut),np.split(y,cut)) if len(a)>2]
def A():
    S=[('SW_Luna','Luna'),('SW_Neo','Neo'),('SW_Nikita','Nikita'),('SW_Yosefa','Yosefa'),('SW_Nana','Nana'),('SW_Dana','Dana')]
    f,ax=plt.subplots(2,3,figsize=(16,9),facecolor=BG); f.subplots_adjust(.035,.085,.975,.79,.07,.2)
    for a,(k,n) in zip(ax.flat,S):
        I=np.flatnonzero(ok&(lab==k)); q=np.median(dur[I]); I=I[(dur[I]>.6*q)&(dur[I]<1.5*q)]; L=[s for i in I for s in parts(i,np.linspace(0,1,64),G[i]/1000)]
        al=np.clip(45/len(I),.018,.16); a.add_collection(LineCollection(L,colors=COL[k],lw=3.2,alpha=al*.35)); a.add_collection(LineCollection(L,colors=COL[k],lw=.8,alpha=min(1,al*1.5))); a.set_xlim(0,1); a.set_ylim(3,21); a.axis('off'); a.text(0,1.0,n,transform=a.transAxes,fontsize=25,weight='bold',color=COL[k],va='bottom'); a.text(1,1.01,f'{len(I):,} whistles',transform=a.transAxes,fontsize=14,color='#a9b6c6',ha='right',va='bottom')
    f.text(.035,.955,'Six dolphin signature whistles',fontsize=40,weight='bold',va='top'); f.text(.975,.943,'Every line traces one real whistle.\nUp is higher pitch, left to right is time.',fontsize=16,va='top',ha='right',color='#c9d3df',linespacing=1.4)
    f.text(.035,.03,'Each is named after a dolphin, but others can copy it. Stretched to the same length; unusually short or long ones left out. Data: OpenWhistle (Mustun et al. 2026), CC BY 4.0',fontsize=12.5,color='#8fa0b3'); f.savefig(T+'six_whistles.png',dpi=150,facecolor=BG)
def B():
    f=plt.figure(figsize=(16,9),facecolor=BG); a=f.add_axes([.27,0,.73,1]); a.axis('off'); P=mp[['contourshape_umap_x','contourshape_umap_y']].values; 
    P=mp[['wav2vec_tsne_x','wav2vec_tsne_y']].values; P=(P-P.min(0))/(P.max(0)-P.min(0))*[150,115]; r=mp.row.values
    for k in COL:
        L=[s for p,i in zip(P,r) if lab[i]==k for s in parts(i,p[0]+np.linspace(-1,1,64)*1.5*dur[i],p[1]+(G[i]/1000-11)*.17)]
        a.add_collection(LineCollection(L,colors=COL[k],lw=2.4,alpha=.10)); a.add_collection(LineCollection(L,colors=COL[k],lw=.75,alpha=.85))
    n=int(sum(lab[i] in COL for i in r)); a.set_xlim(-6,156); a.set_ylim(-5,120); a.set_aspect('equal'); f.text(.035,.9,'A galaxy of\ndolphin\nwhistles',fontsize=43,weight='bold',va='top',linespacing=1.02); f.text(.035,.61,'Every tiny line is a real\nwhistle, drawn in its\nown shape. Neighbors\nsound alike.',fontsize=18,va='top',linespacing=1.4,color='#c9d3df')
    for j,k in enumerate(COL): f.text(.035+.125*(j%2),.36-.05*(j//2),{'NSW_1':'Not a signature'}.get(k,k[3:]),fontsize=18,weight='bold',color=COL[k])
    f.text(.035,.05,f'{n:,} whistles. Names are whistle types,\nnot proof of who whistled. Data: OpenWhistle\n(Mustun et al. 2026), CC BY 4.0',fontsize=11.5,color='#8fa0b3',linespacing=1.5); f.savefig(T+'whistle_galaxy.png',dpi=170,facecolor=BG)
def C():
    X=pd.read_csv(T+'../map/points.csv'); W,Hh=2400,1350
    import json; K=['#39465a','#ff5d6c','#8b6cff','#19d3a2','#3fa0ff','#ff9340']; from scipy.ndimage import gaussian_filter as gf
    im=np.zeros((Hh,W,3)); sc=1290/20200
    for k,c in enumerate(K):
        d=X[X.kind==k]; h=np.histogram2d(Hh/2-d.y*sc,1560+d.x*sc,bins=[np.arange(Hh+1),np.arange(W+1)])[0]; g=gf(h,.8)*3.2+gf(h,5)*5+gf(h,18)*5; im+=g[...,None]*np.array(matplotlib.colors.to_rgb(c))
    im=1-np.exp(-im*1.15); bg=np.array(matplotlib.colors.to_rgb(BG)); im=bg+(1-bg)*im; f=plt.figure(figsize=(16,9),facecolor=BG); a=f.add_axes([0,0,1,1]); a.imshow(im,aspect='auto'); a.axis('off')
    f.text(.035,.9,'161,979 clips of\ndolphin sound',fontsize=46,weight='bold',va='top',linespacing=1.05); f.text(.035,.69,'Neighbors sound alike.',fontsize=20,va='top',color='#c9d3df')
    f.text(.035,.05,'Includes some noise and false alarms. Some groups reflect\nthe year and microphone. Colors are rough groupings.\nData: OpenWhistle (Mustun et al. 2026), CC BY 4.0',fontsize=12,color='#8fa0b3',linespacing=1.5); f.savefig(T+'glowing_map.png',dpi=150,facecolor=BG)
if __name__=='__main__':
    p=[Process(target=t) for t in (A,B,C)]; [x.start() for x in p]; [x.join() for x in p]; print([x.exitcode for x in p])
