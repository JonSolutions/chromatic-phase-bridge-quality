#!/usr/bin/env python3
"""Reproduce the numerical grading bounds against independent sealed-model algebra.

Author-only script; no agent-accessible file imports or grading-time dependence.
"""
import copy
import json
import sys
import time
from pathlib import Path

sys.dont_write_bytecode = True
ROOT = Path(__file__).resolve().parents[2]
sys.path[:0] = [str(ROOT / 'tests'), str(ROOT / 'solution')]

import numpy as np
from grade_model import optimum_for_injection, physical_row, validate
from injections import make
from recover import solve

CASES = [
    (714317,201,7,True,True,True),
    (714917,205,8,False,True,True),
    (716563,206,9,True,True,True),
    (718621,207,8,True,False,False),
    (720509,208,9,True,False,True),
    (722447,209,8,True,True,True),
    (724493,210,7,False,False,False),
    (726679,211,9,True,True,True),
    (728813,212,8,True,False,True),
]

records=[]
for case in CASES:
    doc, injected = make(*case)
    begin=time.perf_counter()
    proposed=solve(doc)
    runtime=time.perf_counter()-begin
    validate(doc,injected,proposed)
    exact,chi=optimum_for_injection(doc,injected['bridge'],injected['glitch_epoch_day'],injected['backend2_step_day'])
    rows=np.array([physical_row(r['t'],r['freq_mhz'],r['backend'],proposed['glitch_epoch_day'],proposed['backend2_step_day'],doc['dm_knots_day'],doc['reference_freq_mhz']) for r in doc['prediction']])
    independent=rows @ exact[:15]
    actual=rows @ np.array(injected['params'])
    records.append(dict(
        case_id=case[1], observations=len(doc['observation']), calibrations=len(doc['calibration']),
        segments=doc['segment_count'], elapsed_sec=round(runtime,4),
        correct_discrete=proposed['bridge']==injected['bridge'] and proposed['glitch_epoch_day']==injected['glitch_epoch_day'] and proposed['backend2_step_day']==injected['backend2_step_day'],
        coefficient_max_abs_error=float(np.max(np.abs(np.array(proposed['coefficients'])-exact[:15]))),
        chi2_abs_error=abs(float(proposed['chi2_penalized'])-chi),
        predictions_max_abs_error=float(np.max(np.abs(np.array(proposed['predicted_cycles'])-independent))),
        injection_identifiability_gap=float(np.max(np.abs(independent-actual))),
        min_observation_sigma=min(r['sigma_cycles'] for r in doc['observation']),
        max_observation_sigma=max(r['sigma_cycles'] for r in doc['observation']),
        independent_chi2=chi,
    ))

# Check that each published upper bound is inclusive and rejects over-budget output.
doc, injected = make(*CASES[0]); baseline=solve(doc)
perturbations=[]
for field, which, delta, expected in [
    ('coefficients',0,0.015,True),('coefficients',0,0.017,False),
    ('chi2_penalized',None,0.79,True),('chi2_penalized',None,0.81,False),
    ('predicted_cycles',0,0.023,True),('predicted_cycles',0,0.025,False),
]:
    altered=copy.deepcopy(baseline)
    if which is None: altered[field]+=delta
    else: altered[field][which]+=delta
    try:
        validate(doc,injected,altered)
        accepted=True
    except AssertionError:
        accepted=False
    perturbations.append(dict(field=field,delta=delta,expected_accept=expected,actual_accept=accepted))
    assert accepted==expected, (field, delta, accepted, expected)

summary={
    'source': 'Author-only independent least-squares check; 9 fixed seeded injection cases',
    'meaning': 'These absolute numerical grading margins are engineering acceptance tolerances, not posterior uncertainty or measured scientific confidence intervals',
    'bounds':{'physical_coefficient_abs':0.016,'chi2_absolute':0.8,'prediction_cycles_absolute':0.024,'generator_identifiability_cycles':0.28},
    'max_observed':{
        'physical_coefficient_abs_error':max(r['coefficient_max_abs_error'] for r in records),
        'chi2_absolute_error':max(r['chi2_abs_error'] for r in records),
        'prediction_cycles_absolute_error':max(r['predictions_max_abs_error'] for r in records),
        'generator_identifiability_cycles':max(r['injection_identifiability_gap'] for r in records),
    },
    'min_independent_objective':min(r['independent_chi2'] for r in records),
    'positive_and_negative_boundary_probes':perturbations,
    'cases':records,
}
path=ROOT/'authoring/evidence/tolerance-calibration.json'
path.write_text(json.dumps(summary,indent=2)+'\n')
print('VALIDATED CASES',len(records))
print('MAXIMA',json.dumps(summary['max_observed'],sort_keys=True))
print('BOUNDARY PROBES',[(x['field'],x['delta'],x['actual_accept']) for x in perturbations])
print('Saved',path)
