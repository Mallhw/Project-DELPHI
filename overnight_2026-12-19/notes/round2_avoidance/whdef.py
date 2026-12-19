import numpy as np
def whis(R,thr=9.,mind=.1,gap=.1,step=.005,jump=600):
    "R: 2xT int16 (Hz, contrast x100) -> whistle intervals in s. Ridge frames above thr dB; gaps up to `gap` s bridged; at least mind s; steady fixed tones not excluded"
    h=R[0].astype(float); c=R[1]/100.; ok=c>thr; d=np.flatnonzero(np.diff(np.r_[0,ok.astype(int),0])).reshape(-1,2); o=[]
    d=[x for x in d if x[1]-x[0]>=4]                       # 20 ms minimum piece
    for a,b in d:
        if o and (a-o[-1][1])*step<=gap and abs(h[a]-h[o[-1][1]-1])<2500: o[-1][1]=b
        else: o.append([a,b])
    return np.array([(a*step,b*step) for a,b in o if (b-a)*step>=mind]).reshape(-1,2)
