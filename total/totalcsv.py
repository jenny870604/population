import pandas as pd
# import openpyxl

file_path='./age/縣市人口按性別及五齡組(63).xls'

custom_order = [
    '基隆市', '新北市', '臺北市', '桃園市', '新竹市', '新竹縣', '苗栗縣', '臺中市', '南投縣',
    '彰化縣', '雲林縣', '嘉義縣', '嘉義市', '臺南市', '高雄市', '屏東縣',
    '宜蘭縣', '花蓮縣', '臺東縣', '澎湖縣', '金門縣', '連江縣'
]
name_map = {'桃園縣': '桃園市'}

all_data = {}

for year in range(102, 115): 
    df = pd.read_excel(file_path, sheet_name=str(year), header=None)
    county_data = {}
    for i in range(len(df)):
        val = str(df.iloc[i, 0])
        if val != 'nan' and ('市' in val or '縣' in val) and '表一' not in val and '各縣' not in val:
            name_clean = val.replace(' ', '').replace('　', '')
            if i > 0:
                row_ji = df.iloc[i-1]
                if row_ji[1] == '計':
                    new_name = name_map.get(name_clean, name_clean)
                    county_data[new_name] = row_ji[2]
    all_data[year] = county_data

years_sorted = sorted(all_data.keys(), key=lambda x: int(x))
result = pd.DataFrame(index=custom_order, columns=years_sorted)
result.index.name = '縣市'

for year in years_sorted:
    for county in custom_order:
        result.loc[county, year] = all_data[year].get(county, None)
result.columns = [str(int(y) + 1911) for y in result.columns]
result.to_csv('./total/縣市人口總數-歷年.csv', encoding='utf-8-sig')
print("完成！Shape:", result.shape)