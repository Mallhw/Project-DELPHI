# Fine-tune AST (AudioSet init) on the OpenWhistle balanced benchmark with 'slowed' input: 44.1 kHz samples read as 16 kHz,
# so whistles (5-20 kHz) land inside AST's 0-8 kHz range. ~1 h on an M5 Pro GPU (MPS). Usage: python scripts/finetune_ast.py [out_dir]
import glob, io, math, json, time, numpy as np, pandas as pd, pyarrow.parquet as pq, soundfile as sf, torch, torchaudio
from transformers import ASTFeatureExtractor, ASTForAudioClassification
from sklearn.metrics import f1_score, accuracy_score, confusion_matrix
torch.manual_seed(0); np.random.seed(0)
import sys
from pathlib import Path
ROOT=Path(__file__).resolve().parents[1]
B=str(ROOT/'data/openwhistle/classification/balanced'); OUT=sys.argv[1] if len(sys.argv)>1 else str(ROOT/'data/models/ast_balanced_slowed')
name='MIT/ast-finetuned-audioset-10-10-0.4593'; dev='mps' if torch.backends.mps.is_available() else ('cuda' if torch.cuda.is_available() else 'cpu')
NAMES=['NSW_1','SW_Luna','SW_Nana','SW_Neo','SW_Nikita','SW_Yosefa']
fe=ASTFeatureExtractor.from_pretrained(name)
X={}; Y={}
for s in ['train','validation','test']:
    rows=[r for f in sorted(glob.glob(f'{B}/{s}-*.parquet')) for r in pq.read_table(f,columns=['label','audio']).to_pylist()]
    waves=[]
    for r in rows:
        y,sr=sf.read(io.BytesIO(r['audio']['bytes'])); waves.append((y if y.ndim==1 else y.mean(1)).astype(np.float32))
    X[s]=torch.cat([fe(waves[i:i+64],sampling_rate=16000,return_tensors='pt').input_values for i in range(0,len(waves),64)]).half()
    Y[s]=torch.tensor([r['label'] for r in rows]); print(s,X[s].shape,flush=True)
m=ASTForAudioClassification.from_pretrained(name,num_labels=6,ignore_mismatched_sizes=True,
    id2label=dict(enumerate(NAMES)),label2id={n:i for i,n in enumerate(NAMES)}).to(dev)
fm=torchaudio.transforms.FrequencyMasking(24); tm=torchaudio.transforms.TimeMasking(96)
EP,BS,LR=10,12,2e-5; steps=EP*math.ceil(len(Y['train'])/BS); warm=steps//EP
opt=torch.optim.AdamW(m.parameters(),lr=LR,weight_decay=0.01)
sch=torch.optim.lr_scheduler.LambdaLR(opt,lambda k: k/warm if k<warm else 0.5*(1+math.cos(math.pi*(k-warm)/(steps-warm))))
def evaluate(s):
    m.eval(); P=[]
    with torch.no_grad():
        for i in range(0,len(Y[s]),32): P.append(m(input_values=X[s][i:i+32].float().to(dev)).logits.argmax(-1).cpu())
    p=torch.cat(P).numpy(); return f1_score(Y[s],p,average='macro'),accuracy_score(Y[s],p),p
best=-1; log=[]
for ep in range(EP):
    m.train(); perm=torch.randperm(len(Y['train'])); t0=time.time(); L=0
    for i in range(0,len(perm),BS):
        idx=perm[i:i+BS]; x=X['train'][idx].float()
        x=torch.roll(x,shifts=int(np.random.randint(-100,100)),dims=1)           # time shift
        x=tm(fm(x.transpose(1,2))).transpose(1,2)                                # SpecAugment (freq x time)
        loss=m(input_values=x.to(dev),labels=Y['train'][idx].to(dev)).loss
        opt.zero_grad(); loss.backward(); opt.step(); sch.step(); L+=loss.item()*len(idx)
    f,a,_=evaluate('validation'); log.append(dict(epoch=ep+1,train_loss=L/len(perm),val_f1=f,val_acc=a,min=(time.time()-t0)/60))
    print(log[-1],flush=True)
    if f>best: best=f; m.save_pretrained(OUT); fe.save_pretrained(OUT)
m=ASTForAudioClassification.from_pretrained(OUT).to(dev)
f,a,p=evaluate('test'); cm=confusion_matrix(Y['test'],p)
res=dict(test_macro_f1=f,test_acc=a,best_val_f1=best,confusion=cm.tolist(),classes=NAMES,log=log)
json.dump(res,open(f'{OUT}/results.json','w'),indent=1); print('TEST macro-F1 %.3f acc %.3f'%(f,a)); print(cm)
