#!/usr/bin/env python3
"""Disclosed synthetic injection generator. No reference-solver dependency."""
import json, math, sys
from pathlib import Path
import numpy as np

FREQ = [820., 980., 1260., 1500., 1900., 2240.]

def basis(t, freq, backend, glitch_day, step_day, knot_days, freq0=1400.):
    x=(t-120.)/120.
    d=(freq0/freq)**2
    h=d*d
    B=[1.,x,x*x]
    for k,z in enumerate(knot_days):
        if k==0:
            B.append(max(0., min(1., (knot_days[1]-t)/(knot_days[1]-z))))
        elif k==len(knot_days)-1:
            B.append(max(0., min(1., (t-knot_days[-2])/(z-knot_days[-2]))))
        else:
            left=max(0.,min(1.,(t-knot_days[k-1])/(z-knot_days[k-1])))
            right=max(0.,min(1.,(knot_days[k+1]-t)/(knot_days[k+1]-z)))
            B.append(min(left,right))
    B=[*B[:3], *(q*d for q in B[3:]), h]
    B += [float(backend==1),float(backend==1)*d,float(backend==2),float(backend==2)*d]
    B += [float(backend==2 and step_day is not None and t>=step_day)]
    z=max(0.,(t-glitch_day)/40.) if glitch_day is not None else 0.
    B += [z,z*z]
    return B

def make(seed, case_id, nseg=8, glitch=True, backend_step=True, challenging=True):
    rng=np.random.default_rng(seed)
    knots=[0.,80.,160.,240.]
    glitch_candidates=[80.,112.,144.,176.]
    step_candidates=[72.,128.,184.]
    actual_g=float(glitch_candidates[case_id%4]) if glitch else None
    actual_step=float(step_candidates[(case_id//2)%3]) if backend_step else None
    count=nseg
    seg_starts=np.linspace(2.,218.,count)
    obs=[]
    epoch=0
    segment_jumps=[0]
    while len(segment_jumps)<count:
        segment_jumps.append(int(np.clip(segment_jumps[-1]+int(rng.choice([-2,-1,0,1,2])), -4,4)))
    if challenging and count>=7:
        segment_jumps[3]=int(np.clip(segment_jumps[2]+int(rng.choice([-1,1])),-4,4))
    ref_mu=np.zeros(15)
    ref_mu[:3]=[.07,.12,-.045]
    ref_mu[3:7]=[.08,.06,-.02,.03]
    ref_mu[7]=.035
    ref_mu[8:12]=[.025,-.055,-.035,.08]
    ref_std=np.array([.32,.38,.23, .22,.22,.22,.22, .12, .14,.14,.14,.14, .52, .45,.27])
    theta=ref_mu + rng.normal(0.,ref_std*np.array([.4,.45,.4,.55,.55,.55,.55,.5,.65,.5,.65,.5,.7,.75,.7]))
    if actual_step is None:
        theta[12]=0.
    else:
        theta[12]=float(rng.choice([-1.,1.]))*float(rng.uniform(.36,.54))
    if actual_g is None:
        theta[13:]=0.
    else:
        theta[13]=float(rng.choice([-1.,1.]))*float(rng.uniform(.75,1.05))
        theta[14]=float(rng.choice([-1.,1.]))*float(rng.uniform(.24,.36))
    red_std=.034 if challenging else .016
    red_coefs=rng.normal(0.,red_std,size=6)
    ecorr=.014 if challenging else .006
    for segment,base in enumerate(seg_starts):
        # Short within-run visits leave pulse-turn ambiguity across long gaps.
        nepoch=3+(segment%2)
        for j in range(nepoch):
            t=float(base+j*.35 + rng.uniform(-.13,.13))
            # Frequency coverage changes with season and receiver availability.
            available=(list(range(6)) if (j+segment)%3 else [0,2,3,5])
            rng.shuffle(available)
            jitter=float(rng.normal(0,ecorr))
            for k in available:
                freq=FREQ[k]+float(rng.uniform(-13.,13.))
                backend=0 if (segment<2 and k%2==0) else (1 if (segment+j+k)%4 <2 else 2)
                row=np.array(basis(t,freq,backend,actual_g,actual_step,knots))
                fourier=np.array([f(t) for h in range(1,4) for f in (
                    lambda x,h=h:math.sin(2*math.pi*h*x/240.),
                    lambda x,h=h:math.cos(2*math.pi*h*x/240.))])
                sigma=float(rng.uniform(.009,.019))
                value=float(row@theta + segment_jumps[segment] + fourier@red_coefs + jitter + rng.normal(0.,sigma))
                obs.append(dict(t=round(t,5), freq_mhz=round(freq,4), backend=backend,
                                segment=segment, epoch=epoch, phase_cycles=round(value,8),
                                sigma_cycles=round(sigma,6)))
            epoch+=1
    # Independent injected-signal calibration scans constrain receiver terms and
    # the possible backend-2 step. They are not pulsar phase measurements.
    cal=[]
    for backend in (1,2):
        times=np.linspace(18.,224.,10)+rng.uniform(-5.,5.,size=10)
        for k,t in enumerate(times):
            freq=float(FREQ[(k+backend)%6]+rng.uniform(-15,15))
            d=(1400./freq)**2
            value=float(theta[8 if backend==1 else 10] + (theta[9 if backend==1 else 11])*d)
            if backend==2 and actual_step is not None and t>=actual_step:
                value += float(theta[12])
            sigma=float(rng.uniform(.007,.014))
            cal.append(dict(t=round(float(t),5),backend=backend,freq_mhz=round(freq,4),
                            offset_cycles=round(value+rng.normal(0.,sigma),8),sigma_cycles=round(sigma,6)))
    predictions=[]
    for _ in range(10):
        predictions.append(dict(t=round(float(rng.uniform(0,240)),5),
                                freq_mhz=round(float(rng.choice(FREQ)+rng.uniform(-11,11)),4),
                                backend=int(rng.integers(0,3))))
    result=dict(schema_version=2,source='seeded injection, not actual telescope data',case_id=case_id,
       reference_freq_mhz=1400., dm_knots_day=knots,
       glitch_candidates_day=glitch_candidates, backend2_step_candidates_day=step_candidates,
       segment_count=count, max_bridge=4, red_fourier_sd_cycles=red_std,
       epoch_jitter_sd_cycles=ecorr, prior_mean=[round(float(z),8) for z in ref_mu],
       prior_sd=[round(float(z),8) for z in ref_std], glitch_penalty=8.,backend2_step_penalty=6.,
       observation=obs,calibration=cal,prediction=predictions)
    truth=dict(seed=seed,case_id=case_id,bridge=segment_jumps,glitch_epoch_day=actual_g,
       backend2_step_day=actual_step,params=[round(float(z),6) for z in theta],
       n_observations=len(obs),n_calibrations=len(cal))
    return result,truth

if __name__=='__main__':
    out=Path(sys.argv[1]); case=int(sys.argv[2]) if len(sys.argv)>2 else 2
    data,truth=make(925001+case*7919,case,8,case%5!=0,case%4!=0)
    out.write_text(json.dumps(data,indent=2)+'\n')
    if len(sys.argv)>3: Path(sys.argv[3]).write_text(json.dumps(truth,indent=2)+'\n')
