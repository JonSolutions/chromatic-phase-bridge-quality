#!/usr/bin/env python3
"""Plausible local repair: calibration-corrected run medians, no global model."""
import json,sys
from pathlib import Path
import numpy as np
D=json.load(open(sys.argv[1]));O=D['observation'];S=D['segment_count']
cal={1:[],2:[]}
for c in D['calibration']:cal[c['backend']].append(c['offset_cycles'])
backend_shift={0:0.,1:float(np.median(cal[1])),2:float(np.median(cal[2]))}
base=float(np.median([r['phase_cycles']-backend_shift[r['backend']] for r in O if r['segment']==0]))
b=[0]*S
for s in range(1,S):
    vals=[r['phase_cycles']-backend_shift[r['backend']] for r in O if r['segment']==s]
    b[s]=int(np.clip(round(float(np.median(vals)-base)),-D['max_bridge'],D['max_bridge']))
out={'case_id':D['case_id'],'bridge':b,'glitch_epoch_day':None,'backend2_step_day':None,
     'coefficients':[0.]*15,'chi2_penalized':0.,'predicted_cycles':[0.]*len(D['prediction'])}
p=Path(sys.argv[2]);p.parent.mkdir(parents=True,exist_ok=True);p.write_text(json.dumps(out))
