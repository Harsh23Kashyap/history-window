"""Project complete saved case metadata and first32coordinate values, not new outcomes."""
from pathlib import Path
import json,hashlib
import numpy as np
R=Path(__file__).resolve().parents[1];O=R/'analysis/first';data=json.loads((O/'study.json').read_text());vectors=np.load(O/'vectors.npz')
for case in data['cases']:
    for method,row in case['methods'].items():
        point=vectors[row['vector_key']]
        row['first32_coordinates']=point[:32].tolist()
        row['coordinate_preview_scope']={'shown':min(32,len(point)),'total':len(point),'selection':'first coordinates in original order; full vector retained in vectors.npz'}
data['summary']=json.loads((O/'summary.json').read_text())
raw=(json.dumps(data,separators=(',',':'),allow_nan=False)+'\n').encode();sha=hashlib.sha256(raw).hexdigest();(R/'site/data.json').write_bytes(raw);(R/'site/data.sha256').write_text(sha+'\n');print('Projected',len(data['cases']),'cases,1740first32coordinatepreviews,',len(raw),'bytes',sha)
