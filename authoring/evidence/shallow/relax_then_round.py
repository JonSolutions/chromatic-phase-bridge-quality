#!/usr/bin/env python3
"""Strong shortcut: full public model, but relax bridge integers and round once."""
import json,math,sys
from pathlib import Path
import numpy as np
D=json.load(open(sys.argv[1]));O=D['observation'];C=D['calibration'];kn=D['dm_knots_day'];S=D['segment_count'];n=len(O);m=n+len(C)
epochs=sorted(set(r['epoch'] for r in O));ei={e:i for i,e in enumerate(epochs)};z=6+len(epochs);P=15+z

def row(t,f,b,g,s):
 d=(D['reference_freq_mhz']/f)**2;x=(t-120)/120;r=0 if g is None else max(0,(t-g)/40)
 hats=[float(np.interp(t,kn,np.eye(4)[k],left=float(k==0),right=float(k==3))) for k in range(4)]
 return np.array([1,x,x*x,*(d*q for q in hats),d*d,float(b==1),float(b==1)*d,float(b==2),float(b==2)*d,float(b==2 and s is not None and t>=s),r,r*r])
Y=np.array([r['phase_cycles'] for r in O]+[r['offset_cycles'] for r in C],float);sig=np.array([r['sigma_cycles'] for r in O]+[r['sigma_cycles'] for r in C],float)
extra=np.zeros((m,z));J=np.zeros((m,S-1))
for i,r in enumerate(O):
 t=r['t']
 for h in range(1,4):extra[i,2*h-2]=math.sin(2*math.pi*h*t/240);extra[i,2*h-1]=math.cos(2*math.pi*h*t/240)
 extra[i,6+ei[r['epoch']]]=1
 if r['segment']:J[i,r['segment']-1]=1
pm=np.array(D['prior_mean']+[0.]*z);ps=np.array(D['prior_sd']+[D['red_fourier_sd_cycles']]*6+[D['epoch_jitter_sd_cycles']]*len(epochs))
best=None
for g in [None,*D['glitch_candidates_day']]:
 for step in [None,*D['backend2_step_candidates_day']]:
  X=np.zeros((m,15))
  for i,r in enumerate(O):X[i]=row(r['t'],r['freq_mhz'],r['backend'],g,step)
  for j,r in enumerate(C):
   i=n+j;di=(D['reference_freq_mhz']/r['freq_mhz'])**2;k=8 if r['backend']==1 else 10;X[i,k]=1;X[i,k+1]=di
   if r['backend']==2 and step is not None and r['t']>=step:X[i,12]=1
  Z=np.hstack([X,extra]);physical=[i for i in range(15) if not(step is None and i==12) and not(g is None and i in (13,14))];active=np.array([*physical,*range(15,P)])
  A=np.vstack([Z[:,active]/sig[:,None],np.diag(1/ps[active])]);rhs=np.r_[Y/sig,pm[active]/ps[active]];B=np.vstack([J/sig[:,None],np.zeros((len(active),S-1))])
  free=np.linalg.lstsq(np.c_[A,B],rhs,rcond=None)[0];N=np.clip(np.rint(free[len(active):]),-D['max_bridge'],D['max_bridge']).astype(int)
  coef=np.linalg.lstsq(A,rhs-B@N,rcond=None)[0];res=A@coef+B@N-rhs;chi=float(res@res)+(D['glitch_penalty'] if g is not None else 0)+(D['backend2_step_penalty'] if step is not None else 0)
  full=pm.copy();full[active]=coef
  if step is None:full[12]=0
  if g is None:full[13:15]=0
  cand=(chi,-1 if g is None else g,-1 if step is None else step,tuple(N),g,step,full,N)
  if best is None or cand[:4]<best[:4]:best=cand
chi,_,__,___,g,step,coef,N=best
pred=[float(row(q['t'],q['freq_mhz'],q['backend'],g,step)@coef[:15]) for q in D['prediction']]
out={'case_id':D['case_id'],'bridge':[0,*N.tolist()],'glitch_epoch_day':g,'backend2_step_day':step,'coefficients':coef[:15].tolist(),'chi2_penalized':chi,'predicted_cycles':pred}
p=Path(sys.argv[2]);p.parent.mkdir(parents=True,exist_ok=True);p.write_text(json.dumps(out))
