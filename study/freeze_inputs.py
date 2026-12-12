from pathlib import Path
import itertools,json,hashlib
import numpy as np
R=Path(__file__).resolve().parents[1]
def edges(n,mask):return [list(e) for k,e in enumerate(itertools.combinations(range(n),2)) if mask>>k&1]
def connected(n,ee):
 seen={0}
 while True:
  nxt=seen|{v for a,b in ee for u,v in [(a,b),(b,a)] if u in seen}
  if nxt==seen:return len(seen)==n
  seen=nxt
candidates=[m for m in range(1<<15) if connected(6,edges(6,m))];candidates.sort(key=lambda m:hashlib.sha256(('ark-cut-v1:'+str(m)).encode()).hexdigest())
graphs=[{'n':4,'mask':m,'edges':edges(4,m)} for m in range(64)]+[{'n':6,'mask':m,'edges':edges(6,m)} for m in candidates[:48]]
for i,g in enumerate(graphs):g['id']=i;g['initial_states']=[np.random.default_rng(20261213+i*4+s).uniform(-1,1,g['n']).tolist() for s in range(4)]
(R/'INPUTS.json').write_text(json.dumps({'source_revision':'b7c92449685b4e4be2abc4f50157dd766304ccf2','graphs':graphs,'offset_rstd':[0,.01],'starts_per_graph':4,'cases':896},indent=2)+'\n')
print('Frozen',len(graphs),'graphs and448starts;896cases. No model or scoring executed.')
