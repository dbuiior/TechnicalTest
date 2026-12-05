import pandas as pd

df_merge_data = pd.read_csv('../data/Joined_Data_By_Marketing.csv')

res = df_merge_data.groupby("cabang").agg(
    jumlah_marketing_aktif=("nama_marketing", "count"),
    name_marketing_aktif=("nama_marketing", "unique"),

    jumlah_aktivitas=("jenis_aktivitas", "count"),
    jenis_aktivitas=("jenis_aktivitas", "unique"),
    jumlah_jenis_aktivitas=("jenis_aktivitas", "nunique"),

    jumlah_prospek=("nik_prospek", "count"),
    jumlah_polis=("no_polis", "count"),
    total_premi=("premi", "sum")
).reset_index()

res['rasio_konversi'] = (res["jumlah_polis"] / res["jumlah_prospek"].replace(0, pd.NA))

res.to_csv("../data/Branch_Summary.csv", index=False, sep=',', encoding='utf-8-sig')



