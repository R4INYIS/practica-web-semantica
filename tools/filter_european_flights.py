from pathlib import Path

import pandas as pd

airports = pd.read_csv("data/airports_europe.csv")
valid_airports = set(airports["icao_code"])

source_folder = Path("data/flights")
output_folder = Path("data/flights_europe_2025")
output_folder.mkdir(parents=True, exist_ok=True)

route_columns = ["adep", "ades"]
all_routes = []
total_flights = 0
total_retained = 0

for file in sorted(source_folder.glob("flight_list_2025*.csv")):
    flights = pd.read_csv(file)
    original_count = len(flights)

    # Normalizar los códigos de origen y destino
    for column in route_columns:
        flights[column] = flights[column].astype("string").str.strip().str.upper()

    all_routes.append(flights[route_columns].drop_duplicates())

    # Conservar vuelos cuyos dos aeropuertos figuran en el catálogo
    flights = flights[flights[route_columns].isin(valid_airports).all(axis=1)]
    flights.to_csv(output_folder / file.name, index=False)

    retained_count = len(flights)
    discarded_count = original_count - retained_count
    total_flights += original_count
    total_retained += retained_count

    print(f"{file.name}: {original_count} vuelos leídos, {retained_count} conservados, {discarded_count} descartados")

print("Total de vuelos leídos:", total_flights)
print("Total de vuelos conservados:", total_retained)
print("Total de vuelos descartados:", total_flights - total_retained)

if all_routes:
    routes = pd.concat(all_routes, ignore_index=True).drop_duplicates()
    original_route_count = len(routes)

    routes = routes[routes.isin(valid_airports).all(axis=1)]
    routes = routes.sort_values(route_columns)
    routes.to_csv(output_folder / "routes_europe_2025.csv", index=False)

    print("Total de rutas únicas de entrada:", original_route_count)
    print("Total de rutas únicas conservadas:", len(routes))
    print("Total de rutas únicas descartadas:", original_route_count - len(routes))
