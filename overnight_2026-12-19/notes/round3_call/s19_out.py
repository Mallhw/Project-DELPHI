import sys,os;sys.path.insert(0,os.path.dirname(os.path.abspath(__file__)))
from lib import *;import soundfile as sf;from scipy.signal import butter,sosfiltfilt
c=pd.read_pickle(H+'/work/calls.pkl');dup=pd.read_pickle(H+'/work/allforms.pkl');dup=dup[dup.dup_of>=0];M=pd.read_pickle(H+'/work/measured.pkl')
K={'1V2F':'A_all_four','1V2-':'B_three','-V2F':'B_three','1-2F':'B_three','1V-F':'B_three','-V-F':'C_two_near_chance','-V2-':'C_two_near_chance','1V--':'C_two_near_chance','--2F':'C_two_near_chance','1-2-':'C_two_near_chance'}
nul={'1V2F':9.6,'1V2-':43.4,'-V2F':9.4,'1-2F':127.6,'1V-F':5.2,'-V-F':157.2,'-V2-':48.6,'1V--':38.6,'--2F':478.2,'1-2-':788.0};raw=pd.read_pickle(H+'/work/census.pkl').form.value_counts()
L=[]
for i,r in c.iterrows():
    o=dup[dup.dup_of==i];m=M.loc[i] if i in M.index else None;n=lambda x,k=4:None if pd.isna(x) else round(float(x),k)
    L.append(dict(call_id=f'C{i:05d}',tier=K[r.form],parts_present=r.form,file=r.file+'.parquet',row=r.row,year=r.year,hydrophone=r.hyd,other_hydrophone_copy=';'.join(f'{a}:{b}:{h}' for a,b,h in zip(o.file,o.row,o.hyd)),clip_start_in_recording_s=n(r.start,2),burst1_on_s=n(r.on1),burst1_off_s=n(r.off1),v_dip_s=n(r.dip),burst2_on_s=n(r.on2),burst2_off_s=n(r.off2),fall_start_s=n(r.tf),burst1_level_db=n(r.lev1,1),burst2_level_db=n(r.lev2,1),v_score=n(r.vs,3),fall_score=n(r.fs,2),score=round(sum([0 if pd.isna(r.lev1) else min(r.lev1/20,1),0 if pd.isna(r.lev2) else min(r.lev2/20,1),0 if pd.isna(r.vs) else min(r.vs/.4,1),0 if pd.isna(r.fs) else min(r.fs/15,1)])/4,3),fine_burst1_ms=None if m is None else m.d1,fine_onset_interval_ms=None if m is None else m.iv,fine_burst2_ms=None if m is None else m.d2,form_expected_by_chance_share=round(min(1,nul[r.form]/raw[r.form]),2),split='discovery' if r.half==0 else 'held_out'))
L=pd.DataFrame(L).sort_values(['tier','score'],ascending=[True,False]);L.to_csv(H+'/candidate_calls.csv',index=False);print(L.tier.value_counts())
os.makedirs(H+'/examples',exist_ok=True)
for n,i in enumerate([229,162,324,283,308,985,655,682,1544,1810],1):
    r=M.loc[i];x=np.nan_to_num(seg(r.file,r.row,r.on1-.3,r.on1+1.25));x=x[:int(96000*1.55)]
    sf.write(H+f'/examples/{n:02d}_{r.year}_{r.hyd}_C{i:05d}.wav',(x/np.abs(x).max()*.8).astype('f4'),96000,subtype='PCM_16')
