"""通用路径与数据读写；此文件本身不实施清洗。"""
from pathlib import Path
import json
import pandas as pd
import numpy as np
ROOT=Path(__file__).resolve().parent.parent
CONFIG=json.loads((ROOT/'config.json').read_text(encoding='utf-8'))
def path(key):
    p=Path(CONFIG[key]).expanduser()
    return p if p.is_absolute() else (ROOT/p).resolve()
INPUT=path('input_dir'); WORK=path('work_dir'); WORK.mkdir(parents=True,exist_ok=True)
HEADERS=json.loads((ROOT/'src/headers.json').read_text(encoding='utf-8'))
DATES=pd.date_range('2020-01-03','2022-12-31')
def registry():
    r=pd.read_csv(INPUT/'city_registry.csv').sort_values('新编号')
    assert len(r)==303 and r.城市.is_unique and r.新编号.tolist()==list(range(1,304))
    return r
def save(df,name):
    df.to_csv(WORK/name,index=False,encoding='utf-8-sig',date_format='%Y-%m-%d',float_format='%.17g')
def read(name,**kwargs):
    return pd.read_csv(WORK/name,float_precision='round_trip',**kwargs)
