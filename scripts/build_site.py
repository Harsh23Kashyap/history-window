"""Build only explicitly public runtime files."""
from pathlib import Path
import hashlib,json
R=Path(__file__).resolve().parents[1];out=R/'_site';out.mkdir(exist_ok=True)
for f in out.iterdir():
    if f.is_file():f.unlink()
manifest={}
for name in ['index.html','app.mjs','data.json','data.sha256']:
    raw=(R/'site'/name).read_bytes();(out/name).write_bytes(raw)
    manifest[name]=hashlib.sha256(raw).hexdigest()
(out/'publication-manifest.json').write_text(json.dumps({'files':manifest},indent=2)+'\n')
print('Built5runtimefiles')
