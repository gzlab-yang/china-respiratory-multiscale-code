"""步骤08：将重建结果与用户上传的303城成品逐值比较。
比较缺失位置、日期、文字及数值；数值容差rtol=1e-13,atol=1e-10。
"""
from common import *
from openpyxl import load_workbook
import argparse
parser=argparse.ArgumentParser();parser.add_argument('--reference-dir');args=parser.parse_args()
ref=Path(args.reference_dir) if args.reference_dir else path('reference_dir')
out=read('city_daily_merged.csv.gz',parse_dates=['dataDate'])
reports=[]
for no,city in registry().itertuples(index=False):
    file=ref/f'{no:03d}_{city}.xlsx'
    w=load_workbook(file,read_only=True,data_only=True);it=w.active.iter_rows(values_only=True)
    assert list(next(it))==HEADERS,file
    rows=[r for r in it if r[0] is not None];w.close()
    actual=pd.DataFrame(rows,columns=HEADERS);expected=out[out.城市==city].reset_index(drop=True)
    assert len(actual)==1094
    actual.dataDate=pd.to_datetime(actual.dataDate)
    for c in HEADERS:
        a=actual[c];b=expected[c]
        assert np.array_equal(a.isna(),b.isna()),(city,c,'缺失位置')
        if c=='dataDate':assert a.equals(b),(city,c)
        elif c in HEADERS[1:5]:assert a.fillna('').astype(str).equals(b.fillna('').astype(str)),(city,c)
        else:np.testing.assert_allclose(a.astype(float),b.astype(float),rtol=1e-13,atol=1e-10,equal_nan=True,err_msg=f'{city}:{c}')
    reports.append([no,city,1094,53,'全部一致'])
    if no%50==0:print('已核验',no,flush=True)
save(pd.DataFrame(reports,columns=['新编号','城市','行数','列数','逐值核验']),'verification.csv')
print('全部303城核验完成。')
