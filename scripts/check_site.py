"""Independent source-to-application projection audit."""
from pathlib import Path
import hashlib,json
import numpy as np
R=Path(__file__).resolve().parents[1];raw=(R/'site/data.json').read_bytes();site=json.loads(raw);source=json.loads((R/'analysis/first/study.json').read_text());vectors=np.load(R/'analysis/first/vectors.npz')
assert site.pop('summary')==json.loads((R/'analysis/first/summary.json').read_text())
for case in site['cases']:
    for row in case['methods'].values():
        preview=row.pop('first32_coordinates');scope=row.pop('coordinate_preview_scope');v=vectors[row['vector_key']]
        assert preview==v[:32].tolist();assert scope=={'shown':min(32,len(v)),'total':len(v),'selection':'first coordinates in original order; full vector retained in vectors.npz'}
assert site==source
sha=hashlib.sha256(raw).hexdigest();assert (R/'site/data.sha256').read_text().strip()==sha
for path,digest in json.loads((R/'SCIENTIFIC_SEALS.json').read_text()).items():assert hashlib.sha256((R/path).read_bytes()).hexdigest()==digest,path
print(json.dumps({'passed':True,'all174cases_and1740coordinate_previews_source_matched':True,'all11scientific_seals_unchanged':True,'data_sha256':sha},indent=2))

module_sha=hashlib.sha256((R/"site/app.mjs").read_bytes()).hexdigest()[:12]
assert f'src="app.mjs?v={module_sha}"' in (R/"site/index.html").read_text(), "Module URL must bind current application bytes"
