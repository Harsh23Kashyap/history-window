"""Audit all derived summary fields without modifying the frozen checker."""
from pathlib import Path
import json,hashlib
R=Path(__file__).resolve().parents[1];O=R/'analysis/first'
for name,sha in json.loads((R/'SCIENTIFIC_SEALS.json').read_text()).items():assert hashlib.sha256((R/name).read_bytes()).hexdigest()==sha,name
d=json.loads((O/'study.json').read_text());s=json.loads((O/'summary.json').read_text());cases=d['cases'];sp=d['input_spec']
assert s['cases']==len(cases)==174 and s['source_trajectories']==len(d['curves'])==12
assert s['method_outputs']==sum(len(c['methods']) for c in cases)==1740
assert s['total_gradient_updates']==sum(c['T'] for c in d['curves'])==4032
assert s['final_horizon_cases']==sum(c['N']==c['T'] for c in cases)==12
assert s['max_matched_coordinate_difference']==max(c['matched_max_coordinate_difference'] for c in cases)
assert s['max_matched_objective_difference']==max(c['matched_objective_difference'] for c in cases)
assert s['matched_failures']==sum(c['matched_max_coordinate_difference']>sp['matched_coordinate_atol'] or c['matched_objective_difference']>sp['matched_objective_atol'] for c in cases)==0
fractions=[c['methods']['checkpoint_half']['points_in_support']/c['N'] for c in cases]
assert s['checkpoint_window_fraction_range']==[min(fractions),max(fractions)]
assert s['checkpoint_retained_aggregate_vectors']==sorted({c['methods']['checkpoint_half']['retained_state']['aggregate_vectors'] for c in cases})==[3]
for label,rows in [('primary_checkpoint_vs_half',[c for c in cases if c['N']==c['T']]),('all_cases_checkpoint_vs_half',cases)]:
    values=[c['checkpoint_minus_half_gap'] for c in rows];tol=sp['descriptive_quality_tie_atol'];assert s[label]=={'better':sum(x < -tol for x in values),'tie':sum(abs(x)<=tol for x in values),'worse':sum(x>tol for x in values)}
report={'passed':True,'all_summary_fields_checked':True,'original_science_seals_unchanged':True,'final_horizon_window_alignment_explicit':all(c['methods']['checkpoint_half']['start_produced_index']==c['methods']['half']['start_produced_index'] for c in cases if c['N']==c['T'])}
print(json.dumps(report,indent=2))
