# Todays Value Added Logistics — Rates & Instructions 2027

Shipping instructions and rates for events import & export (EN / 中文 / 한국어).

Everything is in `index.html`. To change the fuel surcharge, the airfreight Fuel & Security Surcharge, last-updated date or PIN,
edit the `EDIT HERE` block near the top of `index.html`.

Live at https://tval-rates-2027.nl (also https://tval-rates.github.io/rates-2027/)

## International Holidays data (tools/intl)
- `ops_events.txt` – event names from Event OPS 2027, tab OPS, column S
- `city-map.json` – city keyword in an event name → country / region / city
- `holidays-2027.json` – official 2027 public holidays per country
- `python3 tools/intl/build_intl.py` rebuilds the `window.INTL` block in index.html.
  It stops with exit code 2 if an event's city is not in `city-map.json`.
Refreshed every Sunday by a scheduled task.
