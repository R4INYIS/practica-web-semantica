
import pandas as pd

df = pd.read_csv("data/original_datasets/aircrafts.csv")

original_count = len(df)

# Normalizar los códigos del avión
df["aircraft_type"] = df["aircraft_type"].astype("string").str.strip().str.upper()

df["max_seats"] = pd.to_numeric(df["max_seats"], errors="coerce")

# Eliminar valores nulos o inválidos
df = df.dropna(subset=["aircraft_type", "max_seats"])
df = df[df["aircraft_type"] != ""]
df = df[df["max_seats"] > 0]

# Conservar modelos comerciales de pasajeros
df = df[df["body_type"].isin(["Regional", "Narrow", "Wide"])]

df = df.sort_values("max_seats", ascending=False)

df = df.drop_duplicates(subset=["aircraft_type"], keep="first")

df = df[["aircraft_type", "manufacturer", "model", "body_type", "max_seats",]].copy()

df["max_seats"] = df["max_seats"].astype(int)

# Exportar
df.to_csv("data/aircrafts.csv", index=False)

print("Registros originales:", original_count)
print("Modelos únicos:", len(df))
print(df.head(10))
