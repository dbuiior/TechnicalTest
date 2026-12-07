from pathlib import Path
import re
import pandas as pd


BASE_DIR = Path(__file__).resolve().parent
ROOT_DIR = BASE_DIR.parent.parent
DATA_OUT_DIR = BASE_DIR.parent / "data"


def normalize_marketing_name(name: str) -> str:
    """Normalize whitespace, casing, and academic titles in marketing names."""
    if pd.isna(name):
        return ""
    cleaned = str(name).strip()
    cleaned = re.sub(r",\s*s\.e\.?$", "", cleaned, flags=re.IGNORECASE)
    cleaned = re.sub(r"\s+", " ", cleaned)
    return cleaned.title()


def parse_mixed_date(series: pd.Series) -> pd.Series:
    """Parse YYYY-MM-DD and DD/MM/YYYY strings safely into datetime.date."""
    cleaned = series.astype("string").str.strip()
    iso_dates = pd.to_datetime(cleaned, format="%Y-%m-%d", errors="coerce")
    slash_dates = pd.to_datetime(cleaned, format="%d/%m/%Y", errors="coerce")
    return iso_dates.fillna(slash_dates).dt.date


def main() -> None:
    df_production_polis = pd.read_csv(ROOT_DIR / "produksi_polis.csv")
    df_effort_marketing = pd.read_csv(
        ROOT_DIR / "effort_marketing.csv",
        dtype={"nik_prospek": str},
    )

    df_production_polis["nama_marketing"] = df_production_polis["nama_marketing"].map(
        normalize_marketing_name
    )
    df_production_polis["cabang"] = df_production_polis["cabang"].str.strip()
    df_production_polis["tanggal_transaksi"] = parse_mixed_date(
        df_production_polis["tanggal_transaksi"]
    )

    df_effort_marketing["nama_marketing"] = df_effort_marketing["nama_marketing"].map(
        normalize_marketing_name
    )
    df_effort_marketing["cabang"] = df_effort_marketing["cabang"].str.strip()
    df_effort_marketing["tanggal"] = parse_mixed_date(
        df_effort_marketing["tanggal"]
    )

    # Deduplicate duplicate activity IDs in source effort data
    df_effort_clean = df_effort_marketing.drop_duplicates(subset=["id_aktivitas"],keep="first")

    joined_data = pd.merge(
        df_production_polis,
        df_effort_clean,
        on="nama_marketing",
        how="outer",
        suffixes=("_polis", "_effort"),
    )

    joined_data["cabang"] = joined_data["cabang_polis"].combine_first(
        joined_data["cabang_effort"]
    )
    joined_data = joined_data.drop(columns=["cabang_polis", "cabang_effort"])

    DATA_OUT_DIR.mkdir(parents=True, exist_ok=True)
    output_path = DATA_OUT_DIR / "Joined_Data_By_Marketing.csv"
    joined_data.to_csv(output_path, index=False, encoding="utf-8-sig")

    print(f"Joined rows: {len(joined_data)}")


if __name__ == "__main__":
    main()
