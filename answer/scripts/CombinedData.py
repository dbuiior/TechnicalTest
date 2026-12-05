
import pandas as pd

df_production_polis = pd.read_csv('../../produksi_polis.csv')
df_effort_marketing = pd.read_csv('../../effort_marketing.csv')

df_production_polis["nama_marketing"] = (
    df_production_polis["nama_marketing"]
    .str.strip()
    .str.lower()
)

df_effort_marketing["nama_marketing"] = (
    df_effort_marketing["nama_marketing"]
    .str.strip()
    .str.lower()
)

joinedData = pd.merge(
    df_production_polis,
    df_effort_marketing,
    on="nama_marketing",
    how="outer",
    suffixes=("_polis", "_effort")
)

joinedData["cabang"] = (
    joinedData["cabang_polis"]
    .combine_first(joinedData["cabang_effort"])
)

joinedData = joinedData.drop(
    columns=["cabang_polis", "cabang_effort"]
)

joinedData.to_csv(
    '../data/Joined_Data_By_Marketing.csv',
    index=False,
    encoding='utf-8-sig'
)

print(joinedData)
