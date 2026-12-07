from pathlib import Path
import pandas as pd


BASE_DIR = Path(__file__).resolve().parent
DATA_DIR = BASE_DIR.parent / "data"


def main() -> None:
    df_merge_data = pd.read_csv(
        DATA_DIR / "Joined_Data_By_Marketing.csv",
        dtype={"nik_prospek": str},
    )

    marketing_summary = df_merge_data.groupby("cabang", as_index=False).agg(
        jumlah_marketing_aktif=("nama_marketing", "nunique"),
        name_marketing_aktif=(
            "nama_marketing",
            lambda s: ", ".join(sorted(s.dropna().unique())),
        ),
    )

    # Deduplicate effort rows multiplied by the outer join
    effort_rows = df_merge_data[df_merge_data["id_aktivitas"].notna()].drop_duplicates(
        subset=["id_aktivitas"]
    )
    effort_summary = effort_rows.groupby("cabang", as_index=False).agg(
        jumlah_aktivitas=("id_aktivitas", "nunique"),
        jumlah_prospek=("nik_prospek", "nunique"),
    )

    # Deduplicate policy transaction rows multiplied by the outer join
    polis_rows = df_merge_data[df_merge_data["no_polis"].notna()].drop_duplicates(
        subset=["no_polis", "tanggal_transaksi", "produk", "premi"]
    )
    polis_net = polis_rows.groupby(["cabang", "no_polis"], as_index=False).agg(
        net_premi=("premi", "sum")
    )
    polis_summary = polis_net.groupby("cabang", as_index=False).agg(
        jumlah_polis=("net_premi", lambda s: int((s > 0).sum())),
        total_premi=("net_premi", "sum"),
    )

    res = (
        marketing_summary.merge(effort_summary, on="cabang", how="outer")
        .merge(polis_summary, on="cabang", how="outer")
        .sort_values("cabang")
        .reset_index(drop=True)
    )

    for col in ["jumlah_marketing_aktif", "jumlah_aktivitas", "jumlah_prospek", "jumlah_polis", "total_premi"]:
        res[col] = res[col].fillna(0).astype(int)

    res["rasio_konversi"] = (
        (res["jumlah_polis"] / res["jumlah_prospek"].replace(0, pd.NA))
        .fillna(0)
        .astype(float)
        .round(4)
    )

    DATA_DIR.mkdir(parents=True, exist_ok=True)
    output_path = DATA_DIR / "Branch_Summary.csv"
    res.to_csv(output_path, index=False, sep=",", encoding="utf-8-sig")

    print(res)


if __name__ == "__main__":
    main()
