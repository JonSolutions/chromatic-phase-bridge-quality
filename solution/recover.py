#!/usr/bin/env python3
"""General MAP solver for correlated, integer-ambiguous observing runs."""
import json, math, sys
from pathlib import Path
import numpy as np

def basis(t, f, backend, g, step, knots, reference):
    x=(t-120.)/120.; inv=(reference/f)**2
    dm=[]
    for j,k in enumerate(knots):
        if j==0: q=np.clip((knots[1]-t)/(knots[1]-knots[0]),0.,1.)
        elif j==len(knots)-1: q=np.clip((t-knots[-2])/(knots[-1]-knots[-2]),0.,1.)
        else: q=min(np.clip((t-knots[j-1])/(k-knots[j-1]),0.,1.),np.clip((knots[j+1]-t)/(knots[j+1]-k),0.,1.))
        dm.append(q*inv)
    ramp=max(0.,(t-g)/40.) if g is not None else 0.
    return [1.,x,x*x,*dm,inv*inv,float(backend==1),float(backend==1)*inv,
            float(backend==2),float(backend==2)*inv,
            float(backend==2 and step is not None and t>=step),ramp,ramp*ramp]

def refine(H,b,lbound,ubound):
    d=len(b);R=np.linalg.cholesky((H+H.T)*.5).T;v=np.linalg.solve(R.T,b);cent=np.linalg.solve(H,b)
    def metric(x): return float(np.linalg.norm(R@x-v)**2)
    best=np.clip(np.rint(cent),lbound,ubound).astype(int)
    for _ in range(60):
        changed=False
        for k in range(d):
            old=metric(best);current=int(best[k])
            for cand in range(lbound,ubound+1):
                best[k]=cand;vv=metric(best)
                if vv+1e-12<old: old=vv;current=cand
            changed|=(current!=best[k]);best[k]=current
        if not changed:break
    mincost=metric(best);visit=best.copy();nodes=0
    def rec(k,part):
        nonlocal mincost,best,nodes
        nodes+=1
        if nodes>8000000: raise RuntimeError('candidate search exhausted')
        if k<0:
            if part<mincost-1e-11 or (abs(part-mincost)<1e-11 and tuple(visit)<tuple(best)):
                mincost=part;best=visit.copy()
            return
        shift=float(v[k]-R[k,k+1:]@visit[k+1:]);center=shift/R[k,k]
        radius=math.sqrt(max(0.,mincost-part+1e-10))/abs(R[k,k])
        lo=max(lbound,math.ceil(center-radius));hi=min(ubound,math.floor(center+radius))
        for val in sorted(range(lo,hi+1),key=lambda z:(abs(z-center),z)):
            visit[k]=val;step=float((R[k,k]*val-shift)**2)
            if part+step<=mincost+1e-10: rec(k-1,part+step)
    rec(d-1,0.);return best

def solve(d):
    rows=d['observation'];cal=d['calibration'];knots=d['dm_knots_day'];S=d['segment_count'];nobs=len(rows);m=nobs+len(cal)
    epochs=sorted({r['epoch'] for r in rows});ei={x:i for i,x in enumerate(epochs)};zsize=6+len(epochs);P=15+zsize
    y=np.array([r['phase_cycles'] for r in rows]+[r['offset_cycles'] for r in cal],float)
    sigma=np.array([r['sigma_cycles'] for r in rows]+[r['sigma_cycles'] for r in cal],float)
    prior_mu=np.array(d['prior_mean']+[0.]*zsize);prior_sd=np.array(d['prior_sd']+[d['red_fourier_sd_cycles']]*6+[d['epoch_jitter_sd_cycles']]*len(epochs))
    extra=np.zeros((m,zsize));B=np.zeros((m,S-1))
    for i,r in enumerate(rows):
        t=r['t']
        for h in range(1,4):
            extra[i,2*h-2]=math.sin(2*math.pi*h*t/240.);extra[i,2*h-1]=math.cos(2*math.pi*h*t/240.)
        extra[i,6+ei[r['epoch']]]=1.
        if r['segment']>0:B[i,r['segment']-1]=1.
    best=None
    for g in [None,*d['glitch_candidates_day']]:
      for step_day in [None,*d['backend2_step_candidates_day']]:
        X=np.zeros((m,15))
        for i,r in enumerate(rows): X[i]=basis(r['t'],r['freq_mhz'],r['backend'],g,step_day,knots,d['reference_freq_mhz'])
        for j,r in enumerate(cal):
            i=nobs+j;b=r['backend'];di=(d['reference_freq_mhz']/r['freq_mhz'])**2
            X[i,8 if b==1 else 10]=1.;X[i,9 if b==1 else 11]=di
            if b==2 and step_day is not None and r['t']>=step_day:X[i,12]=1.
        Z=np.hstack((X,extra))
        physical=[i for i in range(15) if not (step_day is None and i==12) and not (g is None and i in (13,14))]
        active=np.array([*physical,*range(15,P)],dtype=int)
        D=np.vstack((Z[:,active]/sigma[:,None],np.diag(1./prior_sd[active])))
        rhs=np.r_[y/sigma,prior_mu[active]/prior_sd[active]]
        BB=np.vstack((B/sigma[:,None],np.zeros((len(active),S-1))))
        gram=D.T@D;joint=np.linalg.solve(gram,D.T@np.column_stack([rhs,BB]));res=np.column_stack([rhs,BB])-D@joint
        H=res[:,1:].T@res[:,1:];bvec=res[:,1:].T@res[:,0]
        n=refine(H,bvec,-d['max_bridge'],d['max_bridge'])
        local=joint[:,0]-joint[:,1:]@n;residual=rhs-BB@n-D@local
        coef=prior_mu.copy();coef[active]=local
        if step_day is None:coef[12]=0.
        if g is None:coef[13:15]=0.
        chi=float(residual@residual)+(d['glitch_penalty'] if g is not None else 0.)+(d['backend2_step_penalty'] if step_day is not None else 0.)
        gkey=-1. if g is None else float(g);skey=-1. if step_day is None else float(step_day)
        cand=(chi,gkey,skey,tuple(n),g,step_day,coef,n)
        if best is None or cand[:4]<best[:4]:best=cand
    chi,_,__,___,g,step_day,coef,n=best
    pred=[float(np.array(basis(q['t'],q['freq_mhz'],q['backend'],g,step_day,knots,d['reference_freq_mhz']))@coef[:15]) for q in d['prediction']]
    return {'case_id':d['case_id'],'bridge':[0,*[int(v) for v in n]],'glitch_epoch_day':g,'backend2_step_day':step_day,
            'coefficients':[float(x) for x in coef[:15]],'chi2_penalized':chi,'predicted_cycles':pred}

if __name__=='__main__':
    inp=Path(sys.argv[1]);out=Path(sys.argv[2]);ans=solve(json.loads(inp.read_text()));out.parent.mkdir(parents=True,exist_ok=True);out.write_text(json.dumps(ans,sort_keys=True)+'\n')
