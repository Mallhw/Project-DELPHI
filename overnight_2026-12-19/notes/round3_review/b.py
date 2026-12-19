import json,glob,math
P='/Users/matt/Worker/research/research_notes/OpenWhistle breakthrough methods/pilots_llm/out/'
import pandas as pd
x=pd.read_pickle(P+'b_probs.pkl');print(type(x), x.keys() if hasattr(x,'keys') else '')
