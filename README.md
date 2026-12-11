# Práctica de Web Semántica

Proyecto universitario UPM centrado en la construcción de un grafo de conocimiento RDF sobre el tráfico aéreo europeo durante el primer y el tercer trimestre de 2025. Integra datasets de OurAirports, EUROCONTROL y Aircraft Engines Database para representar aeropuertos, ciudades, rutas, vuelos y modelos de aeronaves. Las rutas se generan a partir de los vuelos y se estima el número de pasajeros según la capacidad de cada modelo. El grafo permitirá analizar la conectividad aérea mediante consultas SPARQL.

## Organización del repositorio

- `tools/cleaning/` y `logs/cleaning/` contienen los scripts y registros de descarga, limpieza y filtrado de datos.
- `tools/transformation/` y `logs/transformation/` están reservadas para los scripts y registros de transformación a RDF.

Los scripts se ejecutan desde la raíz del repositorio.

## Primera Fase: descarga, limpieza y filtrado de datasets.

### Descarga de vuelos

- Se incorporan los 12 archivos mensuales de la lista de vuelos de EUROCONTROL, de enero a diciembre de 2025.
- Los archivos originales se guardan en formato Parquet en `data/original_datasets/flights/`.
- El script `tools/cleaning/download_flights_datasets.py` automatiza la descarga.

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

### Filtrado de vuelos y rutas europeas de Q1 y Q3

- El script `tools/cleaning/filter_flights.py` lee los Parquet originales y selecciona los vuelos de enero a marzo y de julio a septiembre de 2025 con dos aeropuertos distintos del catálogo `data/airports_europe.csv`.
- Se conserva el identificador original como texto y se normaliza la fecha del vuelo al formato `AAAA-MM-DD`.
- La entrada para RDF está en `data/flights_europe_2025/`, con seis CSV mensuales que suman 2.128.205 vuelos y el archivo `routes_europe_2025.csv` con 29.566 rutas únicas por origen y destino.
- El registro `logs/cleaning/filtered_flights.log` recoge los recuentos por archivo y el desglose de los 14.138.888 descartes de los Parquet originales.

`data/flights/` conserva la exportación anual histórica.

### Limpieza de datos trimestrales de PIB y población

- Los datos de Eurostat se leen de `data/original_datasets/gdp_real_quarters.csv` y `data/original_datasets/population_quarters.csv`.
- El script `tools/cleaning/clean_country_quarters.py` selecciona `2025-Q1` y `2025-Q3`, descarta los agregados y los valores ausentes y conserva los países de `data/cities_europe.csv` con datos en ambos archivos.
- El PIB real se expresa en euros encadenados con referencia a 2020 y la población en personas.
- `data/gdp_quarters.csv` y `data/population_quarters.csv` contienen 66 observaciones cada uno, correspondientes a 33 países. El registro `logs/cleaning/clean_country_quarters.log` detalla los descartes.
