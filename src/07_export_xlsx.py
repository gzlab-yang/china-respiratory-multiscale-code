"""步骤07：可移植的XLSX导出实现；与原JS导出器不同，数据和表头相同。
可选 --cities 1 303 仅导出指定新编号；默认导出全部303城。不会覆盖原始数据。
"""
from common import *
import argparse
from openpyxl import Workbook
from openpyxl.styles import Border,Side,Font,Alignment
from openpyxl.cell import WriteOnlyCell
from openpyxl.utils import get_column_letter
parser=argparse.ArgumentParser();parser.add_argument('--cities',nargs='*',type=int);args=parser.parse_args()
d=read('city_daily_merged.csv.gz',parse_dates=['dataDate'])
dest=WORK/'303城疫情多变量数据';dest.mkdir(exist_ok=True)
edge=Side(style='thin',color='D9D9D9');border=Border(left=edge,right=edge,top=edge,bottom=edge)
for no,city in registry().itertuples(index=False):
    if args.cities and no not in args.cities:continue
    wb=Workbook(write_only=True);ws=wb.create_sheet('建模数据');ws.sheet_view.showGridLines=True;ws.freeze_panes='A2'
    ws.auto_filter.ref='A1:BA1095';ws.row_dimensions[1].height=60
    for j in range(1,54):ws.column_dimensions[get_column_letter(j)].width=22
    for ri,row in enumerate([HEADERS]+d[d.城市==city].astype(object).where(d[d.城市==city].notna(),None).values.tolist()):
        cells=[]
        for j,v in enumerate(row):
            if isinstance(v,pd.Timestamp):v=v.to_pydatetime()
            if ri>0 and j==2 and v is not None:v=str(int(v))
            c=WriteOnlyCell(ws,value=v);c.border=border
            if ri==0:c.font=Font(bold=True);c.alignment=Alignment(wrap_text=True,vertical='center')
            elif j==0:c.number_format='yyyy-mm-dd'
            elif j==2:c.number_format='@'
            elif 40<=j<=45:c.number_format='0.0000'
            cells.append(c)
        ws.append(cells)
    wb.save(dest/f'{no:03d}_{city}.xlsx')
    print('已导出',no,city,flush=True)
