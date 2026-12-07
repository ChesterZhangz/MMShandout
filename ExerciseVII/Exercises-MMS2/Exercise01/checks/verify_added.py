"""Exact independent enumeration for newly added short tasks P07-P10."""
from itertools import combinations, permutations, product
SOURCE_IDS=['EVII-M2-01-P07','EVII-M2-01-P08','EVII-M2-01-P09','EVII-M2-01-P10']
passed=0
def check(value,message):
    global passed
    assert value,message
    passed+=1
check(sum(0 in team for team in combinations(range(5),3))==6,'P07 must include Jia')
check(sum(p[0]<4 and p[-1]<4 for p in permutations(range(6)))==288,'P08 adult endpoints')
check(sum(any(x<4 for x in team) and any(x>=4 for x in team) for k in [2,3] for team in combinations(range(8),k))==64,'P09 both course types')
results=list(product(range(4),repeat=3))
check(len(results)==64 and [v==len(results) for v in [6,24,64,81]]==[False,False,True,False],'P10 all assignments and all options')
print(f'Exercise01 added: {passed} checks passed')
