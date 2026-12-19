import sys; sys.path.insert(0,sys.argv[1])
from core import *; import networkx as nx
d=load(); t=d.t.to_numpy(); S=Data(d)
for sd in (11,12):
    R=S.null(t,'rec_runs',nperm=100000,sd=sd); q=bh(R['p'],OFF); print('rec_runs 100k seed',sd,[(SHORT[a],SHORT[b],R['p'][a,b].round(5),q[a,b].round(4)) for a,b in zip(*np.where((q<.1)&OFF))])
for n in ['global','date','recording','bout','rec_runs','bout_runs','rotation','jitter5']:
    R=S.null(t,n,nperm=20000,sd=1); A=(bh(R['p'],OFF)<.05)&OFF; W=np.where(A,R['obs']/np.maximum(R['mean'],.5),0); G=nx.Graph()
    for a,b in zip(*np.where(A)): G.add_edge(a,b,weight=W[a,b]+W[b,a])
    c=nx.community.louvain_communities(G,seed=0); print(n,'links',A.sum(),'density',round(A.sum()/90,3),'types',len(G),'reciprocity',round((A&A.T).sum()/A.sum(),2),'modularity',round(nx.community.modularity(G,c),2),[[SHORT[x] for x in y] for y in c])
