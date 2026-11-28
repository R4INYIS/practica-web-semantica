
import pandas as pd

df = pd.read_csv("data/original_datasets/airports.csv")

original_count = len(df)

# Normalizar los códigos ICAO
df["icao_code"] = df["icao_code"].astype("string").str.strip().str.upper()

# Conservar aeropuertos europeos con vuelos comerciales regulares
df = df[df["continent"] == "EU"]
df = df[df["scheduled_service"] == "yes"]

# Excluir helipuertos, aeropuertos cerrados, etc.
df = df[df["type"].isin(["large_airport", "medium_airport", "small_airport"])]

# Eliminar aeropuertos sin código ICAO válido
df = df[df["icao_code"].str.fullmatch(r"[A-Z]{4}", na=False)]


df = df[["icao_code", "iata_code", "name", "type", "municipality",
    "iso_country", "iso_region", "latitude_deg", "longitude_deg","elevation_ft"]].copy()

# Eliminar duplicados y ordenar por país y código ICAO
df = df.drop_duplicates(subset=["icao_code"])
df = df.sort_values(["iso_country", "icao_code"])

# Exportar
df.to_csv("data/airports_europe.csv", index=False)

print("Aeropuertos originales:", original_count)
print("Aeropuertos filtrados:", len(df))
print("Aeropuertos descartados:", original_count - len(df))
print("Países:", df["iso_country"].nunique())
print(df["type"].value_counts())
