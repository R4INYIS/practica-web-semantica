# Práctica de Web Semántica

Proyecto universitario UPM centrado en la construcción de un grafo de conocimiento RDF sobre el tráfico aéreo europeo durante 2025. Integra datasets de OurAirports, EUROCONTROL y Aircraft Engines Database para representar aeropuertos, ciudades, rutas, vuelos y modelos de aeronaves. Las rutas se generan a partir de los vuelos y se estima el número de pasajeros según la capacidad de cada modelo. El grafo permitirá analizar la conectividad aérea mediante consultas SPARQL.

## Organización del repositorio

- `tools/cleaning/` y `logs/cleaning/` contienen los scripts y registros de descarga, limpieza y filtrado de datos.
- `tools/transformation/` y `logs/transformation/` están reservadas para los scripts y registros de transformación a RDF.

Los scripts se ejecutan desde la raíz del repositorio.

## Primera Fase: descarga, limpieza y filtrado de datasets.

### Descarga de vuelos

- Se incorporan los 12 archivos mensuales de la lista de vuelos de EUROCONTROL, de enero a diciembre de 2025.
- Los archivos originales se guardan en formato Parquet en `data/original_datasets/flights/`.
- El script `tools/cleaning/download_flights_datasets.py` automatiza la descarga.

### Filtrado y conversión de vuelos

- El script `tools/cleaning/filter_flights.py` descarta los vuelos sin aeropuerto de origen o destino y los que tienen el mismo aeropuerto en ambos campos.
- Los vuelos conservados se exportan a 12 CSV mensuales en `data/flights/`.
- Se guardan 86.928 rutas únicas por origen y destino en `data/flights/routes_2025.csv`.
- El registro `logs/cleaning/filtered_flights.log` recoge los descartes por mes y el total de 10.688.333.

### Limpieza del catálogo de aeronaves

- El script `tools/cleaning/clean_aircrafts.py` normaliza los códigos de tipo y descarta registros sin código o sin un número de plazas superior a cero.
- Se conservan los modelos comerciales de pasajeros de las categorías regional, fuselaje estrecho y fuselaje ancho.
- Si varios modelos comparten código de tipo, se conserva el de mayor capacidad.
- A partir de 3.741 registros se obtienen 244 tipos únicos, guardados en `data/aircrafts.csv`.

### Limpieza del catálogo de aeropuertos

- El script `tools/cleaning/clean_airports.py` conserva los aeropuertos europeos pequeños, medianos y grandes con servicio regular.
- Se normalizan los códigos ICAO y se conserva una fila por cada código válido de cuatro letras.
- El catálogo resultante contiene 568 aeropuertos de 45 países y se guarda en `data/airports_europe.csv`.
- El registro `logs/cleaning/cleaned_airports.log` recoge los 85.829 descartes y el desglose de los aeropuertos conservados por tipo.

### Generación del catálogo de ciudades

- El script `tools/cleaning/cities_dataset.py` extrae de `data/airports_europe.csv` los municipios y sus códigos de país y región.
- Se descartan los municipios sin nombre y se conserva una fila por combinación de municipio, país y región.
- El catálogo resultante contiene 560 combinaciones únicas y se guarda en `data/cities_europe.csv`.

### Filtrado de vuelos por aeropuertos europeos

- El script `tools/cleaning/filter_european_flights.py` normaliza los códigos de origen y destino y conserva los vuelos cuyos dos aeropuertos figuran en `data/airports_europe.csv`.
- Se guardan 12 CSV mensuales y el catálogo `routes_europe_2025.csv` en `data/flights_europe_2025/`.
- Se conservan 4.344.736 vuelos y 36.327 rutas únicas. Se descartan 1.234.024 vuelos y 50.601 rutas.
- El registro `logs/cleaning/filtered_european_flights.log` recoge los recuentos por mes y los totales.

### Limpieza de datos trimestrales de PIB y población

- Los datos de Eurostat se leen de `data/original_datasets/gdp_real_quarters.csv` y `data/original_datasets/population_quarters.csv`.
- El script `tools/cleaning/clean_country_quarters.py` selecciona `2025-Q1` y `2025-Q3`, descarta los agregados y los valores ausentes y conserva los países de `data/cities_europe.csv` con datos en ambos archivos.
- El PIB real se expresa en euros encadenados con referencia a 2020 y la población en personas.
- `data/gdp_quarters.csv` y `data/population_quarters.csv` contienen 66 observaciones cada uno, correspondientes a 33 países. El registro `logs/cleaning/clean_country_quarters.log` detalla los descartes.
