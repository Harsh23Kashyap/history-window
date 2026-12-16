"""Check saved evidence and a fresh finite repeat without changing first outputs."""
from pathlib import Path
import subprocess,sys,json
R=Path(__file__).resolve().parents[1]
for cmd in [['scripts/check_site.py'],['scripts/check.py','analysis/first'],['scripts/collect.py','--out','analysis/fresh'],['scripts/check.py','analysis/fresh']]:
 subprocess.run([sys.executable,*cmd],cwd=R,check=True)
checks={name:(R/'analysis/first'/name).read_bytes()==(R/'analysis/fresh'/name).read_bytes() for name in ['study.json','summary.json','vectors.npz','TERMINAL.json']}
(R/'analysis/fresh/EXACT_REPEAT.json').write_text(json.dumps(checks,indent=2)+'\n')
assert all(checks.values()),checks
print('Complete independent checks and byte-identical fresh repeat passed')
