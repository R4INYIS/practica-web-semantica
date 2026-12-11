from pathlib import Path

import requests

base_url = "https://www.eurocontrol.int/performance/data/download/OPDI/v002/flight_list/"
folder = Path("data/original_datasets/flights")
folder.mkdir(parents=True, exist_ok=True)

for month in range(1, 13):
    filename = f"flight_list_2025{month:02d}.parquet"
    print(f"Descargando {filename}...")

    with requests.get(base_url + filename, stream=True, timeout=120) as response:
        response.raise_for_status()
        with open(folder / filename, "wb") as file:
            for chunk in response.iter_content(1024 * 1024):
                file.write(chunk)

    print(f"Descargado: {filename}")
