"""
main.py
--------
Software equivalent of the Arduino Uno + ESP-01 device loop for the soil
moisture monitor. Reads simulated moisture, prints a red/green alert state
(dry vs moist) and uploads to the mock cloud server every 20 seconds.

For demo purposes, the loop automatically "waters the plant" partway through
so you can see the moisture rise and the alert clear -- in real hardware
this would happen when a person or irrigation system actually waters it.
"""

import time
import requests

from soil_sensor_simulator import SimulatedSoilSensor

CLOUD_URL = "http://localhost:5002/update"
API_KEY = "DEMO_WRITE_KEY_SOIL"
CHANNEL_ID = "soil_channel"
UPLOAD_INTERVAL_SEC = 20  # matches the original handbook's delay(20000)
DRY_THRESHOLD_PERCENT = 30
WATER_AFTER_N_READS = 6  # demo: water the plant after this many readings


def upload_reading(moisture_percent: int) -> bool:
    params = {"api_key": API_KEY, "channel_id": CHANNEL_ID, "field1": moisture_percent}
    try:
        resp = requests.get(CLOUD_URL, params=params, timeout=5)
        return resp.status_code == 200
    except requests.exceptions.ConnectionError:
        print("  ! Could not reach mock cloud server. Is mock_cloud_server.py running?")
        return False


def main():
    sensor = SimulatedSoilSensor(start_raw=950)
    print("Soil monitor armed. Reading every "
          f"{UPLOAD_INTERVAL_SEC}s. Press Ctrl+C to stop.\n")

    reads = 0
    while True:
        moisture = sensor.read_moisture_percent()
        reads += 1

        print(f"Moisture: {moisture}%")

        if moisture < DRY_THRESHOLD_PERCENT:
            print("  [RED LED]   ALERT: Soil too dry!")
        else:
            print("  [GREEN LED] Soil moisture OK")

        upload_reading(moisture)

        if reads == WATER_AFTER_N_READS:
            print("  >> (demo) Watering the plant now...")
            sensor.water()
        else:
            sensor.tick_dry_out()

        time.sleep(UPLOAD_INTERVAL_SEC)


if __name__ == "__main__":
    try:
        main()
    except KeyboardInterrupt:
        print("\nStopped.")
