# sporecast

A weather-based suitability index for wild mushroom foraging.

sporecast pulls recent and forecast weather data for a given location
and estimates how favourable current conditions are for mushrooms to
fruit, returning a score from 0 to 100.

## How it works

The score combines five weather factors, weighted by how much each
influences fruiting:

- **Water balance** — 14-day rainfall minus evapotranspiration (how much
  moisture actually stays in the soil). Acts as a gate: no water, no score.
- **Temperature** — rewards a cooling trend (the fruiting trigger) landing
  within an ideal band (~8–18°C).
- **Humidity** — average forecast humidity over the next 72 hours.
- **Wind** — penalises drying winds.
- **Frost** — a killing frost near the current day zeroes the score.

Water and frost act as gates (either can drop the score to zero);
temperature, humidity, and wind combine as a weighted sum.

## Usage

Requires `requests` and `pandas`:

    pip install requests pandas

Run the script and enter your latitude and longitude when prompted.

## Data

Weather data from the [Open-Meteo API](https://open-meteo.com/)
(UKMO seamless model).

## Limitations

This is a **heuristic index, not a calibrated probability.** The thresholds
are tuned for UK / temperate-climate species and are not fitted against
real observation data. Results outside temperate climates are unreliable.
Use it as a rough guide, not a guarantee — and always identify mushrooms
independently before foraging.
