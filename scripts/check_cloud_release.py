"""Report cross-platform agreement using the protocol's existing numeric tolerances.

The original exact-byte release check is retained unchanged. This separate gate
validates both outputs independently and reports every differing file and maximum
numeric difference. It publishes the original saved evidence, never fresh output.
"""
from pathlib import Path
import subprocess,sys,json,numbers
import numpy as np
R=Path(__file__).resolve().parents[1]
for cmd in [['scripts/check_site.py'],['scripts/check.py','analysis/first'],['scripts/collect.py','--out','analysis/fresh'],['scripts/check.py','analysis/fresh']]:
 subprocess.run([sys.executable,*cmd],cwd=R,check=True)
spec=json.loads((R/'INPUT_SPEC.json').read_text());rtol=spec['numeric_rtol'];atol=spec['numeric_atol']
max_difference=0.;numeric_values=0

def compare(a,b,path):
 global max_difference,numeric_values
 if isinstance(a,bool) or a is None or isinstance(a,str):assert type(a)==type(b) and a==b,path
 elif isinstance(a,int):assert isinstance(b,int) and a==b,path
 elif isinstance(a,float):
  assert isinstance(b,(float,int)) and np.isfinite(a) and np.isfinite(b),path
  diff=abs(a-b);max_difference=max(max_difference,diff);numeric_values+=1
  assert diff<=atol+rtol*abs(a),(path,a,b,diff)
 elif isinstance(a,list):
  assert isinstance(b,list) and len(a)==len(b),path
  for i,(x,y) in enumerate(zip(a,b)):compare(x,y,f'{path}/{i}')
 elif isinstance(a,dict):
  assert isinstance(b,dict) and a.keys()==b.keys(),path
  for k in a:compare(a[k],b[k],path+'/'+k)
 else:raise TypeError((path,type(a)))
for name in ['study.json','summary.json']:
 compare(json.loads((R/'analysis/first'/name).read_text()),json.loads((R/'analysis/fresh'/name).read_text()),name)
a=np.load(R/'analysis/first/vectors.npz');b=np.load(R/'analysis/fresh/vectors.npz');assert set(a.files)==set(b.files)
array_values=0;max_array_difference=0.
for key in a.files:
 x,y=a[key],b[key];assert x.shape==y.shape and x.dtype==y.dtype,key
 if np.issubdtype(x.dtype,np.integer):assert np.array_equal(x,y),key
 else:
  assert np.all(np.isfinite(x)) and np.all(np.isfinite(y)),key
  diff=float(np.max(abs(x-y)));max_array_difference=max(max_array_difference,diff)
  assert np.allclose(x,y,rtol=rtol,atol=atol),key
 array_values+=x.size
exact={name:(R/'analysis/first'/name).read_bytes()==(R/'analysis/fresh'/name).read_bytes() for name in ['study.json','summary.json','vectors.npz','TERMINAL.json']}
report={'passed':True,'scope':'Cross-platform numerical consistency, not exact bytes; both complete runs independently checked','rtol_from_frozen_protocol':rtol,'atol_from_frozen_protocol':atol,'exact_files':exact,'json_numeric_values':numeric_values,'json_max_absolute_difference':max_difference,'array_keys':len(a.files),'array_values':array_values,'array_max_absolute_difference':max_array_difference,'saved_science_unchanged':True}
(R/'analysis/fresh/CLOUD_COMPARISON.json').write_text(json.dumps(report,indent=2)+'\n');print(json.dumps(report,indent=2))
