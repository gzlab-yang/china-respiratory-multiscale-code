"""步骤04：从历史建模输入读取迁徙、27项气象、坐标及地域字段，筛选303城和日期。
不重新下载气象/迁徙，不实施气象重采样或新增插补。人口和疫情在后续步骤加入。
"""
from common import *
m=pd.read_csv(INPUT/'model_snapshot.csv.gz',parse_dates=['dataDate'],float_precision='round_trip')
cols=[c for c in HEADERS[:39] if c not in ['每日累计确诊','新增病例']]
parts=[]
for no,city in registry().itertuples(index=False):
    p=m[m.城市==city].copy()
    assert not p.dataDate.duplicated().any(),city
    p=p.set_index('dataDate').reindex(DATES)
    assert p.城市.notna().all(),('原建模表缺少城市日记录',city)
    p.index.name='dataDate'; p=p.reset_index()
    parts.append(p[cols])
out=pd.concat(parts,ignore_index=True)
assert len(out)==303*1094
save(out,'model_calendar.csv.gz')
print('步骤04完成',out.shape)
