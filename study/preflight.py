from native_bridge import build,args,spec
import numpy as np
s,g,n,e,order=build({'n':4,'edges':[]},0)
x,sw,at,ofs=args(s,g,n,e,[0.,0.,0.,0.],1)
sol=s._prog(time_range=[0,spec.T],init_states=x,switch_vals=sw,attr_vals=at,sim_seed=0,t_eval=[0,spec.T],method='DOP853',rtol=1e-8,atol=1e-10)
assert sol.success and np.array_equal(sol.y,np.zeros((4,2)))
print('Native Ark compiler and SciPy execution preflight passed: zero-state empty graph only, no scored census.')
