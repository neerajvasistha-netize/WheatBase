import numpy as np, json, math
from scipy.stats import chi2 as chi2d

def counts(a,b):
    a=np.asarray(a);b=np.asarray(b);ok=(a>=0)&(b>=0);a=a[ok];b=b[ok]
    return np.array([np.sum((a==0)&(b==0)),np.sum((a==0)&(b==1)),np.sum((a==1)&(b==0)),np.sum((a==1)&(b==1))],float)

def stats(n, grid="page"):
    n00,n01,n10,n11=n;N=n.sum()
    if N<10: return None
    pA=(n00+n01)/N;pB=(n00+n10)/N;qA=1-pA;qB=1-pB
    den=pA*qA*pB*qB
    if den<=1e-12: return None
    D=n00/N-pA*pB
    r2=min(1,D*D/den)
    sg=1 if D>=0 else -1
    dmax=min(pA*qB,qA*pB) if sg>0 else min(pA*pB,qA*qB)
    dp=min(1,abs(D)/dmax)
    e=np.array([pA*pB,pA*qB,qA*pB,qA*qB])
    lod=sum(n[t]*math.log10(n[t]/N/e[t]) for t in range(4) if n[t]>0); lod=max(lod,0)
    chi2=N*r2; p=chi2d.sf(chi2,1) if chi2>0 else 1.0
    # likelihood surface over D'=0..1
    L=np.zeros(101)
    for k in range(101):
        d=sg*dmax*k/100
        pp=np.array([e[0]+d,e[1]-d,e[2]-d,e[3]+d])
        if grid=="hv" and k==100: pp=np.maximum(pp,1e-10)
        ll=0.0
        for t in range(4):
            if n[t]>0:
                if pp[t]<=1e-12: ll=-np.inf;break
                ll+=n[t]*math.log(pp[t])
        L[k]=ll
    L=np.exp(L-L.max());tot=L.sum()
    if grid=="page":
        c=np.cumsum(L);lo=0;hi=1.0;gotlo=False
        for k in range(101):
            if (not gotlo) and c[k]>=0.05*tot: lo=k/100;gotlo=True
            if c[k]>=0.95*tot: hi=k/100;break
    else:  # Haploview / PLINK 1.07 convention
        s=0;low_i=0
        for i in range(101):
            s+=L[i]
            if s>0.05*tot and s-L[i]<0.05*tot: low_i=i-1;break
        s=0;high_i=0
        for i in range(100,-1,-1):
            s+=L[i]
            if s>0.05*tot and s-L[i]<0.05*tot: high_i=i+1;break
        if high_i>100: high_i=100
        lo=low_i/100;hi=high_i/100
    return dict(N=N,D=D,r2=r2,dp=dp,lod=lod,chi2=chi2,p=p,lo=lo,hi=hi)
