"""Rules from Lemma 20 of the author's thesis (Simecek, 2007).

ii, iii_corrected and iv are rows 7, 8 and 9 of Table 2 of the paper; the
classification uses only these three.
"""
import json,itertools as it
from catalogue import ROOT,bit,labels

def violations(m):
 out=[]
 for a,b,c,d in it.permutations(range(4)):
  def h(i,j,*K):return bool(m&bit(i,j,sum(1<<k for k in K)))
  rules={
   'i':(h(a,b,c,d) and h(a,b,c) and h(a,d) and h(c,d),
        (h(a,d,c) and h(c,d,a)) or h(b,d)),
   'ii':(h(a,b,c,d) and h(a,b,c) and h(a,d) and h(b,d),
        (h(a,d,b) and h(b,d,a)) or h(c,d)),
   'iii_corrected':(h(a,b,c,d) and h(a,b) and h(b,c) and h(c,d) and h(a,d),
        (h(a,d,c) and h(c,d,a)) or (h(b,c,d) and h(c,d,b))),
   'iv':(h(a,b,c,d) and h(a,d,b) and h(c,d,b),
        (h(b,c) and h(c,d) and h(b,c,d)) or h(a,b,c)),
   'v':(h(a,b,c,d) and h(a,b) and h(b,c) and h(b,d) and h(a,b,c) and h(b,c,a),
        h(a,d) or h(a,c) or h(c,d) or h(a,d,c) or (h(a,b,d) and h(b,d,a)))
  }
  for name,(prem,conc) in rules.items():
   if prem and not conc:out.append({'rule':name,'a':a+1,'b':b+1,'c':c+1,'d':d+1})
 return out

