import pandas as pd

FAOSTAT_FILE = "data/faostat_clean.csv"

df = pd.read_csv(FAOSTAT_FILE)

def get_available_crops():
    return sorted(df["crop"].unique().tolist())


def get_crop_year_data(country, crop, year):
    filtered = df[
        (df["country"].str.lower() == country.lower()) &
        (df["crop"].str.lower() == crop.lower()) &
        (df["year"] == year)
    ]

    if filtered.empty:
        return None

    row = filtered.iloc[0]
    return {
        "area_harvested_ha": float(row["area_harvested_ha"]),
        "production_tonnes": float(row["production_tonnes"]),
        "yield_kg_per_ha": float(row["yield_kg_per_ha"])
    }


def get_historical_yield_avg(country, crop):
    filtered = df[
        (df["country"].str.lower() == country.lower()) &
        (df["crop"].str.lower() == crop.lower())
    ]

    if filtered.empty:
        return None

    return float(filtered["yield_kg_per_ha"].mean())
