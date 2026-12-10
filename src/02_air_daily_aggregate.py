"""步骤02：01时至次日00时归日，计算五种日均浓度及O3日最大8小时均值。
五种污染物≥20有效小时；O3窗口≥6有效小时，每日≥14有效窗口。
"""
from common import *
meta=registry().rename(columns={'新编号':'city_no','城市':'city_name'})
dates=pd.date_range('2020-01-01','2022-12-31'); nc=len(meta)
arr=np.load(WORK/'air_hourly.npz')['arr']
# End-of-hour convention: natural day 01--24, including next date hour 00.
next0=np.concatenate([arr[1:,0:1],np.full((1,1,nc,6),np.nan)],axis=0)
day=np.concatenate([arr[:,1:],next0],axis=1)
nvalid=np.isfinite(day).sum(axis=1)
means=np.divide(np.nansum(day,axis=1),nvalid,out=np.full((1096,nc,6),np.nan),where=nvalid>=20)
oz=day[:,:,:,5]
windows=np.lib.stride_tricks.sliding_window_view(oz,8,axis=1)
wn=np.isfinite(windows).sum(axis=-1)
wm=np.divide(np.nansum(windows,axis=-1),wn,out=np.full(wn.shape,np.nan),where=wn>=6)
validwins=np.isfinite(wm).sum(axis=1)
mda=np.max(np.where(np.isfinite(wm),wm,-np.inf),axis=1)
mda[validwins<14]=np.nan
assert not np.isinf(mda).any()
cols=['pm25_daily_mean_ug_m3','pm10_daily_mean_ug_m3','so2_daily_mean_ug_m3','no2_daily_mean_ug_m3','co_daily_mean_mg_m3','o3_daily_max_8h_ug_m3']
out=pd.DataFrame({'city_no':np.tile(meta.city_no,len(dates)),
                  'city_name':np.tile(meta.city_name,len(dates)),
                  'date':np.repeat(dates.strftime('%Y-%m-%d'),nc)})
for ki,col in enumerate(cols):out[col]=(means[:,:,ki] if ki<5 else mda).ravel()
for ki,k in enumerate(['pm25','pm10','so2','no2','co','o3']):out[k+'_valid_hours']=nvalid[:,:,ki].ravel()
out['o3_valid_8h_windows']=validwins.ravel()
out=out.sort_values(['city_no','date']).reset_index(drop=True)
assert len(out)==303*1096 and not out.duplicated(['city_no','date']).any()
assert set(out.city_name)==set(meta.city_name) and (out.groupby('city_no').size()==1096).all()
for ki,col in enumerate(cols[:5]):
    assert np.array_equal(out[col].notna().to_numpy(),out[['pm25','pm10','so2','no2','co'][ki]+'_valid_hours'].ge(20).to_numpy())
assert np.array_equal(out[cols[5]].notna().to_numpy(),out.o3_valid_8h_windows.ge(14).to_numpy())


save(out,'air_daily.csv.gz')
print('步骤02完成',out.shape)
