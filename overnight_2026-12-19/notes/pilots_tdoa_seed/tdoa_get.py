import pandas as pd,json,urllib.request,os,time
d=pd.read_parquet('/Users/matt/Worker/projects/openwhistle-explorer/cache/pretraining_index.parquet')
d=d.reset_index(drop=True)
d['split']=d.shard.str.extract(r'data/(\w+)-')[0]
d=d.sort_values(['split','shard','pos']); d['off']=d.groupby('split').cumcount()
key={(r.shard,r.pos):(r.split,r.off,r.start_time) for r in d.itertuples()}
m=pd.read_pickle('pairs.pkl').sort_values('duration_x',ascending=False).head(24)
os.makedirs('aud',exist_ok=True); n=0
for i,r in enumerate(m.itertuples()):
    for t,(s,p) in {'a':(r.shard_x,r.pos_x),'b':(r.shard_y,r.pos_y)}.items():
        f=f'aud/{i}_{t}.wav'
        if os.path.exists(f): continue
        sp,off,st=key[(s,p)]
        u=f'https://datasets-server.huggingface.co/rows?dataset=dolphinteam%2FOpenWhistle-Pretraining&config=default&split={sp}&offset={off}&length=1'
        for k in range(3):
            try:
                j=json.load(urllib.request.urlopen(u,timeout=60)); row=j['rows'][0]['row']
                assert abs(row['start_time']-st)<.01,(row['start_time'],st)
                a=row['audio'][0]; open(f,'wb').write(urllib.request.urlopen(a['src'],timeout=120).read()); n+=1
                if n==1: print(a['type'],{k:v for k,v in row.items() if k!='audio'})
                break
            except Exception as e: print(i,t,e); time.sleep(4)
print(n,'files')
