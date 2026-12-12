"""Independent graph census and start reconstruction, no native Ark imports."""
from pathlib import Path
import itertools,json,hashlib
import numpy as np
R=Path(__file__).resolve().parents[1]
x=json.loads((R/'INPUTS.json').read_text());gg=x['graphs'];assert len(gg)==112
pairs=list(itertools.combinations(range(6),2));connected=[]
for m in range(32768):
 adjacency=[set() for _ in range(6)]
 for j,(a,b) in enumerate(pairs):
  if m&(1<<j):adjacency[a].add(b);adjacency[b].add(a)
 queue=[0];seen=set(queue)
 while queue:
  u=queue.pop()
  for v in adjacency[u]-seen:seen.add(v);queue.append(v)
 if len(seen)==6:connected.append(m)
selected=sorted(connected,key=lambda m:hashlib.sha256(f'ark-cut-v1:{m}'.encode()).hexdigest())[:48]
assert [g['mask'] for g in gg[:64]]==list(range(64));assert [g['mask'] for g in gg[64:]]==selected
for i,g in enumerate(gg):
 p=list(itertools.combinations(range(g['n']),2));assert g['edges']==[list(e) for j,e in enumerate(p) if (g['mask']//(2**j))%2]
 assert g['id']==i
 for s,start in enumerate(g['initial_states']):assert np.array_equal(start,np.random.default_rng(20261213+i*4+s).uniform(-1,1,g['n']))
print('Independent112graph selection and448frozen starts pass')
