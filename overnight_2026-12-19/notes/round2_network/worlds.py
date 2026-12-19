from core import *
@njit
def draw_iid(g,cum,n):
    out=np.empty(n,np.int64)
    for i in range(n): out[i]=min(np.searchsorted(cum[g[i]],np.random.random(),side='right'),cum.shape[1]-1)
    return out
@njit
def draw_runs(g,seg,P):   # sequential draw from the group's mix, never equal to the previous run in the segment
    m=len(g); r=np.empty(m,np.int64)
    for i in range(m):
        w=P[g[i]].copy()
        if i>0 and seg[i]==seg[i-1]: w[r[i-1]]=0.
        s=w.sum()
        if s<=0: w[:]=P[g[i]]; s=w.sum()     # only one type in this group
        u=np.random.random()*s; c=0.; a=0
        for a in range(len(w)):
            c+=w[a]
            if u<c: break
        r[i]=a
    return r
WORLDS={'G_iid':'One mix for all','D_iid':'Date mix','D_runs':'Date mix + repeats','R_iid':'Recording mix','R_runs':'Recording mix + repeats','B_runs':'Bout mix + repeats','T_rot':'Independent timelines'}
def mix(g,t,k,shrink=0.):
    M=np.zeros((g.max()+1,k)); np.add.at(M,(g,t),1.); ov=M.sum(0)/M.sum(); M=M+shrink*ov; return M/M.sum(1,keepdims=True)
def make(world,S,d,t,k,sd,shrink=0.):
    """returns (Data, labels) with no interaction between types. Times are real except in T_rot."""
    np.random.seed(sd); seed(sd)
    base={'G':'global','D':'date','R':'recording','B':'bout'}.get(world[0])
    if world=='T_rot':
        n=len(t); ns=np.empty(n); ne=np.empty(n); nt=t.copy(); z=np.zeros(n,np.int64)
        retime(0,t,S.s,S.e,S.rb,k,5.,ns,ne,nt,0,z)
        d2=d.copy(); d2['start_s']=ns; d2['end_s']=ne; return Data(d2),nt
    g=S.G[base]
    if world.endswith('iid'): return S,draw_iid(g,np.cumsum(mix(g,t,k,shrink),1),len(t))
    sg=S.bout if base=='bout' else S.rec
    last=runs_of(t,sg); r=draw_runs(g[last],sg[last],mix(g[last],t[last],k,shrink))
    return S,np.repeat(r,np.diff(np.r_[-1,last]))
