from pathlib import Path
import hashlib,json
import numpy as np
R=Path(__file__).resolve().parents[1];W=R/'website';(W/'cases').mkdir(parents=True,exist_ok=True)
index={'source_revision':'b7c92449685b4e4be2abc4f50157dd766304ccf2','trace_indices':list(range(0,1001,10)),'datasets':{}}
for key,folder,input_name in [('original','native-main','INPUTS.json'),('holdout','holdout-native','HOLDOUT_INPUTS.json')]:
 rows=json.loads((R/'results'/folder/'records.json').read_text());traces=np.load(R/'results'/folder/'fixed-traces.npy',mmap_mode='r');graphs=json.loads((R/input_name).read_text())['graphs'];info={'summary':json.loads((R/'results'/folder/'summary.json').read_text()),'graphs':[]}
 for g in graphs:
  cases=[dict(r) for r in rows if r['graph_id']==g['id']]
  for r in cases:r['fixed_trace']=traces[r['id'],:r['n'],::10].tolist()
  obj={'graph':g,'cases':cases};body=(json.dumps(obj,separators=(',',':'))+'\n').encode();file=f'cases/{key}-{g["id"]:03d}.json';(W/file).write_bytes(body)
  info['graphs'].append({'id':g['id'],'n':g['n'],'mask':g['mask'],'file':file,'sha256':hashlib.sha256(body).hexdigest()})
 index['datasets'][key]=info
body=(json.dumps(index,separators=(',',':'))+'\n').encode();(W/'index.json').write_bytes(body);(W/'index-pin.json').write_text(json.dumps({'sha256':hashlib.sha256(body).hexdigest()})+'\n')
print('Projected144lazy graph groups/1152cases/101exact saved checkpoints per fixed trace; no upstream implementation redistributed')
