import itertools
from gen_lib import PMH, run, seqs
# two months, volumes in units
a=[5,0]; p=[5,0]; r=[2,6]; I=5; D=6
print('PMH',PMH(a,p,r,I,D))
outs=seqs([0,0],r,D); ins=seqs(a,p,I); print(ins,outs)
for S0,K in ((1,6),(0,6),(1,5),(6,6),(1,9)): print(S0,K,run(S0,K,0,ins,outs))
# single series (5,0),(2,4): sequent peak over that series
x=[2-5,4-0]; print('sequent peak of series', max([0]+[sum(x[i:j]) for i in range(3) for j in range(i+1,3)]))
# coarse constant bounds a=0,p=5,r=6
from envelope_core import required_stock as R
print('constant coarse R*',R(6,6,2,0,5,5))
