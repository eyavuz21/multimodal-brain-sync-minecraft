"""Pseudo-dyad control (reviewer 1, point 18). Wavelet coherence for every pair of participants who did NOT play together
(18 participants -> 144 pseudo-pairs). The k-th Hunt (or Follow) trial of one person is aligned by onset with the k-th trial of
the same type of the other person (whole recordings shifted, so there are no epoch edges); coherence is averaged over the
time both trials lasted. Real dyads go through the same function (shift = 0) and must reproduce wtc_real_CBSI_1Hz.csv.
usage: pseudo_dyads_wtc.py <Analysis Data folder> <output folder> <processes>"""
import sys,os
os.environ['OMP_NUM_THREADS']='1'
import numpy as np,scipy.io as sio,pandas as pd,multiprocessing as mp
from itertools import combinations
from scipy.signal import resample_poly
sys.path.insert(0,os.path.dirname(os.path.abspath(__file__)))
from wtc_python import wcoherence
G,OUT,NP=sys.argv[1],sys.argv[2],int(sys.argv[3]); glm=G+'/GLM Data'
pairs=pd.read_csv(G+'/Wavelet Coherence/pairTable.csv')
real=[(r.Member1,r.Member2) for _,r in pairs.iterrows()]; P=[p for r in real for p in r]
def trials(p):
    o=sio.loadmat(f'{glm}/{p}/Logs/Onsets/{p}U_onsets.mat',squeeze_me=True,struct_as_record=False)
    return {k:np.unique(np.c_[np.atleast_1d(o['onsets'][i]).ravel(),np.atleast_1d(o['durations'][i]).ravel()],axis=0) for i,k in enumerate(['Follow','Chase'])}
def load(p):
    D=sio.loadmat(f'{glm}/{p}/Processed Data/preprocessed.mat',squeeze_me=True,struct_as_record=False,variable_names=['Data'])['Data']
    return resample_poly(D.HbOCBSI,1,25,axis=0)
X={p:load(p) for p in P}; T={p:trials(p) for p in P}
def job(a):
    p,q,isreal=a; out=[]
    for ch in range(25):
        x,y=X[p][:,ch],X[q][:,ch]; cache={}
        for tt in ('Follow','Chase'):
            r=[]; f=None
            for (o1,d1),(o2,d2) in zip(T[p][tt],T[q][tt]):
                s1,s2=int(round(o1)),int(round(o2)); L=min(int(round(o1+d1))-s1,int(round(o2+d2))-s2)+1
                k=s2-s1; i0=max(0,-k); n=min(len(x)-i0,len(y)-i0-k)          # x[i0:i0+n] lines up with y[i0+k:i0+k+n]
                if k not in cache: cache[k]=wcoherence(x[i0:i0+n].copy(),y[i0+k:i0+k+n].copy(),fs=1.0)
                w,f_=cache[k]; s=s1-i0; e=min(s+L,w.shape[1])
                if e>s: r.append([w[(f_>=lo)&((f_<hi) if hi<.2 else (f_<=hi)),s:e].mean(1).mean() for lo,hi in ((.02,.03),(.03,.1),(.1,.2))])
            out.append((p,q,isreal,ch+1,tt,len(r),*np.mean(r,0)))
    return out
if __name__=='__main__':
    jobs=[(p,q,1) for p,q in real]+[(p,q,0) for p,q in combinations(P,2) if (p,q) not in real]
    with mp.get_context('fork').Pool(NP) as pool: res=[r for x in pool.imap(job,jobs) for r in x]
    d=pd.DataFrame(res,columns=['P1','P2','Real','Channel','TrialType','NTrials','AvgCoherenceLowFreq','AvgCoherenceMidFreq','AvgCoherenceHighFreq'])
    d.to_csv(OUT+'/wtc_pseudo_dyads_CBSI_1Hz.csv',index=False); print(len(jobs),'pairs',d.shape)
