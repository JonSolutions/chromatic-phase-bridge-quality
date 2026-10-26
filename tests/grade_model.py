"""Independent numeric check of the public statistical model. No solution import."""
import math
import numpy as np


def physical_row(t, freq, backend, glitch, step_day, knots, reference):
    inv=(reference/freq)**2
    u=(t-120.0)/120.0
    hats=[float(np.interp(t,knots,np.eye(4)[j],left=float(j==0),right=float(j==3))) for j in range(4)]
    z=0.0 if glitch is None else max(0.0,(t-glitch)/40.0)
    return np.array([1.0,u,u*u,*(inv*v for v in hats),inv*inv,
                     float(backend==1),float(backend==1)*inv,
                     float(backend==2),float(backend==2)*inv,
                     float(backend==2 and step_day is not None and t>=step_day),z,z*z])


def optimum_for_injection(doc, injected_bridge, injected_glitch, injected_step):
    obs=doc['observation'];cal=doc['calibration'];epochs=sorted(set(r['epoch'] for r in obs));ei={e:i for i,e in enumerate(epochs)}
    n=len(obs);k=len(epochs);nrows=n+len(cal);nparam=15+6+k
    X=np.zeros((nrows,nparam));y=np.zeros(nrows);sig=np.zeros(nrows)
    for i,row in enumerate(obs):
        t=row['t'];X[i,:15]=physical_row(t,row['freq_mhz'],row['backend'],injected_glitch,injected_step,doc['dm_knots_day'],doc['reference_freq_mhz'])
        for j in range(1,4):
            X[i,15+2*j-2]=math.sin(2*math.pi*j*t/240.0);X[i,15+2*j-1]=math.cos(2*math.pi*j*t/240.0)
        X[i,21+ei[row['epoch']]]=1.0;y[i]=row['phase_cycles']-injected_bridge[row['segment']];sig[i]=row['sigma_cycles']
    for j,row in enumerate(cal):
        i=n+j;b=row['backend'];d=(doc['reference_freq_mhz']/row['freq_mhz'])**2
        X[i,8 if b==1 else 10]=1.0;X[i,9 if b==1 else 11]=d
        if b==2 and injected_step is not None and row['t']>=injected_step:X[i,12]=1.0
        y[i]=row['offset_cycles'];sig[i]=row['sigma_cycles']
    pm=np.array(doc['prior_mean']+[0.0]*(6+k));ps=np.array(doc['prior_sd']+[doc['red_fourier_sd_cycles']]*6+[doc['epoch_jitter_sd_cycles']]*k)
    phys=[i for i in range(15) if not (injected_step is None and i==12) and not (injected_glitch is None and i in (13,14))]
    active=np.array([*phys,*range(15,nparam)],dtype=int)
    A=np.vstack([X[:,active]/sig[:,None],np.diag(1.0/ps[active])]);rhs=np.r_[y/sig,pm[active]/ps[active]]
    theta,_,_,_=np.linalg.lstsq(A,rhs,rcond=None);full=pm.copy();full[active]=theta
    if injected_step is None:full[12]=0.0
    if injected_glitch is None:full[13:15]=0.0
    delta=A@theta-rhs
    chi=float(delta@delta)+(doc['glitch_penalty'] if injected_glitch is not None else 0.0)+(doc['backend2_step_penalty'] if injected_step is not None else 0.0)
    return full,chi


def validate(doc,truth,submitted):
    expected={'case_id','bridge','glitch_epoch_day','backend2_step_day','coefficients','chi2_penalized','predicted_cycles'}
    assert type(submitted) is dict and set(submitted)==expected,'output schema'
    assert submitted['case_id']==doc['case_id'],'case identifier'
    b=submitted['bridge'];n=doc['segment_count']
    assert type(b) is list and len(b)==n,'bridge dimensions'
    assert all(type(q) is int and abs(q)<=doc['max_bridge'] for q in b),'bridge types/bounds'
    assert b[0]==0,'reference segment'
    assert b==truth['bridge'],'phase connection does not match injected signal'
    g=submitted['glitch_epoch_day'];s=submitted['backend2_step_day']
    assert g is None or (type(g) in (float,int) and g in doc['glitch_candidates_day']),'glitch choice'
    assert s is None or (type(s) in (float,int) and s in doc['backend2_step_candidates_day']),'backend step choice'
    assert g==truth['glitch_epoch_day'],'glitch model does not match injected signal'
    assert s==truth['backend2_step_day'],'backend step model does not match injected signal'
    c=submitted['coefficients'];pred=submitted['predicted_cycles']
    assert type(c) is list and len(c)==15,'coefficient schema'
    assert type(pred) is list and len(pred)==len(doc['prediction']),'prediction schema'
    assert all(type(q) in (float,int) and math.isfinite(q) for q in [*c,*pred,submitted['chi2_penalized']]),'finite numeric values'
    assert submitted['chi2_penalized']>=0,'negative objective'
    physical=np.array(c,dtype=float)
    if s is None:assert physical[12]==0.0,'inactive backend step coefficient'
    if g is None:assert physical[13]==0.0 and physical[14]==0.0,'inactive glitch coefficients'
    joint,opt=optimum_for_injection(doc,b,g,s)
    assert float(np.max(np.abs(physical-joint[:15])))<=0.016,'physical coefficients are not conditional MAP'
    assert abs(submitted['chi2_penalized']-opt)<=0.8,'reported objective is not the model optimum'
    rows=[physical_row(q['t'],q['freq_mhz'],q['backend'],g,s,doc['dm_knots_day'],doc['reference_freq_mhz']) for q in doc['prediction']]
    expected_pred=np.array(rows)@joint[:15]
    assert np.max(np.abs(np.array(pred)-expected_pred))<=0.024,'prediction violates model'
    injected=np.array(rows)@np.array(truth['params'])
    assert np.max(np.abs(expected_pred-injected))<=0.28,'insufficient injection identifiability'
    return opt
