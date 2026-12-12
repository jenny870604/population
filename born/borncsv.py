import pandas as pd
import re

custom_order = [
    '基隆市', '新北市', '臺北市', '桃園市', '新竹市', '新竹縣', '苗栗縣', '臺中市', '南投縣',
    '彰化縣', '雲林縣', '嘉義縣', '嘉義市', '臺南市', '高雄市', '屏東縣',
    '宜蘭縣', '花蓮縣', '臺東縣', '澎湖縣', '金門縣', '連江縣'
]

name_map = {'桃園縣': '桃園市'}

def clean_name(s):
    if not isinstance(s, str):
        return ''
    return re.sub(r'\s+', '', s)

xls_path = './born/縣市出生按生母五齡組(按發生)(96).xls'
xls = pd.ExcelFile(xls_path, engine='xlrd')
all_rows = []

for sheet in [str(y) for y in range(102, 115)]:
    if sheet not in xls.sheet_names:
        continue
    df = pd.read_excel(xls_path, sheet_name=sheet, header=None, engine='xlrd')
    year = int(sheet)

    for _, row in df.iterrows():
        name_raw = clean_name(str(row[0]))
        try:
            total = int(row[1])
        except:
            continue

        name = name_map.get(name_raw, name_raw)
        if name in custom_order:
            all_rows.append({'年份': year+1911, '縣市': name, '總計': total})

result_df = pd.DataFrame(all_rows)

# 轉成寬表格：縣市為列，年份為欄
pivot_df = result_df.pivot(index='縣市', columns='年份', values='總計')

# 依 custom_order 排序縣市列
pivot_df = pivot_df.reindex(custom_order)

# 欄位名稱只顯示民國年（102, 103, ...）
pivot_df.columns.name = None
pivot_df.index.name = '縣市'

pivot_df.to_csv('./born/出生人數2013-2025.csv', encoding='utf-8-sig')
print(f"完成，共 {len(pivot_df)} 個縣市，{len(pivot_df.columns)} 年")