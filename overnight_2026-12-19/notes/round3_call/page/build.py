import numpy as np, soundfile as sf, pandas as pd, json, glob, os, sys
from scipy.signal import stft
from PIL import Image
R=sys.argv[1]; W=R+'/page'; d=pd.read_csv(R+'/candidate_calls.csv').set_index('call_id'); out=[]
for k,f in enumerate(sorted(glob.glob(R+'/examples/*.wav'))):
    x,sr=sf.read(f); id=os.path.basename(f)[:-4].split('_')[-1]; r=d.loc[id]
    fr,t,S=stft(x,sr,nperseg=1024,noverlap=1024-128,nfft=2048)
    m=20*np.log10(np.abs(S)+1e-7); m=m[(fr<=30000)]; m=m-np.median(m,axis=1,keepdims=True)
    a=np.clip((m-5)/30,0,1)**.8; a=a[::-1]; dur=len(x)/sr
    im=Image.fromarray((a*255).astype('u1')).resize((1100,440),Image.LANCZOS)
    rgba=Image.merge('LA',(Image.new('L',im.size,0),im)); rgba.save(f'{W}/s{k}.png',optimize=True)
    sf.write(f'{W}/s{k}.wav',x,sr,subtype='PCM_16')
    b=r.burst1_on_s-.3
    out.append(dict(y=int(r.year),d=round(dur,3),b1=[.3,round(r.burst1_off_s-b,3)],v=round(r.v_dip_s-b,3),b2=[round(r.burst2_on_s-b,3),round(r.burst2_off_s-b,3)],gap=int(r.fine_onset_interval_ms)))
json.dump(out,open(W+'/calls.json','w')); print(json.dumps(out))
