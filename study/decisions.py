"""Our cut, local-search and combinatorial certificate routines."""
import itertools
import numpy as np

def cut(edges,bits):return sum(bits[a]!=bits[b] for a,b in edges)
def decode(x):return (np.rint(np.asarray(x)).astype(np.int64)%2).tolist()
def improve(edges,bits):
 bits=list(bits)
 while True:
  gains=[sum((1 if bits[a]==bits[b] else -1) for a,b in edges if i in (a,b)) for i in range(len(bits))]
  best=max(gains,default=0)
  if best<=0:return bits
  i=gains.index(best);bits[i]=1-bits[i]
def oracle(n,edges):return max(cut(edges,(0,)+bits) for bits in itertools.product([0,1],repeat=n-1))
def packing(n,edges):
 ee={tuple(e) for e in edges};used=set();cycles=[]
 for size in [3,5]:
  candidates=[]
  for subset in itertools.combinations(range(n),size):
   for rest in itertools.permutations(subset[1:]):
    c=(subset[0],)+rest
    if c[1]>c[-1]:continue
    ce={tuple(sorted((c[i],c[(i+1)%size]))) for i in range(size)}
    if ce<=ee:candidates.append((c,ce))
  for c,ce in sorted(candidates):
   if not ce&used:cycles.append(list(c));used|=ce
 return len(ee)-len(cycles),cycles
