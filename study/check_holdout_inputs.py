from pathlib import Path
import json,itertools,hashlib
import numpy as np
r=Path(__file__).resolve().parents[1];d=json.loads((r/'HOLDOUT_INPUTS.json').read_text());pairs=list(itertools.combinations(range(8),2));rng=np.random.default_rng(20261214);masks=set()
while len(masks)<512:
 mask=int(rng.integers(0,2**28));adj=[set() for _ in range(8)]
 for j,(a,b) in enumerate(pairs):
  if (mask//(2**j))%2:adj[a].add(b);adj[b].add(a)
 seen={0};stack=[0]
 while stack:
  u=stack.pop()
  for v in adj[u]-seen:seen.add(v);stack.append(v)
 if len(seen)==8:masks.add(mask)
chosen=sorted(masks,key=lambda m:hashlib.sha256(f'ark-cut-guard-v1:{m}'.encode()).hexdigest())[:32]
assert [g['mask'] for g in d['graphs']]==chosen
for i,g in enumerate(d['graphs']):
 assert g['id']==i and g['n']==8 and g['edges']==[list(e) for j,e in enumerate(pairs) if (g['mask']//(2**j))%2]
 for s,x in enumerate(g['initial_states']):assert np.array_equal(x,np.random.default_rng(20261214+i*4+s).uniform(-1,1,8))
assert not any(g['n']==8 for g in json.loads((r/'INPUTS.json').read_text())['graphs'])
print('Independent32heldout8vertexgraphs and128starts match; disjoint from original population')
