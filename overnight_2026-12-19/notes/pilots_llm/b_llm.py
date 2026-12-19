"""Qwen 27B (local llama.cpp) as a next-symbol predictor. One-token steps with the prompt cache; resumable per (condition, recording)."""
import sys,json,time,random,requests
from lib import *
U='http://127.0.0.1:8080/completion'; j,T=labelled(); K=len(T); f=folds(j); y=j.y.to_numpy(); rec=j.recording.to_numpy(); ysh=shuffle_within(y,rec,101)
LET='ABCDEFGHJKLMNPQRSTUVWXYZ'
def mapping(seed): return random.Random(seed).sample(LET,K)
def step(s):
    for a in range(6):
        try:
            r=requests.post(U,json=dict(prompt=s,n_predict=1,n_probs=80,temperature=0,cache_prompt=True),timeout=600).json(); return {t['token']:t['logprob'] for t in r['completion_probabilities'][0]['top_logprobs']}
        except Exception as e: print('retry',e,flush=True); time.sleep(10*(a+1))
    raise SystemExit('server failed')
def main(name,seed,primed,shuf):
    sy=mapping(seed); yy=ysh if shuf else y; fn=f'{OUT}/b_{name}.jsonl'; done=set()
    if os.path.exists(fn): done={json.loads(l)['rec'] for l in open(fn)}
    line=lambda q:''.join(' '+sy[int(v)] for v in q)
    g=open(fn,'a'); t0=time.time(); n=0
    for k in range(NF):
        tr=(f!=k)&(f!=(k+1)%NF); rs=[r for r in dict.fromkeys(rec[tr])]; random.Random(7).shuffle(rs)
        base='Symbols:'+line(range(K))+'\n'+(''.join(line(yy[rec==r])+'\n' for r in rs) if primed else '')
        for r in dict.fromkeys(rec[f==k]):
            q=yy[rec==r]
            if r in done or len(q)<2: continue
            s=base+line(q[:1]); P=[]
            for i in range(1,len(q)):
                d=step(s); P.append([round(d.get(' '+c,-99.),4) for c in sy]); s+=line(q[i:i+1]); n+=1
            g.write(json.dumps(dict(rec=r,lp=P))+'\n'); g.flush()
        print(name,'fold',k,n,'items',round(time.time()-t0),'s',flush=True)
if __name__=='__main__':
    C=dict(primed_m1=(1,1,0),primed_shuf_m1=(1,1,1),primed_m2=(2,1,0),zero_m1=(1,0,0),zero_shuf_m1=(1,0,1))
    print(mapping(1),mapping(2))
    for n in sys.argv[1:] or C: main(n,*C[n])
