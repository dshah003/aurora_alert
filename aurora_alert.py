import requests
import time
import logging

# Setup logging
logging.basicConfig(level=logging.INFO, format='%(asctime)s - %(message)s')

# Thresholds for aurora visibility
KP_THRESHOLD = 4
BZ_THRESHOLD = -3  # nT
SPEED_THRESHOLD = 500  # km/s
DENSITY_THRESHOLD = 10  # particles/cm³

def fetch_space_weather():
    try:

        #NOAA Kp Index data
        url = "https://services.swpc.noaa.gov/json/planetary_k_index_1m.json"
        response = requests.get(url)
        Kp_data = response.json()
        latest_Kp = Kp_data[-1]
        Kp = float(latest_Kp['kp_index'])


        # NOAA SWPC real-time solar wind data
        url = "https://services.swpc.noaa.gov/products/solar-wind/plasma-1-day.json"
        response = requests.get(url)
        data = response.json()

        # Get the latest data point
        latest = data[-1]
        timestamp, density, speed, temp = latest

        # Fetch Bz from magnetic field data
        bz_url = "https://services.swpc.noaa.gov/products/solar-wind/mag-1-day.json"
        bz_data = requests.get(bz_url).json()
        bz_latest = bz_data[-1]
        bz = float(bz_latest[2])  # Bz in nT

        return {
            "time": timestamp,
            "temperature": float(temp),
            "density": float(density),
            "speed": float(speed),
            "bz": bz,
            "kp": Kp
        }

    except Exception as e:
        logging.error(f"Error fetching data: {e}")
        return None

def check_aurora_conditions(data):
    if (
        data["bz"] < BZ_THRESHOLD and
        data["speed"] > SPEED_THRESHOLD and
        data["density"] > DENSITY_THRESHOLD and
        data["kp"] >= KP_THRESHOLD
    ):
        logging.info("🌌 Aurora Alert: Conditions are favorable for aurora visibility!")
    else:
        logging.info("No aurora expected at this time.")
        logging.info(f"Current conditions for {data['time']} - Bz: {data['bz']} nT, Speed: {data['speed']} km/s, Density: {data['density']} particles/cm³, Kp: {data['kp']}, Temperature: {data['temperature']} K")

def main():
    while True:
        data = fetch_space_weather()
        if data:
            check_aurora_conditions(data)
        time.sleep(300)  # Check every 5 minutes

if __name__ == "__main__":
    main()
