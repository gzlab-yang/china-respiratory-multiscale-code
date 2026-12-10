"""步骤06：按城市及日期合并各模块，依照原北京样例排列53列。"""
from common import *
base=read('model_calendar.csv.gz',parse_dates=['dataDate'])
cases=read('cases_clean.csv.gz',parse_dates=['updateTime']).rename(columns={'城市名':'城市','updateTime':'dataDate','城市累计确诊':'每日累计确诊','每日新增病例':'新增病例'})
p=read('population_303.csv')
air=read('air_daily.csv.gz',parse_dates=['date']).rename(columns={'city_name':'城市','date':'dataDate'})
for city,g in cases.groupby('城市'):
    assert g['省名'].dropna().unique().tolist()==base.loc[base.城市==city,'所属省份'].dropna().unique().tolist(),city
casecols=['城市','dataDate','每日累计确诊','新增病例']
out=base.merge(cases[casecols],on=['城市','dataDate'],how='left',validate='one_to_one')
out=out.merge(p[['城市','resident_population_2020']].rename(columns={'resident_population_2020':'城市人口'}),on='城市',how='left',validate='many_to_one')
out=out.merge(air[['城市','dataDate']+HEADERS[40:]],on=['城市','dataDate'],how='left',validate='one_to_one')
out=out[HEADERS]
assert len(out)==303*1094 and not out.duplicated(['城市','dataDate']).any()
save(out,'city_daily_merged.csv.gz')
print('步骤06完成',out.shape,'；不重算新增、不把空值改成零、不把GDP展开为城市日值。')
