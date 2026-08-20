import sys
import os

sys.path.insert(0, os.path.join(os.path.dirname(__file__), ".."))

from soil_sensor_simulator import SimulatedSoilSensor, map_range


def test_map_range_matches_arduino_formula():
    # raw=1023 (dry) -> 0%, raw=300 (wet) -> 100%
    assert round(map_range(1023, 1023, 300, 0, 100)) == 0
    assert round(map_range(300, 1023, 300, 0, 100)) == 100


def test_moisture_percent_within_bounds():
    sensor = SimulatedSoilSensor(seed=5)
    for _ in range(100):
        pct = sensor.read_moisture_percent()
        assert 0 <= pct <= 100
        sensor.tick_dry_out()


def test_watering_increases_moisture():
    sensor = SimulatedSoilSensor(start_raw=1000, seed=3)
    before = sensor.read_moisture_percent()
    sensor.water()
    after = sensor.read_moisture_percent()
    assert after > before
