"""Independent finite-cut and cycle-certificate validation, without native Ark imports."""
from pathlib import Path
import json,itertools,hashlib,math
import numpy as np
R=Path(__file__).resolve().parents[1]
def value(edges,bits):return sum(1 for a,b in edges if int(bits[a])!=int(bits[b]))
def main():
 data=json.loads((R/'HOLDOUT_INPUTS.json').read_text());out=R/'results/holdout-native';done=json.loads((out/'COMPLETE.json').read_text());assert done['complete'] and done['cases']==256
 rows=json.loads((out/'records.json').read_text());traces=np.load(out/'fixed-traces.npy',mmap_mode='r');assert len(rows)==256 and traces.shape==(256,8,1001)
 assert done['inputs_sha256']==hashlib.sha256((R/'HOLDOUT_INPUTS.json').read_bytes()).hexdigest();assert len({(r['graph_id'],r['start_id'],r['offset_rstd']) for r in rows})==256
 for index,r in enumerate(rows):
  assert r['id']==index;g=data['graphs'][r['graph_id']];n=g['n'];edges={tuple(e) for e in g['edges']};assert r['n']==n and r['mask']==g['mask'];assert r['initial_state']==g['initial_states'][r['start_id']]
  optimum=max(value(edges,[0]+list(bits)) for bits in itertools.product([0,1],repeat=n-1));assert r['oracle']==optimum
  used=set()
  for c in r['cycles']:
   assert len(c) in [3,5] and len(set(c))==len(c);ee={tuple(sorted(e)) for e in zip(c,c[1:]+c[:1])};assert len(ee)==len(c) and ee<=edges and not used&ee;used|=ee
  assert r['upper_bound']==len(edges)-len(r['cycles']) and optimum<=r['upper_bound']
  for name in ['fixed','initial_greedy','candidate']:
   a=r[name];assert len(a['bits'])==n and all(x in [0,1] for x in a['bits']);assert a['cut']==value(edges,a['bits']);assert a['cut']<=optimum
   if a.get('certified'):assert a['cut']==r['upper_bound']==optimum
  history=r['candidate']['history'];assert [x['chunk'] for x in history]==list(range(len(history)));assert r['candidate']['nfev']==sum(x['nfev'] for x in history)
  for h in history:
   assert h['cut']==value(edges,h['bits']);assert h['cycles']==h['chunk']/4
   if h!=history[-1]:assert h['cut']!=r['upper_bound']
  assert history[-1]['cycles']==r['candidate']['cycles'];assert r['candidate']['certified']==(history[-1]['cut']==r['upper_bound'])
  assert np.array_equal(traces[index,:n,0],np.array(r['initial_state']));assert np.array_equal(traces[index,:n,-1],np.array(r['fixed']['final_state']));assert np.all(np.isnan(traces[index,n:]))
  guard=r['guarded'];assert guard['cut']==max(h['cut'] for h in history)==value(edges,guard['bits']);assert guard['cut']>=r['initial_greedy']['cut'];assert guard['nfev']==r['candidate']['nfev'];assert guard['cut']==next(h['cut'] for h in history if h['chunk']==guard['selected_chunk'])
  assert len(r['sampled_offsets'])==len(edges)
  if r['offset_rstd']==0:assert all(v==0 for v in r['sampled_offsets'])
  angular=[r['decoder']['fixed_angular'][str(l)]['cut'] for l in [-16,0,16]];assert len(set(angular))==1,(index,angular)
 print('All256cases, exactcutoptima, odd-cyclecertificates, chunk/RHScounts, traceendpoints and invariantdecoder pass')
if __name__=='__main__':main()
