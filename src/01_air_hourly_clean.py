"""步骤01：读取三个年度空气质量压缩包，匹配303城，检查小时键、别名与负值。
依据2026-11-01原始process_air303.py拆分；不插补。
"""
from common import *
import csv,io,re,hashlib,zipfile
from collections import Counter,defaultdict
meta=registry().rename(columns={'新编号':'city_no','城市':'city_name'})
names=[str(n).removesuffix('市') for n in meta.city_name]
aliases={'铜仁':['铜仁地区','铜仁'],'海东':['海东地区','海东'],'那曲':['那曲地区','那曲'],
         '吐鲁番':['吐鲁番地区','吐鲁番'],'哈密':['哈密地区','哈密'],'临夏':['临夏州','临夏回族自治州'],
         '玉树':['玉树州','玉树藏族自治州'],'阿克苏':['阿克苏地区','阿克苏'],
         '恩施州':['恩施州','恩施土家族苗族自治州']}
candidates=[aliases.get(n,[n]) for n in names]
dates=pd.date_range('2020-01-01','2022-12-31');nc=len(meta);kinds=['PM2.5','PM10','SO2','NO2','CO','O3']
arr=np.full((len(dates),24,nc,6),np.nan,dtype=np.float64)
presence=np.zeros((len(dates),nc),dtype=bool)
matched_names=[Counter() for _ in range(nc)]
zips={};zipdates={};sourceinfo=[];ignored=[]
for year in [2020,2021,2022]:
    file=path('air_zip_dir')/f'城市_{year}0101-{year}1231.zip'
    z=zipfile.ZipFile(file);zips[year]=z;lookup={}
    for info in z.infolist():
        base=Path(info.filename).name
        if info.is_dir():continue
        if info.filename.startswith('__MACOSX') or base.startswith('._'):
            ignored.append([file.name,base,'macOS资源文件，不是观测数据']);continue
        m=re.fullmatch(r'china_cities_(\d{8})\.csv',base)
        if not m:continue
        ds=m.group(1)
        if ds in lookup:
            assert z.read(lookup[ds])==z.read(info),('Conflicting duplicate date file',file.name,ds)
            ignored.append([file.name,base,'内容相同的重复文件']);continue
        lookup[ds]=info
    assert set(lookup)=={d.strftime('%Y%m%d') for d in dates if d.year==year}
    zipdates[year]=lookup
    with file.open('rb') as f:sha=hashlib.file_digest(f,'sha256').hexdigest()
    sourceinfo.append([file.name,len(lookup),sha])

patterns=Counter();raw_audit=[];bad=[];dedups=[]
for di,dt in enumerate(dates):
    info=zipdates[dt.year][dt.strftime('%Y%m%d')]
    b=zips[dt.year].read(info)  # ZipFile verifies each decompressed file CRC.
    h=next(csv.reader(io.StringIO(b.decode('utf-8-sig'))))
    assert len(h)==len(set(h)),('Duplicate columns',info.filename)
    df=pd.read_csv(io.BytesIO(b));assert list(df.columns[:3])==['date','hour','type']
    assert (df.date==int(dt.strftime('%Y%m%d'))).all() and df.hour.isin(range(24)).all()
    duplicate=df.duplicated(['date','hour','type'],keep=False)
    if duplicate.any():
        for key,g in df[duplicate].groupby(['date','hour','type']):
            assert all(g.iloc[0].equals(g.iloc[j]) for j in range(1,len(g))),('Conflicting records',dt,key)
        n=int(df.duplicated(['date','hour','type']).sum());dedups.append([dt.strftime('%Y-%m-%d'),n])
        df=df.drop_duplicates(['date','hour','type'])
    header=tuple(df.columns);patterns[header]+=1
    citycols=df.columns[3:].tolist()
    chosen=[(ci,[c for c in cs if c in citycols]) for ci,cs in enumerate(candidates)]
    chosen=[(i,cs) for i,cs in chosen if cs]
    cis=np.array([i for i,cs in chosen]);presence[di,cis]=True
    for i,cs in chosen:matched_names[i].update(cs)
    raw=df.iloc[:,3:]
    vals=raw.apply(pd.to_numeric,errors='coerce').to_numpy(dtype=float)
    assert not (raw.notna().to_numpy()&np.isnan(vals)).any(),('non numeric',info.filename)
    assert not np.isinf(vals).any(),('infinite',info.filename)
    negatives=vals<0
    if negatives.any():
        for ri,ci in zip(*np.where(negatives)):
            bad.append([dt.strftime('%Y-%m-%d'),int(df.iloc[ri]['hour']),df.iloc[ri]['type'],citycols[ci],float(vals[ri,ci]),'负浓度保留原始记录，本次按无效小时处理'])
        vals[negatives]=np.nan
    pcols=np.array([citycols.index(cs[0]) for i,cs in chosen])
    for ki,k in enumerate(kinds):
        sub=np.full((24,nc),np.nan)
        rows=df.index[df.type==k].to_numpy();hours=df.loc[rows,'hour'].to_numpy(dtype=int)
        sub[np.ix_(hours,cis)]=vals[np.ix_(rows,pcols)]
        for ci,cs in chosen:
            for c in cs[1:]:
                v=vals[rows,citycols.index(c)];old=sub[hours,ci]
                both=np.isfinite(old)&np.isfinite(v)
                assert (old[both]==v[both]).all(),('Alias conflict',dt,k,ci,cs)
                sub[hours,ci]=np.where(np.isfinite(old),old,v)
        arr[di,:,:,ki]=sub
    raw_audit.append([dt.strftime('%Y-%m-%d'),len(df),len(citycols),len(cis),int(df.hour.nunique()),int(df.type.nunique()),0])
    if (di+1)%180==0:print('READ_DAYS',di+1,'/',len(dates),flush=True)


for z in zips.values(): z.close()
np.savez_compressed(WORK/'air_hourly.npz',arr=arr,presence=presence)
(WORK/'air_input_audit.json').write_text(json.dumps({'sources':sourceinfo,'ignored':ignored,'negative_values':bad,'duplicates':dedups,'city_matches':[dict(x) for x in matched_names]},ensure_ascii=False,indent=2))
print('步骤01完成：1096天、303城、6种污染物；尚未汇总为日值。')
