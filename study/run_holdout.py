"""Frozen native Ark simulation with an actual certificate-stopping wrapper."""
from pathlib import Path
import os,json,math,hashlib
import numpy as np
from native_bridge import build,args,spec,released_decoder
from decisions import cut,decode,improve,oracle,packing
R=Path(__file__).resolve().parents[1]
OUT=Path(os.environ.get('ARK_OUTPUT',str(R/'results/holdout-native')))

def as_cut(edges,bits):return None if bits is None else int(cut(edges,[int(x) for x in bits]))
def summarize(rows):
 def vals(key):return [r[key] for r in rows]
 delta=[r['candidate']['cut']-r['fixed']['cut'] for r in rows]
 return {'cases':len(rows),'certified':sum(r['candidate']['certified'] for r in rows),'initial_greedy_certified':sum(r['initial_greedy']['certified'] for r in rows),'additional_certificates':sum(r['candidate']['certified'] and not r['initial_greedy']['certified'] for r in rows),'fixed_optimal':sum(r['fixed']['cut']==r['oracle'] for r in rows),'candidate_optimal':sum(r['candidate']['cut']==r['oracle'] for r in rows),'initial_greedy_optimal':sum(r['initial_greedy']['cut']==r['oracle'] for r in rows),'candidate_minus_fixed_cut':{'wins':sum(x>0 for x in delta),'ties':sum(x==0 for x in delta),'losses':sum(x<0 for x in delta)},'actual_rhs_evaluations':{'fixed':sum(r['fixed']['nfev'] for r in rows),'candidate':sum(r['candidate']['nfev'] for r in rows)},'false_certificates':sum(r['candidate']['certified'] and r['candidate']['cut']!=r['oracle'] for r in rows),'source_decoder_acceptance_by_lift':{tol:{str(l):sum(r['decoder'][tol][str(l)]['cut'] is not None for r in rows) for l in [-16,0,16]} for tol in ['default','atol0.1','fixed_angular']}}

def main():
 assert not OUT.exists(),f'Refuse to overwrite an existing execution: {OUT}'
 OUT.mkdir(parents=True)
 inputs=json.loads((R/'HOLDOUT_INPUTS.json').read_text());rows=[];release=released_decoder();horizon=5*spec.T
 raw=np.lib.format.open_memmap(OUT/'fixed-traces.npy',mode='w+',dtype='<f8',shape=(256,8,1001));raw[:]=np.nan
 for g in inputs['graphs']:
  upper,cycles=packing(g['n'],g['edges'])
  for offset in inputs['offset_rstd']:
   system,graph,nodes,edge_objects,order=build(g,offset)
   for start_idx,start in enumerate(g['initial_states']):
    case=len(rows);seed=100000+g['id']*4+start_idx
    initial,switches,attrs,offsets=args(system,graph,nodes,edge_objects,start,seed)
    common={'switch_vals':switches,'attr_vals':attrs,'sim_seed':0,'method':'DOP853','rtol':1e-8,'atol':1e-10}
    times=np.linspace(0,horizon,1001)
    sol=system._prog(time_range=[0,horizon],init_states=initial,t_eval=times,**common)
    assert sol.success and np.all(np.isfinite(sol.y)),(case,sol.message)
    trace=sol.y[order];raw[case,:g['n'],:]=trace;raw.flush()
    final=trace[:,-1];fixed_bits=improve(g['edges'],decode(final));initial_bits=improve(g['edges'],decode(start));bits=initial_bits
    state=np.asarray(initial);history=[];nfev=0;certified=cut(g['edges'],bits)==upper
    history.append({'chunk':0,'cycles':0.,'state':list(map(float,start)),'bits':bits.copy(),'cut':int(cut(g['edges'],bits)),'nfev':0})
    if not certified:
     for chunk in range(1,21):
      left=(chunk-1)*horizon/20;right=chunk*horizon/20
      part=system._prog(time_range=[left,right],init_states=state,t_eval=[right],**common)
      assert part.success and np.all(np.isfinite(part.y)),(case,chunk,part.message)
      nfev+=int(part.nfev);state=part.y[:,-1];physical=state[order]
      bits=improve(g['edges'],decode(physical));size=cut(g['edges'],bits);certified=size==upper
      history.append({'chunk':chunk,'cycles':chunk/4,'state':physical.tolist(),'bits':bits.copy(),'cut':int(size),'nfev':int(part.nfev)})
      if certified:break
    dec={}
    for label,tol in [('default',.01),('atol0.1',.1),('fixed_angular',None)]:
     dec[label]={}
     for lift in [-16,0,16]:
      phi=final*np.pi+lift*2*np.pi
      if tol is None:
       distance=np.abs(np.angle(np.exp(1j*2*phi)))/2
       out=decode(phi/np.pi) if np.all(distance<=.1) else None
      else:out=release(phi,atol=tol,rtol=.01)
      dec[label][str(lift)]={'cut':as_cut(g['edges'],out)}
    row={'id':case,'graph_id':g['id'],'n':g['n'],'mask':g['mask'],'start_id':start_idx,'offset_rstd':offset,'offset_seed':seed,'sampled_offsets':offsets,'initial_state':start,'upper_bound':upper,'cycles':cycles,'oracle':oracle(g['n'],g['edges']),'fixed':{'bits':fixed_bits,'cut':int(cut(g['edges'],fixed_bits)),'nfev':int(sol.nfev),'final_state':final.tolist()},'initial_greedy':{'bits':initial_bits,'cut':int(cut(g['edges'],initial_bits)),'certified':cut(g['edges'],initial_bits)==upper},'candidate':{'bits':bits,'cut':int(cut(g['edges'],bits)),'certified':bool(certified),'nfev':nfev,'cycles':history[-1]['cycles'],'history':history},'decoder':dec}
    best=max(history,key=lambda h:h["cut"]);row["guarded"]={"bits":best["bits"],"cut":best["cut"],"selected_chunk":best["chunk"],"nfev":nfev,"certified":bool(certified)}
    rows.append(row)
    with (OUT/'journal.jsonl').open('a') as f:f.write(json.dumps(row,allow_nan=False)+'\n')
   print('Recorded',len(rows),'/256 cases',flush=True)
 raw.flush();summary=summarize(rows)
 summary["guarded_optimal"]=sum(r["guarded"]["cut"]==r["oracle"] for r in rows)
 summary["guarded_comparisons"]={name:{"wins":sum(r["guarded"]["cut"]>r[name]["cut"] for r in rows),"ties":sum(r["guarded"]["cut"]==r[name]["cut"] for r in rows),"losses":sum(r["guarded"]["cut"]<r[name]["cut"] for r in rows)} for name in ["fixed","initial_greedy","candidate"]}
 (OUT/'records.json').write_text(json.dumps(rows,indent=2)+'\n');(OUT/'summary.json').write_text(json.dumps(summary,indent=2)+'\n')
 (OUT/'COMPLETE.json').write_text(json.dumps({'cases':len(rows),'complete':len(rows)==256,'inputs_sha256':hashlib.sha256((R/'HOLDOUT_INPUTS.json').read_bytes()).hexdigest()},indent=2)+'\n')
 print(json.dumps(summary,indent=2),flush=True)
if __name__=='__main__':main()
