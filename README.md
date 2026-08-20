# Smart Soil Moisture Monitor — Software Simulation

A pure-software recreation of the Arduino Uno + capacitive soil sensor +
ESP8266 project. Instead of real hardware, this uses:

- `soil_sensor_simulator.py` — simulates a drying-out/watering soil moisture
  cycle (a software stand-in for the analog soil sensor), including the
  raw-ADC-to-percentage mapping from the original code (`map(raw, 1023, 300, 0, 100)`).
- `mock_cloud_server.py` — a Flask server mimicking ThingSpeak's `/update`
  API, just like Project 01's cloud simulation.
- `main.py` — the "device" loop: reads simulated moisture, drives a
  red/green "LED" alert state in the console (dry vs. moist), and uploads
  readings to the mock cloud every 20 seconds — the same cadence as the
  original AT-command firmware.

## Why simulate instead of using real hardware?
The original project's core logic — read analog moisture, map to a
percentage, alert if dry, upload to the cloud — is fully software-testable.
This simulation reproduces a full dry→water→dry cycle so you can watch the
alert logic and upload pipeline work without a sensor, Arduino, or ESP-01
module.

## Quick start
```bash
pip install -r requirements.txt

# Terminal 1: mock cloud server
python mock_cloud_server.py

# Terminal 2: the simulated device
python main.py

# Optional: "water the plant" mid-run to see moisture rise and the alert clear
# (main.py automatically cycles dry -> watered -> dry for the demo)
```

## Tests
```bash
python -m pytest tests/ -v
```

## Project structure
```
p03-soil-moisture-monitor/
├── soil_sensor_simulator.py   # simulated soil moisture sensor + ADC mapping
├── mock_cloud_server.py       # ThingSpeak-like REST API (Flask + SQLite)
├── main.py                    # device loop: read -> alert -> upload
├── requirements.txt
└── tests/
    └── test_soil_sensor.py
```

## Mapping back to the original hardware project
| Original (hardware)                     | This simulation                          |
|-------------------------------------------|---------------------------------------------|
| Capacitive/resistive soil sensor + A0     | `soil_sensor_simulator.py`                  |
| Arduino Uno `map(raw, 1023, 300, 0, 100)` | Same mapping formula, in software           |
| Red/Green LED dry/moist indicator         | Console-printed alert state in `main.py`    |
| ESP-01 AT commands -> ThingSpeak          | `mock_cloud_server.py` (`requests.get`)     |
