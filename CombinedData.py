import pandas as pd


df_production_polis = pd.read_csv('../produksi_polis.csv')
df_effort_marketing = pd.read_csv('../effort_marketing.csv')

# print(df_production_polis)
# print(df_effort_marketing)


joinedData = pd.merge(df_production_polis, df_effort_marketing, on="nama_marketing", how="outer")

result = joinedData.to_csv('Joined_Data_By_Marketing.csv', index=False, sep=',',encoding='utf-8-sig')

print(joinedData)
