"""Independent mathematical OBC integration with a tighter, different SciPy method."""
from pathlib import Path
import json,math
import numpy as np
from scipy.integrate import solve_ivp
R=Path(__file__).resolve().parents[1]
F=795.8e6

def greedy_value(edges,state):
 bits=[int(round(float(x)))%2 for x in state]
 def size(b):return sum(b[a]!=b[c] for a,c in edges)
 while True:
  base=size(bits);choices=[]
  for i in range(len(bits)):
   b=bits.copy();b[i]=1-b[i];choices.append((size(b)-base,-i,b))
  best=max(choices,key=lambda x:x[:2])
  if best[0]<=0:return base
  bits=best[2]
def main():
 out=R/'results/holdout-native';rows=json.loads((out/'records.json').read_text());inputs=json.loads((R/'HOLDOUT_INPUTS.json').read_text());native=np.load(out/'fixed-traces.npy',mmap_mode='r');result=[]
 for r in rows:
  g=inputs['graphs'][r['graph_id']];n=g['n'];edges=g['edges'];offsets=r['sampled_offsets']
  def derivative(t,y):
   dy=-1.2*F*np.sin(2*np.pi*y)
   for (a,b),offset in zip(edges,offsets):
    c=2*F*math.sin(math.pi*(y[a]-y[b]));dy[a]+=c+offset;dy[b]+=-c+offset
   return dy
  sol=solve_ivp(derivative,[0,5/F],r['initial_state'],method='RK45',rtol=1e-10,atol=1e-12,t_eval=np.linspace(0,5/F,1001));assert sol.success
  difference=float(np.max(np.abs(sol.y-native[r['id'],:n])));cut=greedy_value(edges,sol.y[:,-1]);result.append({'id':r['id'],'max_absolute_normalized_phase_difference':difference,'independent_final_greedy_cut':cut,'native_final_greedy_cut':r['fixed']['cut'],'cut_agreement':cut==r['fixed']['cut'],'nfev':sol.nfev})
  if len(result)%112==0:print('Independently integrated',len(result),'/256',flush=True)
 summary={'cases':len(result),'max_absolute_normalized_phase_difference':max(x['max_absolute_normalized_phase_difference'] for x in result),'fixed_cut_disagreements':sum(not x['cut_agreement'] for x in result),'comparison':'native compiled DOP853 rtol1e-8/atol1e-10 versus independently re-expressed RK45 rtol1e-10/atol1e-12','rows':result}
 (R/'results/independent-holdout-dynamics.json').write_text(json.dumps(summary,indent=2)+'\n');print(json.dumps({k:v for k,v in summary.items() if k!='rows'},indent=2),flush=True)
if __name__=='__main__':main()
