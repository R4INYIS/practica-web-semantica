
import pandas as pd
from pathlib import Path

source_folder = Path("data/original_datasets/flights")
output_folder = Path("data/flights")
output_folder.mkdir(parents=True, exist_ok=True)

columns = ["id", "dof", "adep", "ades", "typecode"]

all_routes = []
total_discarded = 0

for file in sorted(source_folder.glob("*.parquet")):
    df = pd.read_parquet(file, columns=columns)
    original_count = len(df)

    df = df.dropna(subset=["adep", "ades"]) # Eliminar aquellos sin aeropuertos de origen o destino

    df = df[df["adep"] != df["ades"]] # Eliminar aquellos vuelos que tengan el mismo aeropuerto de origen y destino
    discarded = original_count - len(df)
    total_discarded += discarded

    df.to_csv((output_folder / file.name).with_suffix(".csv"), index=False)

    routes = df[["adep", "ades"]].drop_duplicates()
    all_routes.append(routes)

    print(file.name, len(df), "vuelos,", discarded, "registros descartados")
    print(df.columns.tolist())

if all_routes:
    routes = pd.concat(all_routes, ignore_index=True)
    routes = routes.drop_duplicates()
    routes = routes.sort_values(["adep", "ades"])

    routes.to_csv(output_folder / "routes_2025.csv", index=False)

    print("Total de rutas únicas:", len(routes))

print("Total de registros descartados:", total_discarded)
