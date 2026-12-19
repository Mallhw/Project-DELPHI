"""ADDED: is the transfer gain about order? Fine-tune a GPT pretrained on the SAME 114 h with whistle order shuffled inside each segment, same recipe as c4 (whole recordings)."""
import pickle
from lib import *
R=pickle.load(open(OUT+'/c4_transfer.pkl','rb')); J=R['meta']; y=J.tok64.to_numpy(); f=J.fold.to_numpy(); rec=J.recording.to_numpy(); n=R[('recording','n')]; S=[]
for s in (0,1):
    P=np.zeros((len(y),64))
    for k in range(NF):
        te=f==k; va=f==(k+1)%NF; Wt,Wv,We=[Windows(seqs(y[m],rec[m]),64,32) for m in (~te&~va,va,te)]; best=None
        for lr in (1e-4,4e-4):
            z=torch.load(f'{OUT}/net_shuf64_s{s}.pt',weights_only=False); net=TF(64,ctx=32,**z['cfg']); net.load_state_dict(z['sd']); v=train(net,Wt,Wv,epochs=20,seed=s,lr=lr,pat=5)[0]
            if best is None or v<best[0]: best=(v,predict(net,We))
        P[te]=best[1]
    S.append(bits(P,y)); print(s,S[-1][n>0].mean(),flush=True)
b=np.mean(S,0); m=n>0
for p in ['tf scratch','tf all fine-tuned','tf 2124 fine-tuned']:
    q=np.mean([bits(R[('recording',f'{p}_s{s}')],y) for s in (0,1)],0); print('order-shuffled pretraining minus',p,np.round(boot((b-q)[m],rec[m]),3))
print('QUEUE2 done')
