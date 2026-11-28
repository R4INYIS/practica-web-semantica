# Práctica de Web Semántica

Proyecto universitario UPM centrado en la construcción de un grafo de conocimiento RDF sobre el tráfico aéreo europeo durante 2025. Integra datasets de OurAirports, EUROCONTROL y Aircraft Engines Database para representar aeropuertos, ciudades, rutas, vuelos y modelos de aeronaves. Las rutas se generan a partir de los vuelos y se estima el número de pasajeros según la capacidad de cada modelo. El grafo permitirá analizar la conectividad aérea mediante consultas SPARQL.

## Primera Fase: descarga, limpieza y filtrado de datasets.

### Descarga de vuelos

- Se incorporan los 12 archivos mensuales de la lista de vuelos de EUROCONTROL, de enero a diciembre de 2025.
- Los archivos originales se guardan en formato Parquet en `data/original_datasets/flights/`.
- El script `tools/download_flights_datasets.py` automatiza la descarga.
