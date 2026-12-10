"""步骤03：整理已经人工核验的病例终版；并非直接从DXY原始表重建病例。
去除无日期行；同日重复仅在字段一致/互补时合并；保留负新增并记录。
"""
from common import *
cases=pd.read_csv(INPUT/'cases_snapshot.csv.gz',parse_dates=['updateTime'])
assert set(cases.城市名)==set(registry().城市)
save(cases[cases.updateTime.isna()],'cases_without_date.csv')
valid=cases[cases.updateTime.notna()].copy()
assert (valid.updateTime==valid.updateTime.dt.normalize()).all()
clean=[];duplicates=[]
for (city,dt),g in valid.groupby(['城市名','updateTime'],sort=False):
    row=g.iloc[0].to_dict()
    if len(g)>1:
        for c in ['省名','省编码','城市编码','城市累计确诊','每日新增病例']:
            values=g[c].dropna().unique()
            assert len(values)<=1,('同日记录冲突',city,dt,c,values)
            row[c]=values[0] if len(values) else np.nan
        duplicates.append([city,dt,len(g)])
    clean.append(row)
out=pd.DataFrame(clean)
assert not out.duplicated(['城市名','updateTime']).any()
save(out,'cases_clean.csv.gz')
save(out[out['每日新增病例']<0],'negative_new_cases.csv')
save(pd.DataFrame(duplicates,columns=['城市','日期','原始行数']),'case_duplicate_groups.csv')
print('步骤03完成',out.shape,'；未再次差分、插补或将负值置零。')
