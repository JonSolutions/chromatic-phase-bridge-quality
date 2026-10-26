"""Fixed, sealed injection schedules checked by an independent model implementation."""
import json,os,resource,subprocess,sys,tempfile
from pathlib import Path
import pytest
from grade_model import validate
from injections import make

CASES=[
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

def restricted_child():
    os.setgroups([]);os.setgid(65534);os.setuid(65534);os.umask(0o077)
    resource.setrlimit(resource.RLIMIT_CPU,(55,55));resource.setrlimit(resource.RLIMIT_FSIZE,(2*1024*1024,2*1024*1024))

def run_submitted(case):
    seed,case_id,nseg,glitch,step,challenging=case
    document,injection=make(seed,case_id,nseg,glitch,step,challenging)
    script=Path('/app/recover.py');assert script.is_file() and script.stat().st_size>0,'missing solution artifact'
    with tempfile.TemporaryDirectory(prefix='phase-check-') as folder:
        os.chown(folder,65534,65534);inp=Path(folder)/'input.json';out=Path(folder)/'result.json';inp.write_text(json.dumps(document,allow_nan=False));os.chmod(inp,0o644)
        env={'PATH':'/usr/local/bin:/usr/bin:/bin','HOME':folder,'TMPDIR':folder,'OPENBLAS_NUM_THREADS':'1','OMP_NUM_THREADS':'1','PYTHONNOUSERSITE':'1'}
        try:r=subprocess.run([sys.executable,'-I',str(script),str(inp),str(out)],cwd=folder,env=env,capture_output=True,text=True,timeout=75,preexec_fn=restricted_child)
        except subprocess.TimeoutExpired:pytest.fail('solver timed out on sealed injection')
        assert r.returncode==0,f'solver failed: {r.stderr[-450:]}'
        assert out.is_file(),'solver omitted output JSON';assert out.stat().st_size<1_000_000,'oversized result'
        response=json.loads(out.read_text(),parse_constant=lambda v:(_ for _ in ()).throw(ValueError(v)))
    return document,injection,response

@pytest.mark.parametrize('case',CASES,ids=lambda c:f'injection-{c[1]}')
def test_phase_connection(case):
    document,injection,submitted=run_submitted(case);validate(document,injection,submitted)
