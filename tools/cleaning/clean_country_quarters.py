from pathlib import Path

import pandas as pd

data_folder = Path("data")
source_folder = data_folder / "original_datasets"
quarters = ["2025-Q1", "2025-Q3"]
city_country_codes = pd.read_csv(data_folder / "cities_europe.csv")["iso_country"]

country_codes = {
    "Albania": "AL",
    "Austria": "AT",
    "Belgium": "BE",
    "Bosnia and Herzegovina": "BA",
    "Bulgaria": "BG",
    "Croatia": "HR",
    "Cyprus": "CY",
    "Czechia": "CZ",
    "Denmark": "DK",
    "Estonia": "EE",
    "Finland": "FI",
    "France": "FR",
    "Germany": "DE",
    "Greece": "GR",
    "Hungary": "HU",
    "Iceland": "IS",
    "Ireland": "IE",
    "Italy": "IT",
    "Kosovo*": "XK",
    "Latvia": "LV",
    "Lithuania": "LT",
    "Luxembourg": "LU",
    "Malta": "MT",
    "Moldova": "MD",
    "Montenegro": "ME",
    "Netherlands": "NL",
    "North Macedonia": "MK",
    "Norway": "NO",
    "Poland": "PL",
    "Portugal": "PT",
    "Romania": "RO",
    "Serbia": "RS",
    "Slovakia": "SK",
    "Slovenia": "SI",
    "Spain": "ES",
    "Sweden": "SE",
    "Switzerland": "CH",
    "Türkiye": "TR",
}

print("Trimestres seleccionados:", ", ".join(quarters))

sources = {
    "gdp_quarters.csv": ("gdp_real_quarters.csv", "Geopolitical entity (reporting)", 1_000_000),
    "population_quarters.csv": ("population_quarters.csv", "geo", 1_000),
}
datasets = {}
for filename, (source_name, geo_column, multiplier) in sources.items():
    df = pd.read_csv(
        source_folder / source_name,
        usecols=[geo_column, "TIME_PERIOD", "OBS_VALUE"],
        dtype={"OBS_VALUE": "string"},
        na_values={"OBS_VALUE": ["na"]},
    )
    df = df.rename(columns={geo_column: "geo"})
    original_count = len(df)
    df["iso_country"] = df["geo"].map(country_codes)
    matching_quarters = df["TIME_PERIOD"].isin(quarters)
    quarter_count = matching_quarters.sum()
    df = df.loc[matching_quarters & df["iso_country"].isin(city_country_codes)]
    country_count = len(df)
    df = df.dropna(subset=["OBS_VALUE"])
    df = df.rename(columns={"TIME_PERIOD": "time_period", "OBS_VALUE": "obs_value"})

    # Convertir millones de euros y miles de personas a unidades.
    df["obs_value"] = pd.to_numeric(df["obs_value"]).mul(multiplier).round().astype("Int64")

    datasets[filename] = df
    retained_count = len(df)
    print(f"{source_name}: {original_count} registros leídos, {retained_count} tras la limpieza")
    print(
        f"  Descartados: {original_count - quarter_count} de otros trimestres, "
        f"{quarter_count - country_count} sin país en el catálogo y "
        f"{country_count - retained_count} sin OBS_VALUE"
    )

common_countries = set(datasets["gdp_quarters.csv"]["iso_country"]) & set(
    datasets["population_quarters.csv"]["iso_country"]
)
print("Países con datos en ambos CSV:", len(common_countries))

for filename, df in datasets.items():
    shared_rows = df.loc[df["iso_country"].isin(common_countries)]
    output_path = data_folder / filename
    shared_rows[["geo", "iso_country", "time_period", "obs_value"]].to_csv(output_path, index=False)

    print(f"{filename}: {len(df) - len(shared_rows)} descartados por falta de datos en el otro CSV")
    print(f"  {len(shared_rows)} registros guardados en {output_path.as_posix()}")
