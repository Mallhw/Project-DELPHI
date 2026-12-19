import sys,os;sys.path.insert(0,os.path.dirname(os.path.abspath(__file__)))
from lib import *;import matplotlib;matplotlib.use('Agg');import matplotlib.pyplot as plt
plt.rcParams.update({'font.family':'Helvetica','font.size':8,'axes.linewidth':.6,'axes.edgecolor':'#52514e','text.color':'#0b0b0b','xtick.color':'#52514e','ytick.color':'#52514e','axes.labelcolor':'#0b0b0b'})
p=pd.read_pickle(H+'/work/pairs.pkl');L=p[(p.d1>=.08)&(p.d2>=.08)&(p.gap==1)];IN=L[L.iv.between(290,369.9)];OUT=L[L.iv.between(180,269.9)|L.iv.between(400,590)];M=pd.read_pickle(H+'/work/measured.pkl')
fig=plt.figure(figsize=(7.2,9.8));g=fig.add_gridspec(5,12,height_ratios=[1,1,1.1,1.1,1.25],hspace=.72,wspace=1.1,left=.075,right=.93,top=.955,bottom=.055)
cm='magma';ys=[2019,2020,2021,2023]
for rr,(Q,t) in enumerate(((IN,'onset interval 290–370 ms'),(OUT,'other intervals'))):
    for j,y in enumerate(ys):
        a=fig.add_subplot(g[rr,3*j:3*j+3]);A=[]
        for r in Q[Q.year==y].sort_values('file').itertuples():
            x=seg(r.file,r.row,r.on1-.2,r.on1+1.1)
            if np.isnan(x).mean()>.3: continue
            f,tt,D=spec(x,96000,1024,384);m=f<30000;D=D[m];A.append(np.clip(D-np.median(D,1,keepdims=True),-10,25))
        im=a.imshow(np.mean(A,0),origin='lower',aspect='auto',extent=[-200,1100,0,30],cmap=cm,vmin=0,vmax=8,interpolation='nearest');a.set_title(f'{y} (n = {len(A)} pairs)',fontsize=7.5,pad=3);a.set_xticks([0,330,1000]);a.set_yticks([0,10,20,30]);a.tick_params(length=2,labelsize=7)
        if j==0: a.set_ylabel('Frequency (kHz)')
        else: a.set_yticklabels([])
        if j==0: a.text(-.28,1.2,'ab'[rr],transform=a.transAxes,fontsize=11,fontweight='bold');a.text(-.12,1.22,f'Mean spectrogram of burst pairs, {t} (chosen by bursts only)',transform=a.transAxes,fontsize=8)
        if rr==1: a.set_xlabel('Time from burst 1 (ms)',fontsize=7.5)
    ca=fig.add_axes([.945,a.get_position().y0,.01,a.get_position().height]);cb=fig.colorbar(im,cax=ca);cb.set_label('dB re bin median',fontsize=7);cb.ax.tick_params(labelsize=6.5,length=2);cb.outline.set_linewidth(.4)
for k,i in enumerate([229,324,283,655,682,1810]):
    r=M.loc[i];a=fig.add_subplot(g[2+k//3,4*(k%3):4*(k%3)+4]);f,tt,D=spec(seg(r.file,r.row,r.on1-.2,r.on1+1.1),96000,1024,192);m=f<40000;D=D[m];D=D-np.percentile(D,40);im=a.imshow(D,origin='lower',aspect='auto',extent=[-200,1100,0,40],cmap=cm,vmin=0,vmax=45);a.set_title(f"{r.year}, {r.hyd.replace('channel_','hydrophone ')}, interval {r.iv:.0f} ms",fontsize=7.5,pad=3);a.set_xticks([0,330,1000]);a.set_yticks([0,20,40]);a.tick_params(length=2,labelsize=7)
    if k%3==0: a.set_ylabel('Frequency (kHz)')
    else: a.set_yticklabels([])
    if k>2: a.set_xlabel('Time from burst 1 (ms)',fontsize=7.5)
    if k==0:
        a.text(-.2,1.2,'c',transform=a.transAxes,fontsize=11,fontweight='bold');a.text(-.09,1.21,'Single calls (faint 20 kHz line: steady tone in the recording)',transform=a.transAxes,fontsize=8)
        for x,yy,s in ((70,37,'burst 1'),(225,28.5,'V'),(425,37,'burst 2'),(760,14,'falling')): a.text(x,yy,s,color='w',fontsize=6.5,ha='center',va='center')
    if k==5: ca=fig.add_axes([.945,a.get_position().y0,.01,a.get_position().height]);cb=fig.colorbar(im,cax=ca);cb.set_label('dB re background',fontsize=7);cb.ax.tick_params(labelsize=6.5,length=2);cb.outline.set_linewidth(.4)
z=np.load(H+'/work/peak_80_B.npz');u=np.load(H+'/work/peak_80_A.npz');e=np.arange(50,1501,10);x=e[:-1]+5;a=fig.add_subplot(g[4,:])
a.bar(x,z['h'],width=8.4,color='#2a78d6',lw=0,label='Observed (bursts ≥ 80 ms)');a.fill_between(x,z['nulllo'],z['nullhi'],color='#52514e',alpha=.28,lw=0,label='Jittered ±150 ms, 95% range');a.plot(x,z['nullmean'],color='#0b0b0b',lw=1.1);a.plot(x,u['nullmean'],color='#0b0b0b',lw=1,ls=(0,(3,2)),label='Re-placed at random, mean')
a.set_xlim(50,1500);a.set_ylim(0,125);a.set_xlabel('Burst onset-to-onset interval (ms)');a.set_ylabel('Pairs per 10 ms');a.legend(frameon=False,fontsize=7,loc='upper right',ncol=3);a.spines[['top','right']].set_visible(False);a.set_xticks([50,200,330,500,750,1000,1250,1500]);a.text(-.06,1.06,'d',transform=a.transAxes,fontsize=11,fontweight='bold');a.text(-.025,1.065,'Burst intervals, 114 h, 2019–2024',transform=a.transAxes,fontsize=8)
fig.savefig(H+'/figure_round3_call.png',dpi=300);fig.savefig(H+'/figure_round3_call.pdf');fig.savefig(H+'/work/figprev.png',dpi=130)
