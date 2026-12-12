from pathlib import Path
import hashlib,json
import numpy as np
R=Path(__file__).resolve().parents[1];W=R/'website'
seal=json.loads((R/'EVIDENCE_SEAL.json').read_text())
for p,h in seal.items():assert hashlib.sha256((R/p).read_bytes()).hexdigest()==h,p
index=json.loads((W/'index.json').read_text());pin=json.loads((W/'index-pin.json').read_text());assert hashlib.sha256((W/'index.json').read_bytes()).hexdigest()==pin['sha256']
count=0;values=0
for key,folder,inputs in [('original','native-main','INPUTS.json'),('holdout','holdout-native','HOLDOUT_INPUTS.json')]:
 source=json.loads((R/'results'/folder/'records.json').read_text());raw=np.load(R/'results'/folder/'fixed-traces.npy',mmap_mode='r');graphs=json.loads((R/inputs).read_text())['graphs'];assert index['datasets'][key]['summary']==json.loads((R/'results'/folder/'summary.json').read_text())
 for meta in index['datasets'][key]['graphs']:
  b=(W/meta['file']).read_bytes();assert hashlib.sha256(b).hexdigest()==meta['sha256'];g=json.loads(b);assert g['graph']==graphs[meta['id']]
  for r in g['cases']:
   assert {k:v for k,v in r.items() if k!='fixed_trace'}==source[r['id']]
   assert np.array_equal(np.array(r['fixed_trace']),raw[r['id'],:r['n'],::10]);values+=r['n']*101;count+=1
assert count==1152
print('All1152projected cases,',values,'exact phase values and144graph hashes match;',len(seal),'scientific seals unchanged')
