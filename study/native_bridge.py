"""Load the separately fetched pinned implementation. No upstream source is redistributed."""
from pathlib import Path
import os,sys,ast,hashlib,json
os.environ['JAX_PLATFORMS']='cpu'
os.environ['OPENBLAS_NUM_THREADS']='1'
R=Path(__file__).resolve().parents[1];UP=R/'sources/upstream'
for p,h in json.loads((R/'SOURCE_HASHES.json').read_text()).items():assert hashlib.sha256((UP/p).read_bytes()).hexdigest()==h,p
sys.path.insert(0,str(UP));sys.path.insert(0,str(UP/'examples/obc'))
import numpy as np
import spec
from ark.ark import Ark
from ark.cdg.cdg import CDG
from ark.specification.cdg_types import CDGType

def released_decoder():
 tree=ast.parse((UP/'examples/obc/max_cut.py').read_text());n=next(x for x in tree.body if isinstance(x,ast.FunctionDef) and x.name=='phase_to_assignment')
 ns={'np':np,'ATOL':.01,'RTOL':.01};exec(compile(ast.fix_missing_locations(ast.Module(body=[n],type_ignores=[])),'released-phase-decoder','exec'),ns);return ns['phase_to_assignment']

def build(g,offset):
 Osc=spec.Osc;cp=spec.Coupling if offset==0 else spec.Coupling_offset
 if offset:cp.attr_def['offset'].std=spec.calc_offset_std(offset)
 for t in [spec.Osc,spec.Coupling,spec.Coupling_offset]:t.reset_id()
 nodes=[Osc(lock_fn=spec.locking_fn,osc_fn=spec.coupling_fn) for _ in range(g['n'])];graph=CDG();edge_objects=[]
 for a,b in g['edges']:
  kw={'k':-1.};
  if offset:kw['offset']=0.
  edge=cp(**kw);graph.connect(edge,nodes[a],nodes[b]);edge_objects.append(edge)
 for node in nodes:graph.connect(spec.Coupling(k=1.),node,node)
 system=Ark(cdg_spec=spec.hw_obc_spec);system.compile(graph)
 order=[system._node_mapping[n.name] for n in nodes]
 return system,graph,nodes,edge_objects,order

def args(system,graph,nodes,edges,start,seed):
 graph.initialize_all_states(val=0.)
 data=graph.execution_data(seed=seed);_,sw,attrs=data
 init=system._map_init_state({node.name:[float(value)] for node,value in zip(nodes,start)})
 switches=system._map_switch_val(sw);av=system._map_attr_val(attrs)
 offsets=[float(attrs[e.name].get('offset',0.)) for e in edges]
 return init,switches,av,offsets
