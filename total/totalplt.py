import pandas as pd
import matplotlib.pyplot as plt
import matplotlib
matplotlib.rcParams['font.family'] = 'Arial Unicode MS'  # Mac 中文字型
# 若在 Windows 改成：matplotlib.rcParams['font.family'] = 'Microsoft JhengHei'
# 若在 Linux 改成：matplotlib.rcParams['font.family'] = 'Noto Sans CJK TC'

# 讀入 CSV（縣市為列，年份為欄）
df = pd.read_csv('./total/縣市人口總數-歷年.csv', encoding='utf-8-sig')

# 轉成 long format：city, year, population
df = df.melt(id_vars='縣市', var_name='year', value_name='population')
df.columns = ['city', 'year', 'population']
df['year'] = df['year'].astype(int)
df['population'] = pd.to_numeric(df['population'], errors='coerce')
full_df = df.dropna(subset=['population'])

# 分年份畫圖
for year, group_df in full_df.groupby('year'):
    result = group_df.groupby('city')['population'].sum().reset_index()
    result = result.sort_values(by='population', ascending=False)

    colors = ['skyblue'] * len(result)
    if len(result) >= 1:
        colors[0] = 'gold'
    if len(result) >= 2:
        colors[1] = 'silver'
    if len(result) >= 3:
        colors[2] = '#cd7f32'

    plt.figure(figsize=(12, 8))
    plt.bar(result['city'], result['population'], color=colors)
    plt.xticks(rotation=45, ha='right')
    plt.xlabel('縣市')
    plt.ylabel('人口總數')
    plt.title(f'{year}年各縣市人口總數')
    plt.tight_layout()
    plt.savefig(f'./total/population_{year}.png', dpi=150)
    plt.close()

print("全部加上金銀銅的圖片都存好了！🥇🥈🥉")