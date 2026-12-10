"""步骤05：人口快照按城市一对一关联；保留七普固定基线和原核验状态。"""
from common import *
p=pd.read_csv(INPUT/'population_snapshot.csv')
assert p.城市.is_unique
out=registry().merge(p,on='城市',how='left',validate='one_to_one',suffixes=('','_原表'))
v=out.resident_population_2020
assert v.notna().all() and (v>0).all() and (v%1==0).all()
save(out,'population_303.csv')
print('步骤05完成：303城人口基线；没有重新核验官方人口资料。')
