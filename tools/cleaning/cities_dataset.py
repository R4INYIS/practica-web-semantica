import pandas as pd

df = pd.read_csv("data/airports_europe.csv")

cities = df[["municipality", "iso_country", "iso_region"]].copy()

# Eliminar ciudades sin nombre
cities = cities.dropna(subset=["municipality"])
cities["municipality"] = cities["municipality"].str.strip()
cities = cities[cities["municipality"] != ""]

# Eliminar ciudades repetidas
cities = cities.drop_duplicates()

cities.to_csv("data/cities_europe.csv", index=False)

print("Ciudades únicas:", len(cities))
