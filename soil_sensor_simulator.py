"""
soil_sensor_simulator.py
--------------------------
Software stand-in for a capacitive/resistive soil moisture sensor read via
an Arduino analog pin. Reproduces the exact ADC-to-percentage mapping used
in the original firmware:

    moisture = map(raw, 1023, 300, 0, 100)

where raw=1023 means "bone dry" and raw=300 means "fully wet" (as noted in
the handbook's calibration instructions).
"""

import random


def map_range(value, in_min, in_max, out_min, out_max):
    """Python equivalent of Arduino's map() function."""
    return (value - in_min) * (out_max - out_min) / (in_max - in_min) + out_min


class SimulatedSoilSensor:
    """Simulates soil drying out over time, with an optional 'watering' event."""

    def __init__(self, start_raw: int = 900, seed: int | None = None):
        self._raw = start_raw
        self._rng = random.Random(seed)

    def water(self):
        """Simulate watering the plant: raw ADC value drops toward 'wet'."""
        self._raw = max(300, self._raw - self._rng.randint(400, 550))

    def tick_dry_out(self, amount: int = 15):
        """Simulate natural drying between readings: raw ADC value rises."""
        self._raw = min(1023, self._raw + self._rng.randint(0, amount))

    def read_raw(self) -> int:
        return self._raw

    def read_moisture_percent(self) -> int:
        raw = self._raw + self._rng.randint(-5, 5)  # sensor noise
        raw = max(300, min(1023, raw))
        moisture = map_range(raw, 1023, 300, 0, 100)
        return int(max(0, min(100, round(moisture))))
