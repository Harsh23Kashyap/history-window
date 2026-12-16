"""Execute the frozen trajectories and averaging rules; preserve first results."""
from pathlib import Path
import argparse,hashlib,json,math
import numpy as np
from model import trajectory,parameters,objective,PrefixCheckpoints,output_rules
R=Path(__file__).resolve().parents[1]

def collect(out):
    out.mkdir(parents=True,exist_ok=False)
    spec=json.loads((R/'INPUT_SPEC.json').read_text())
    arrays={};cases=[];curves=[]
    for family in spec['families']:
        for horizon in spec['horizons']:
            points,facets,values=trajectory(family,horizon)
            key=f'{family}_{horizon}'
            arrays[key+'_points']=points;arrays[key+'_facets']=facets;arrays[key+'_values']=values
            a,b=parameters(family,horizon)
            stops=sorted({n for p in spec['stop_powers'] for off in spec['stop_offsets']
                          if spec['min_stop']<=(n:=p+off)<=horizon}|{horizon})
            checkpoint=PrefixCheckpoints(horizon)
            for n in range(1,horizon+1):
                checkpoint.push(points[n])
                if n not in stops:continue
                outputs=output_rules(points,values,n,checkpoint)
                assert list(outputs)==spec['methods']
                case={'id':f'case-{len(cases)+1:03d}','family':family,'T':horizon,'N':n,'trajectory_key':key,'methods':{}}
                for method,row in outputs.items():
                    point=row.pop('point');vector_key=case['id']+'_'+method
                    arrays[vector_key]=point
                    row['vector_key']=vector_key
                    row['objective_gap']=objective(point,a,b,family=='strong')
                    row['norm']=float(np.linalg.norm(point))
                    k=row['k_for_final_horizon_lower_bound']
                    row['source_suffix_lower_bound']=(math.log(horizon/k)/(4*horizon if family=='strong' else 32*math.sqrt(horizon))) if n==horizon else None
                    case['methods'][method]=row
                left=arrays[case['methods']['checkpoint_half']['vector_key']]
                right=arrays[case['methods']['matched_checkpoint']['vector_key']]
                case['matched_max_coordinate_difference']=float(np.max(abs(left-right)))
                case['matched_objective_difference']=abs(case['methods']['checkpoint_half']['objective_gap']-case['methods']['matched_checkpoint']['objective_gap'])
                case['checkpoint_minus_half_gap']=case['methods']['checkpoint_half']['objective_gap']-case['methods']['half']['objective_gap']
                cases.append(case)
            curves.append({'family':family,'T':horizon,'key':key,'objective_by_update':values.tolist(),'initial_point_is_known_optimum':True})
            print('COMPLETED TRAJECTORY',family,horizon,flush=True)
    assert len(cases)==spec['cases']
    np.savez_compressed(out/'vectors.npz',**arrays)
    (out/'study.json').write_text(json.dumps({'schema':1,'input_spec':spec,'cases':cases,'curves':curves},separators=(',',':'),allow_nan=False)+'\n')
    final=[c for c in cases if c['N']==c['T']];tol=spec['descriptive_quality_tie_atol']
    def outcomes(rows):
        return {'better':sum(c['checkpoint_minus_half_gap'] < -tol for c in rows),'tie':sum(abs(c['checkpoint_minus_half_gap'])<=tol for c in rows),'worse':sum(c['checkpoint_minus_half_gap'] > tol for c in rows)}
    summary={'cases':len(cases),'method_outputs':len(cases)*len(spec['methods']),'source_trajectories':len(curves),'total_gradient_updates':sum(x['T'] for x in curves),'final_horizon_cases':len(final),'primary_checkpoint_vs_half':outcomes(final),'all_cases_checkpoint_vs_half':outcomes(cases),'max_matched_coordinate_difference':max(c['matched_max_coordinate_difference'] for c in cases),'max_matched_objective_difference':max(c['matched_objective_difference'] for c in cases),'matched_failures':sum(c['matched_max_coordinate_difference']>spec['matched_coordinate_atol'] or c['matched_objective_difference']>spec['matched_objective_atol'] for c in cases),'checkpoint_window_fraction_range':[min(c['methods']['checkpoint_half']['points_in_support']/c['N'] for c in cases),max(c['methods']['checkpoint_half']['points_in_support']/c['N'] for c in cases)],'checkpoint_retained_aggregate_vectors':sorted({c['methods']['checkpoint_half']['retained_state']['aggregate_vectors'] for c in cases}),'known_stop_exact_suffix_can_use_one_aggregate':True,'scope':'Deterministic source constructions and a different-support checkpoint policy; matched-window control is the quality comparator. No practical-training or novel optimizer claim.'}
    (out/'summary.json').write_text(json.dumps(summary,indent=2)+'\n')
    terminal={'complete':True,'files':{n:hashlib.sha256((out/n).read_bytes()).hexdigest() for n in ['study.json','summary.json','vectors.npz']}}
    (out/'TERMINAL.json').write_text(json.dumps(terminal,indent=2)+'\n')
    print('COLLECTION TERMINAL',len(cases),flush=True)

if __name__=='__main__':
    p=argparse.ArgumentParser();p.add_argument('--out',type=Path,required=True);collect(p.parse_args().out)
