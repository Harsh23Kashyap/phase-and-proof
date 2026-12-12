"""Independently reconstruct deterministic greedy policies, decoders and summary totals."""
from pathlib import Path
import itertools,json,math
import numpy as np
R=Path(__file__).resolve().parents[1]
def count(edges,bits):return sum(1 for a,b in edges if bits[a]!=bits[b])
def local(edges,state):
 bits=[int(np.rint(v))%2 for v in state]
 while True:
  scored=[]
  for i in range(len(bits)):
   b=bits.copy();b[i]^=1;scored.append((count(edges,b),-i,b))
  best=max(scored,key=lambda t:t[:2])
  if best[0]<=count(edges,bits):return bits
  bits=best[2]
def check(out_name,input_name,holdout):
 out=R/'results'/out_name;rows=json.loads((out/'records.json').read_text());summ=json.loads((out/'summary.json').read_text());graphs=json.loads((R/input_name).read_text())['graphs']
 for row in rows:
  edges=graphs[row['graph_id']]['edges']
  assert local(edges,row['initial_state'])==row['initial_greedy']['bits']
  assert local(edges,row['fixed']['final_state'])==row['fixed']['bits']
  history=row['candidate']['history']
  for h in history:assert local(edges,h['state'])==h['bits']
  assert row['candidate']['bits']==history[-1]['bits']
  if holdout:
   best=min(history,key=lambda h:(-h['cut'],h['chunk']));assert row['guarded']['bits']==best['bits'] and row['guarded']['selected_chunk']==best['chunk']
  for lift in [-16,0,16]:
   phi=np.array(row['fixed']['final_state'])*np.pi+lift*2*np.pi;rounded=np.rint(phi/np.pi);nearest=rounded*np.pi;bits=(rounded.astype(np.int64)%2).tolist()
   for key,tol in [('default',.01),('atol0.1',.1)]:
    accepted=all(abs(x-y)<=tol+.01*abs(y) for x,y in zip(phi,nearest));expected=count(edges,bits) if accepted else None;assert row['decoder'][key][str(lift)]['cut']==expected
   distances=np.abs(phi-nearest);expected=count(edges,bits) if np.all(distances<=.1) else None;assert row['decoder']['fixed_angular'][str(lift)]['cut']==expected
 expected={'cases':len(rows),'certified':sum(r['candidate']['certified'] for r in rows),'initial_greedy_certified':sum(r['initial_greedy']['certified'] for r in rows),'additional_certificates':sum(r['candidate']['certified'] and not r['initial_greedy']['certified'] for r in rows),'fixed_optimal':sum(r['fixed']['cut']==r['oracle'] for r in rows),'candidate_optimal':sum(r['candidate']['cut']==r['oracle'] for r in rows),'initial_greedy_optimal':sum(r['initial_greedy']['cut']==r['oracle'] for r in rows),'candidate_minus_fixed_cut':{key:sum(compare(r['candidate']['cut'],r['fixed']['cut']) for r in rows) for key,compare in [('wins',lambda a,b:a>b),('ties',lambda a,b:a==b),('losses',lambda a,b:a<b)]},'actual_rhs_evaluations':{arm:sum(r[arm]['nfev'] for r in rows) for arm in ['fixed','candidate']},'false_certificates':sum(r['candidate']['certified'] and r['candidate']['cut']!=r['oracle'] for r in rows),'source_decoder_acceptance_by_lift':{key:{str(l):sum(r['decoder'][key][str(l)]['cut'] is not None for r in rows) for l in [-16,0,16]} for key in ['default','atol0.1','fixed_angular']}}
 if holdout:
  expected['guarded_optimal']=sum(r['guarded']['cut']==r['oracle'] for r in rows)
  expected['guarded_comparisons']={arm:{key:sum(compare(r['guarded']['cut'],r[arm]['cut']) for r in rows) for key,compare in [('wins',lambda a,b:a>b),('ties',lambda a,b:a==b),('losses',lambda a,b:a<b)]} for arm in ['fixed','initial_greedy','candidate']}
 assert summ==expected
 return {'cases':len(rows),'initial_greedy_regressions':[r['id'] for r in rows if r['candidate']['cut']<r['initial_greedy']['cut']],'greedy_policy_and_decoder_reconstruction':True,'all_summary_fields_recomputed':True}
a=check('native-main','INPUTS.json',False);b=check('holdout-native','HOLDOUT_INPUTS.json',True)
(R/'results/policy-audit.json').write_text(json.dumps({'original':a,'holdout':b},indent=2)+'\n');print('Independent greedy paths, all lifted decoders and all summary fields pass for',a['cases']+b['cases'],'cases')
