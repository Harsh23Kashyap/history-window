"""Own implementation of the two published finite lower-bound objectives."""
import math
import numpy as np


def parameters(family, horizon):
    denominator = np.arange(horizon, 0, -1, dtype=np.float64)
    a = 1 / ((2 if family == 'strong' else 8) * denominator)
    b = np.ones(horizon) if family == 'strong' else np.sqrt(np.arange(1, horizon+1)) / (2*math.sqrt(horizon))
    return a, b


def scores(point, a, b, strong):
    prefix = np.concatenate(([0.0], np.cumsum(a*point)))
    result = prefix.copy()
    result[:-1] -= b*point
    if strong:
        result += .5*float(point@point)
    return result


def objective(point, a, b, strong):
    return float(scores(point,a,b,strong).max())


def trajectory(family, horizon):
    a,b = parameters(family,horizon)
    points = np.zeros((horizon+1,horizon),dtype=np.float64)
    facets = np.empty(horizon,dtype=np.int64)
    values = np.empty(horizon+1,dtype=np.float64)
    strong = family == 'strong'
    for n in range(horizon):
        point=points[n]
        active=scores(point,a,b,strong)
        winner=int(np.argmax(active))
        facets[n]=winner;values[n]=float(active[winner])
        gradient=np.zeros(horizon)
        gradient[:winner]=a[:winner]
        if winner<horizon:
            gradient[winner]=-b[winner]
        if strong:
            gradient+=point
        rate=1/(n+1) if strong else 1/math.sqrt(n+1)
        tentative=point-rate*gradient
        length=float(np.linalg.norm(tentative))
        points[n+1]=tentative/max(1.0,length)
    values[-1]=objective(points[-1],a,b,strong)
    return points,facets,values


class PrefixCheckpoints:
    """Running prefix sum and only the latest two power-of-two snapshots."""
    def __init__(self, dimension):
        self.total=np.zeros(dimension)
        self.latest=None
        self.previous=None
        self.n=0

    def push(self, point):
        self.n+=1
        self.total+=point
        if self.n & (self.n-1) == 0:
            self.previous=self.latest
            self.latest=(self.n,self.total.copy())

    def query(self):
        if self.previous is None:
            raise ValueError('At least two produced points required')
        start,prefix=self.previous
        return (self.total-prefix)/(self.n-start),start

    def state(self):
        snapshots=[s[0] for s in (self.previous,self.latest) if s is not None]
        return {'snapshot_times':snapshots,'aggregate_vectors':1+len(snapshots),
                'aggregate_bytes_float64':self.total.nbytes*(1+len(snapshots)),
                'current_iterate_vectors':1,'output_and_temporary_arrays_excluded':True}


def output_rules(history, values, n, checkpoint):
    produced=history[1:n+1]
    result={}
    def put(name, point, first, last, kind='uniform', count=None):
        result[name]={'point':point,'start_produced_index':first,'end_produced_index':last,
                      'points_in_support':count if count is not None else last-first+1,
                      'weighting':kind,'k_for_final_horizon_lower_bound':n-first+1}
    put('last',produced[-1].copy(),n,n)
    put('uniform_all',produced.mean(axis=0),1,n)
    for name,k in [('half',math.ceil(n/2)),('quarter',math.ceil(n/4)),('sqrt',math.ceil(math.sqrt(n)))]:
        put(name,produced[-k:].mean(axis=0),n-k+1,n)
    weights=np.arange(1,n+1,dtype=np.float64)
    put('linear_all',(produced*weights[:,None]).sum(axis=0)/weights.sum(),1,n,'linear weights j')
    weights=.9**np.arange(n-1,-1,-1)
    put('ema_09',(produced*weights[:,None]).sum(axis=0)/weights.sum(),1,n,'bias-corrected EMA beta0.9')
    point,start=checkpoint.query()
    put('checkpoint_half',point,start+1,n)
    result['checkpoint_half']['retained_state']=checkpoint.state()
    put('matched_checkpoint',produced[start:].mean(axis=0),start+1,n)
    best=int(np.argmin(values[1:n+1]))
    put('best_produced_oracle',produced[best].copy(),best+1,best+1,'privileged exact-objective selection',1)
    return result
