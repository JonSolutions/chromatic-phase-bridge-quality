#!/usr/bin/env python3
"""Initial per-run diagnostic fit. It does not connect observing runs."""
import json
import sys
from pathlib import Path
import numpy as np


def diagnose(data):
    rows = data['observation']
    segments = data['segment_count']
    # Old reductions removed a mean from each run before looking at frequency.
    # That diagnostic is useful for spotting bad channels but not for a
    # phase-connected timing analysis.
    chi = 0.0
    for s in range(segments):
        subset = [r for r in rows if r['segment'] == s]
        mu = np.average([r['phase_cycles'] for r in subset],
                        weights=[1/r['sigma_cycles']**2 for r in subset])
        chi += sum(((r['phase_cycles']-mu)/r['sigma_cycles'])**2 for r in subset)
    return {'case_id': data['case_id'], 'bridge': [0]*segments,
            'glitch_epoch_day': None, 'backend2_step_day': None, 'coefficients': [0.0]*15,
            'chi2_penalized': float(chi),
            'predicted_cycles': [0.0]*len(data['prediction'])}


if __name__ == '__main__':
    inp, out = map(Path, sys.argv[1:3])
    ans = diagnose(json.loads(inp.read_text()))
    out.parent.mkdir(parents=True, exist_ok=True)
    out.write_text(json.dumps(ans, allow_nan=False)+'\n')
