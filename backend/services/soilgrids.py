"""import requests

def fetch_soilgrids(lat, lon):
    url = (
        "https://rest.isric.org/soilgrids/v2.0/properties/query"
        f"?lat={lat}&lon={lon}"
        f"&property=phh2o&depth=0-5cm&value=mean"
    )

    response = requests.get(url)
    data = response.json()

    try:
        soil_ph = data["properties"]["layers"][0]["depths"][0]["values"]["mean"]

        if soil_ph is None:
            soil_ph = 7.0  # fallback neutral soil

    except Exception:
        soil_ph = 7.0  # fallback neutral soil

    return {
        "soil_ph": float(soil_ph)
    }
"""
import requests
import time

'''def fetch_soilgrids(lat, lon):
    url = "https://rest.isric.org/soilgrids/v2.0/properties/query"

    params = {
        "lat": lat,
        "lon": lon,
        "property": "phh2o",
        "depth": "0-5cm",
        "value": "mean"
    }

    for attempt in range(3):  # 🔁 retry 3 times
        try:
            response = requests.get(url, params=params, timeout=10)

            # ❌ If API is down (503), retry
            if response.status_code == 503:
                print("⏳ SoilGrids API busy (503), retrying...")
                time.sleep(2)
                continue

            # ❌ Any other failure
            if response.status_code != 200:
                raise Exception(f"SoilGrids API failed with status {response.status_code}")

            # ✅ Try parsing JSON
            data = response.json()

            # ✅ Extract soil pH
            soil_ph = data["properties"]["layers"][0]["depths"][0]["values"]["mean"]

            if soil_ph is None:
                raise Exception("SoilGrids returned null value")

            return {
                "soil_ph": float(soil_ph)
            }

        except Exception as e:
            print(f"Attempt {attempt + 1} failed:", e)
            time.sleep(2)

    # ❌ After all retries fail → STOP prediction
    raise Exception("SoilGrids API unavailable after multiple retries")'''
def fetch_soilgrids(lat, lon):
    print("⚠️ Using TEMPORARY soil value for demo")

    return {
        "soil_ph": 6.8
    }