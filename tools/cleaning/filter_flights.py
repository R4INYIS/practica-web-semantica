from collections import Counter
from pathlib import Path
from tempfile import TemporaryDirectory

import pandas as pd

source_folder = Path("data/original_datasets/flights")
output_folder = Path("data/flights_europe_2025")
year = 2025
months = (1, 2, 3, 7, 8, 9)
valid_airports = set(pd.read_csv("data/airports_europe.csv")["icao_code"])

columns = ["id", "dof", "adep", "ades", "typecode"]
route_columns = ["adep", "ades"]
source_files = sorted(source_folder.glob(f"flight_list_{year}[0-9][0-9].parquet"))
if not source_files:
    raise FileNotFoundError(f"No se encontraron archivos Parquet de {year} en {source_folder}")

flight_batches = []
total_read = 0
total_discards = Counter()

for file in source_files:
    df = pd.read_parquet(file, columns=columns, dtype_backend="pyarrow")
    original_count = len(df)
    total_read += original_count

    dates = pd.to_datetime(df["dof"].astype("string"), format="ISO8601", errors="coerce")
    in_period = dates.dt.year.eq(year) & dates.dt.month.isin(months)
    df = df.loc[in_period].copy()
    df["dof"] = dates.loc[in_period].dt.strftime("%Y-%m-%d").astype("string[pyarrow]")

    for column in route_columns:
        df[column] = df[column].astype("string[pyarrow]").str.strip().str.upper()

    endpoints = df[route_columns]
    has_airports = endpoints.notna().all(axis=1) & endpoints.ne("").all(axis=1)
    distinct_airports = has_airports & df["adep"].ne(df["ades"]).fillna(False)
    in_catalogue = distinct_airports & endpoints.isin(valid_airports).all(axis=1)

    flights = df.loc[in_catalogue].copy()
    # Mantener el entero exacto del Parquet al exportar el identificador como texto.
    flights["id"] = flights["id"].astype("string[pyarrow]")
    flight_batches.append(flights)

    discards = {
        "sin fecha válida": int(dates.isna().sum()),
        "fuera de Q1 y Q3": int(dates.notna().sum() - in_period.sum()),
        "sin aeropuerto de origen o destino": int(len(df) - has_airports.sum()),
        "con el mismo aeropuerto de origen y destino": int(has_airports.sum() - distinct_airports.sum()),
        "con algún aeropuerto fuera del catálogo europeo": int(distinct_airports.sum() - in_catalogue.sum()),
    }
    total_discards.update(discards)
    print(f"{file.name}: {original_count} vuelos leídos, {len(flights)} conservados")

flights = pd.concat(flight_batches, ignore_index=True)
flight_months = flights["dof"].str.slice(5, 7)
routes = flights[route_columns].drop_duplicates().sort_values(route_columns)

output_folder.mkdir(parents=True, exist_ok=True)
# Generar la salida completa antes de sustituir los CSV de la ejecución anterior.
with TemporaryDirectory(dir=output_folder) as temp:
    temp_folder = Path(temp)
    for month in months:
        filename = f"flight_list_{year}{month:02d}.csv"
        flights.loc[flight_months.eq(f"{month:02d}")].to_csv(temp_folder / filename, index=False)
    routes.to_csv(temp_folder / "routes_europe_2025.csv", index=False)

    for file in temp_folder.iterdir():
        file.replace(output_folder / file.name)

for month in (4, 5, 6, 10, 11, 12):
    (output_folder / f"flight_list_{year}{month:02d}.csv").unlink(missing_ok=True)

print("Total de vuelos leídos:", total_read)
print("Total de vuelos conservados:", len(flights))
print("Total de vuelos descartados:", sum(total_discards.values()))
for reason, count in total_discards.items():
    print(f"  {reason}: {count}")
print("Total de rutas únicas:", len(routes))
