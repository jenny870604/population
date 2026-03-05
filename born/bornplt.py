import pandas as pd
import re
import matplotlib.pyplot as plt
import matplotlib.font_manager as fm
import mplcursors

# ── 讀資料 ──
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

for sheet in [str(y) for y in range(102, 114)]:
    if sheet not in xls.sheet_names:
        continue
    df = pd.read_excel(xls_path, sheet_name=sheet, header=None, engine='xlrd')
    year = int(sheet)
    for _, row in df.iterrows():
        name_raw = clean_name(str(row[0]))
        try:
            total  = int(row[1])
            male   = int(row[2])
            female = int(row[3])
        except:
            continue
        name = name_map.get(name_raw, name_raw)
        if name in custom_order:
            all_rows.append({'年份': year, '縣市': name, '男': male, '女': female, '總計': total})

result_df = pd.DataFrame(all_rows)
result_df['縣市_order'] = result_df['縣市'].map({c: i for i, c in enumerate(custom_order)})
result_df = result_df.sort_values(['年份', '縣市_order']).drop(columns=['縣市_order'])

years = sorted(result_df['年份'].unique())

# 畫圖 
plt.rcParams['font.sans-serif'] = ['Arial Unicode MS', 'PingFang TC', 'Heiti TC', 'SimHei']
plt.rcParams['axes.unicode_minus'] = False

fig, ax = plt.subplots(figsize=(14, 7))

lines = []
# 同時存一份 dict，方便 tooltip 查男女資料
point_data = {}  # key: (city, year_index) -> {男, 女, 總計}

for city in custom_order:
    city_df = result_df[result_df['縣市'] == city]
    totals = []
    for y in years:
        row = city_df[city_df['年份'] == y]
        totals.append(int(row['總計'].values[0]) if not row.empty else None)
        if not row.empty:
            point_data[(city, y)] = {
                '男': int(row['男'].values[0]),
                '女': int(row['女'].values[0]),
                '總計': int(row['總計'].values[0]),
            }

    line, = ax.plot(years, totals, label=city, marker='o', markersize=4, linewidth=1.5)
    lines.append(line)

ax.set_xlabel('年度', fontsize=12)
ax.set_ylabel('出生人數', fontsize=12)
ax.set_title('2013-2024年 各縣市出生人數變化', fontsize=14)
ax.legend(bbox_to_anchor=(1.05, 1), loc='upper left', fontsize='small')
ax.yaxis.set_major_formatter(plt.FuncFormatter(lambda x, _: f'{int(x):,}'))
plt.tight_layout()

# ── 互動 tooltip ──────────────────────────────────────────
cursor = mplcursors.cursor(lines, hover=True)

@cursor.connect("add")
def on_add(sel):
    city = sel.artist.get_label()
    xi = int(round(sel.index))  # 修正：轉成整數
    if xi < 0 or xi >= len(years):
        return
    year = years[xi]
    d = point_data.get((city, year), {})
    sel.annotation.set(
        text=(
            f"{city} {year+1911}年\n"
            f"總計：{d.get('總計', 0):,} 人\n"
            f"男:{d.get('男', 0):,} 人\n"
            f"女:{d.get('女', 0):,} 人"
        )
    )
    sel.annotation.get_bbox_patch().set(fc='white', alpha=0.9)

plt.savefig('./born/出生人數2013-2024.png', dpi=300, bbox_inches='tight')
plt.show()