import pandas as pd


def transform(df, quality_report=None):
    df = df.copy()
    rows_before = len(df)

    text_cols = ["State_Name", "District_Name", "Season", "Crop"]
    for col in text_cols:
        df[col] = df[col].str.strip()

    duplicate_rows = int(df.duplicated().sum())
    df = df.drop_duplicates()

    missing_production = int(df["Production"].isna().sum())
    df = df.dropna(subset=["Production"])

    missing_area = int(df["Area"].isna().sum())
    df = df[df["Area"].notna()]

    non_positive_area = int((df["Area"] <= 0).sum())
    df = df[df["Area"] > 0]

    negative_production = int((df["Production"] < 0).sum())
    df = df[df["Production"] >= 0]

    df["yield"] = (df["Production"] / df["Area"]).round(2)
    df["production_unit"] = df["Crop"].apply(
        lambda crop: "nuts" if crop == "Coconut" else "tonnes"
    )

    report = {
        "rows_before": rows_before,
        "duplicate_rows": duplicate_rows,
        "missing_production": missing_production,
        "missing_area": missing_area,
        "non_positive_area": non_positive_area,
        "negative_production": negative_production,
        "rows_after": len(df),
    }

    print("Rows before cleaning    :", report["rows_before"])
    print("Duplicate rows removed  :", report["duplicate_rows"])
    print("Missing production      :", report["missing_production"])
    print("Missing area            :", report["missing_area"])
    print("Zero or negative area   :", report["non_positive_area"])
    print("Negative production     :", report["negative_production"])
    print("Rows after cleaning     :", report["rows_after"])
    print("Total rows removed      :", rows_before - len(df))

    if quality_report is not None:
        quality_report.update(report)

    return df


if __name__ == "__main__":
    from extract import extract

    cleaned = transform(extract())
    print("\nFirst 5 cleaned rows:")
    print(cleaned.head())