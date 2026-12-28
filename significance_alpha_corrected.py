"""Time-shift test with the alpha thresholds corrected so that P(at least k of 9 dyads pass by chance) = .05
(the earlier script used P(exactly k)). Same nulls and rules otherwise. usage: <Output folder>"""
import sys,numpy as np,pandas as pd
from scipy.stats import binom
from scipy.optimize import brentq
O=sys.argv[1];AL={k:brentq(lambda a:binom.sf(k-1,9,a)-.05,1e-6,.9) for k in (3,4,5)};AL={k:np.floor(v*1000)/1000 for k,v in AL.items()}
print('alpha',AL,'P(at least k)',{k:round(binom.sf(k-1,9,v),4) for k,v in AL.items()})
r=pd.read_csv(O+'/wtc_real_CBSI_1Hz.csv');B={'High':'AvgCoherenceHighFreq','Mid':'AvgCoherenceMidFreq','Low':'AvgCoherenceLowFreq'}
for lab,f in (('null as reported','wtc_null_CBSI_1Hz_1000.csv'),('null with fade fix','Checks 27 Nov 2026/wtc_null_CBSI_1Hz_1000_fadefix.csv')):
    n=pd.read_csv(f'{O}/{f}');print('=====',lab);cells=[]
    for tt in ('Chase','Follow'):
        TT=0;tn=0
        for b,c in B.items():
            A=n[n.TrialType==tt].pivot_table(index=['Dyad','Channel'],columns='Iteration',values=c).sort_index();v=A.values;ch=A.index.get_level_values('Channel').values
            o=r[r.TrialType==tt].set_index(['Dyad','Channel'])[c].reindex(A.index).values;out=[]
            for k in (3,4,5):
                w=np.nanquantile(v,1-AL[k],axis=1);h=pd.Series(o>w).groupby(ch).sum();H=[int(x) for x in h[h>=k].index]
                P=v>w[:,None];cn=sum(((P[ch==q].sum(0))>=k).astype(int) for q in range(1,26))
                out.append(f'k={k}: n={len(H)} {H} null {cn.mean():.2f} p={(cn>=len(H)).mean():.3f}')
                if k==4: TT=TT+cn;tn+=len(H);cells.append(cn.mean())
            print(tt,b,' | '.join(out))
        print(tt,'ALL BANDS',tn,'null %.2f p=%.3f'%(TT.mean(),(TT>=tn).mean()))
    print('mean null per cell %.2f'%np.mean(cells))
