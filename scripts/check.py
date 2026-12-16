"""Independent closed-form, dense-facet and complete averaging audit."""
from pathlib import Path
import math,json,sys,hashlib
import numpy as np
R=Path(__file__).resolve().parents[1];O=Path(sys.argv[1]);spec=json.loads((R/'INPUT_SPEC.json').read_text());d=json.loads((O/'study.json').read_text());z=np.load(O/'vectors.npz');assert d['input_spec']==spec
rtol=spec['numeric_rtol'];atol=spec['numeric_atol']
def same(a,b):return np.allclose(a,b,rtol=rtol,atol=atol)
def value(v,a,b,strong):
    prefix=[0.0]
    for x,y in zip(a,v):prefix.append(prefix[-1]+float(x*y))
    linear=max([prefix[i]-float(b[i]*v[i]) for i in range(len(v))]+[prefix[-1]])
    return linear+(.5*math.fsum(float(x*x) for x in v) if strong else 0.0)
max_point_difference=0.;dense_points=0;source_bound_checks=0;monotonic_checks=0
for family in spec['families']:
 for horizon in spec['horizons']:
    key=f'{family}_{horizon}';strong=family=='strong';a=np.array([1/((2 if strong else 8)*(horizon+1-j)) for j in range(1,horizon+1)]);b=np.ones(horizon) if strong else np.array([math.sqrt(j)/(2*math.sqrt(horizon)) for j in range(1,horizon+1)])
    expected=np.zeros((horizon+1,horizon));roots=[0.]+[math.fsum(1/math.sqrt(k) for k in range(1,t+1)) for t in range(1,horizon+1)]
    for n in range(1,horizon+1):
        for j in range(1,n+1):
            expected[n,j-1]=(1-(n-j)*a[j-1])/n if strong else b[j-1]/math.sqrt(j)-a[j-1]*(roots[n]-roots[j])
    actual=z[key+'_points'];max_point_difference=max(max_point_difference,float(np.max(abs(actual-expected))));assert same(actual,expected),(key,'closed form')
    assert z[key+'_facets'].tolist()==list(range(horizon)),key
    assert float(np.linalg.norm(actual,axis=1).max())<=1+atol
    # Independent actual recurrence and projection for every update.
    for n in range(1,horizon+1):
        g=np.zeros(horizon);g[:n-1]=a[:n-1];g[n-1]=-b[n-1]
        if strong:g+=actual[n-1]
        proposal=actual[n-1]-g/(n if strong else math.sqrt(n));length=math.sqrt(math.fsum(float(x*x) for x in proposal));proposal/=max(1.0,length)
        assert same(proposal,actual[n])
    vals=np.array([value(v,a,b,strong) for v in actual]);assert same(vals,z[key+'_values'])
    curve=next(c for c in d['curves'] if c['key']==key);assert same(vals,curve['objective_by_update'])
    h=np.tril(np.ones((horizon+1,horizon)),k=-1)*a
    for i in range(horizon):h[i,i]=-b[i]
    ids=list(range(min(32,horizon+1)))+[horizon]
    dense=(h@actual[ids].T).max(axis=0)
    if strong:dense+=.5*np.sum(actual[ids]**2,axis=1)
    assert same(dense,vals[ids]);dense_points+=len(ids)
    if not strong:
        for t in range(1,horizon+1):
            assert vals[t]-vals[t-1]+atol>=1/(64*math.sqrt(horizon)*(horizon-t+1));monotonic_checks+=1
    cases=[c for c in d['cases'] if c['trajectory_key']==key]
    stops=sorted({n for p in spec['stop_powers'] for off in spec['stop_offsets'] if 8<=(n:=p+off)<=horizon}|{horizon});assert [c['N'] for c in cases]==stops
    for case in cases:
        n=case['N'];history=actual[1:n+1];start=2**(n//2).bit_length()//2
        references={'last':history[-1], 'uniform_all':np.array([math.fsum(float(v[j]) for v in history)/n for j in range(horizon)])}
        intervals={'last':(n,n,1),'uniform_all':(1,n,n)}
        for name,k in [('half',(n+1)//2),('quarter',(n+3)//4),('sqrt',math.ceil(math.sqrt(n))),('matched_checkpoint',n-start)]:
            references[name]=np.array([math.fsum(float(v[j]) for v in history[-k:])/k for j in range(horizon)]);intervals[name]=(n-k+1,n,k)
        references['checkpoint_half']=references['matched_checkpoint'];intervals['checkpoint_half']=intervals['matched_checkpoint']
        for name,weights in [('linear_all',list(range(1,n+1))),('ema_09',[.9**(n-1-i) for i in range(n)])]:
            total=math.fsum(weights);references[name]=np.array([math.fsum(float(v[j])*w for v,w in zip(history,weights))/total for j in range(horizon)]);intervals[name]=(1,n,n)
        best=int(np.argmin(vals[1:n+1]));references['best_produced_oracle']=history[best];intervals['best_produced_oracle']=(best+1,best+1,1)
        assert list(case['methods'])==spec['methods']
        for name,row in case['methods'].items():
            point=z[row['vector_key']];ref=references[name];assert same(point,ref),(case['id'],name,'point')
            v=value(ref,a,b,strong);assert same(v,row['objective_gap']);assert same(np.linalg.norm(ref),row['norm'])
            first,last,num=intervals[name];assert (row['start_produced_index'],row['end_produced_index'],row['points_in_support'])==(first,last,num)
            k=n-first+1;assert row['k_for_final_horizon_lower_bound']==k
            bound=math.log(horizon/k)/(4*horizon if strong else 32*math.sqrt(horizon)) if n==horizon else None
            assert row['source_suffix_lower_bound']==bound
            if bound is not None:assert v+atol>=bound;source_bound_checks+=1
        state=case['methods']['checkpoint_half']['retained_state'];latest=2**(n.bit_length()-1)
        assert state['snapshot_times']==[latest//2,latest] and state['aggregate_vectors']==3 and state['aggregate_bytes_float64']==3*horizon*8 and state['current_iterate_vectors']==1
        left=z[case['methods']['checkpoint_half']['vector_key']];right=z[case['methods']['matched_checkpoint']['vector_key']]
        coord=float(np.max(abs(left-right)));obj=abs(case['methods']['checkpoint_half']['objective_gap']-case['methods']['matched_checkpoint']['objective_gap'])
        assert coord==case['matched_max_coordinate_difference'] and obj==case['matched_objective_difference']
        assert coord<=spec['matched_coordinate_atol'] and obj<=spec['matched_objective_atol']
        delta=case['methods']['checkpoint_half']['objective_gap']-case['methods']['half']['objective_gap'];assert delta==case['checkpoint_minus_half_gap']
summary=json.loads((O/'summary.json').read_text());assert len(d['cases'])==174 and summary['method_outputs']==1740 and summary['total_gradient_updates']==4032
for label,rows in [('primary_checkpoint_vs_half',[c for c in d['cases'] if c['N']==c['T']]),('all_cases_checkpoint_vs_half',d['cases'])]:
    tol=spec['descriptive_quality_tie_atol'];outcomes={'better':sum(c['checkpoint_minus_half_gap'] < -tol for c in rows),'tie':sum(abs(c['checkpoint_minus_half_gap'])<=tol for c in rows),'worse':sum(c['checkpoint_minus_half_gap'] > tol for c in rows)};assert summary[label]==outcomes
for name,sha in json.loads((O/'TERMINAL.json').read_text())['files'].items():assert hashlib.sha256((O/name).read_bytes()).hexdigest()==sha
print(json.dumps({'passed':True,'cases':174,'method_outputs':1740,'source_updates_checked':4032,'dense_facet_points':dense_points,'source_suffix_bound_checks':source_bound_checks,'lipschitz_monotonic_checks':monotonic_checks,'max_closed_form_coordinate_difference':max_point_difference,'independent_no_model_import':True},indent=2))
