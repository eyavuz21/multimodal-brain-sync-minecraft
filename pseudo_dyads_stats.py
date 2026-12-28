"""Tests real dyads against random re-pairings of the same 18 participants into 9 false dyads (no true partners together).
1 channel count: same rule as the time-shift test (alpha .168 per dyad and channel, k = 4 dyads), reference = pseudo-pairs sharing a member
2 mean coherence of the five channels reported in the paper (Hunt, high band)   3 channel-wise mean, FDR over 25 channels
4 channel 20 Hunt minus Follow.   p = (1 + null >= observed) / (1 + n)"""
import sys,numpy as np,pandas as pd
O=sys.argv[1];N=10000;rng=np.random.default_rng(20261228);d=pd.read_csv(O+'/wtc_pseudo_dyads_CBSI_1Hz.csv')
o=pd.read_csv(O+'/wtc_real_CBSI_1Hz.csv');B={'High':'AvgCoherenceHighFreq','Mid':'AvgCoherenceMidFreq','Low':'AvgCoherenceLowFreq'}
r=d[d.Real==1].sort_values(['P1','Channel','TrialType'])[list(B.values())].values;print('real dyads reproduce saved values, max diff',np.abs(r-o.sort_values(['Dyad','Channel','TrialType'])[list(B.values())].values).max())
prs=d[['P1','P2','Real']].drop_duplicates().reset_index(drop=True);ppl=sorted(set(prs.P1)|set(prs.P2));ix={p:i for i,p in enumerate(ppl)};n=len(ppl)
pid=np.full((n,n),-1);
for i,(a,b,_) in enumerate(prs.values): pid[ix[a],ix[b]]=pid[ix[b],ix[a]]=i
R=np.where(prs.Real==1)[0];isR=np.zeros(len(prs),bool);isR[R]=1
M=[]
while len(M)<N:
    q=rng.permutation(n).reshape(9,2);k=pid[q[:,0],q[:,1]]
    if not isR[k].any(): M.append(k)
M=np.array(M);print('pairs',len(prs),'real',len(R),'re-pairings',N)
def arr(tt,c): return d[d.TrialType==tt].pivot(index='Channel',columns=['P1','P2'],values=c)[[tuple(x) for x in prs[['P1','P2']].values]].values  # channel x pair
def pv(nu,ob): return (1+(nu>=ob).sum())/(1+len(nu))
def fdr(p): i=np.argsort(p);q=np.empty(len(p));q[i]=np.minimum.accumulate((p[i]*len(p)/np.arange(1,len(p)+1))[::-1])[::-1];return np.minimum(q,1)
mem=[{ix[a],ix[b]} for a,b in prs[['P1','P2']].values];ref=[np.array([j for j in range(len(prs)) if j!=i and not isR[j] and mem[i]&mem[j]]) for i in range(len(prs))]
V={}
for tt in ('Chase','Follow'):
    for b,c in B.items():
        A=arr(tt,c);V[tt,b]=A
        for al in (.168,):
            H=np.stack([A[:,i]>np.quantile(A[:,ref[i]],1-al,axis=1) for i in range(len(prs))],1)
            nc=(H[:,M].sum(2)>=4).sum(0);hit=H[:,R].sum(1);ch=np.where(hit>=4)[0]+1
            print(f'{tt:6s} {b:4s} alpha {al}: {len(ch)} channels {ch.tolist()} null mean {nc.mean():.2f} p95 {np.percentile(nc,95):.0f} p={pv(nc,len(ch)):.4f}')
        nm=A[:,M].mean(2);ob=A[:,R].mean(1);p=np.array([pv(nm[i],ob[i]) for i in range(25)]);q=fdr(p);s=[(i+1,round(p[i],4),round(q[i],3)) for i in np.argsort(p)[:6]]
        g=pv(nm.mean(0),ob.mean());print(f'    mean over 25 ch real {ob.mean():.4f} pseudo {nm.mean():.4f} p={g:.4f}; best channels (p,q) {s}')
A=V['Chase','High'];s=np.array([1,3,7,20,21])-1;print('FIVE CHANNELS real %.4f pseudo %.4f p=%.4f'%(A[s][:,R].mean(),A[s][:,M].mean(),pv(A[s][:,M].mean((0,2)),A[s][:,R].mean())))
for i in s: nu=A[i][M].mean(1);print('  ch',i+1,'real %.4f pseudo %.4f [%.4f, %.4f] p=%.4f'%(A[i,R].mean(),nu.mean(),*np.quantile(nu,[.025,.975]),pv(nu,A[i,R].mean())))
D=V['Chase','High']-V['Follow','High'];nu=D[19][M].mean(1);print('CH20 HUNT-FOLLOW real %.4f pseudo %.4f [%.4f, %.4f] p=%.4f'%(D[19,R].mean(),nu.mean(),*np.quantile(nu,[.025,.975]),pv(nu,D[19,R].mean())))
nm=D[:,M].mean(2);p=np.array([pv(nm[i],D[i,R].mean()) for i in range(25)]);print('  Hunt-Follow all channels q ch20',round(fdr(p)[19],3))
print('--- sensitivity: 23 long channels only, high band; and dyads above the pseudo mean')
for tt in ('Chase','Follow'):
    A=V[tt,'High'][:23];nu=A[:,M].mean((0,2));print(tt,'real %.4f pseudo %.4f p=%.4f'%(A[:,R].mean(),nu.mean(),pv(nu,A[:,R].mean())),'dyads above pseudo mean',int((A[:,R].mean(0)>nu.mean()).sum()),'of 9')
    for j in range(9):
        k=[x for x in range(9) if x!=j]
    print('  leave-one-dyad-out real means',[round(float(np.delete(A[:,R].mean(0),j).mean()),4) for j in range(9)])
