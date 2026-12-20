#!/usr/bin/env python3
"""Rebuild the International Holidays data block in index.html.

Inputs (this folder):
  ops_events.txt      one event name per line, copied from Event OPS 2027, tab OPS, column S
  city-map.json       city keyword in an event name -> country, region code, city shown on the page
  holidays-2027.json  per country: names (EN/ZH/KO), region names, source, holidays
                      holiday = [date, local name, English name, scope]
                      scope: null = nationwide, {"r":[region codes]}, {"c":[cities]}, optional "note"

Usage:  python3 build_intl.py [--date DD/MM/YYYY]
Prints unmatched events and countries without holiday data; exits 2 if any event is unmatched,
so a new city must be added to city-map.json before the page is rebuilt.
"""
import json, re, sys, datetime, pathlib

HERE = pathlib.Path(__file__).resolve().parent
PAGE = HERE.parent.parent / "index.html"

events = [l.strip() for l in (HERE / "ops_events.txt").read_text(encoding="utf-8").splitlines() if l.strip()]
cmap = json.loads((HERE / "city-map.json").read_text(encoding="utf-8"))
hol = json.loads((HERE / "holidays-2027.json").read_text(encoding="utf-8"))

by_country, unmatched = {}, []
for e in events:
    for m in cmap:
        if m["match"].lower() in e.lower():
            cc = by_country.setdefault(m["country"], {})
            cc.setdefault(m["city"], {"reg": m["region"], "events": []})["events"].append(e)
            break
    else:
        unmatched.append(e)

nl_events = sum(len(v["events"]) for v in by_country.pop("NL", {}).values())
countries, missing = [], []
for c, cities in sorted(by_country.items(), key=lambda x: -sum(len(y["events"]) for y in x[1].values())):
    meta = hol["countries"].get(c)
    if not meta or not meta.get("hol"):
        missing.append(c)
    meta = meta or {"n": [c, c, c], "reg": {}, "src": ""}
    countries.append({
        "c": c, "n": meta["n"], "reg": meta.get("reg", {}), "src": meta.get("src", ""),
        "cities": [{"city": k, "reg": v["reg"], "events": v["events"]}
                   for k, v in sorted(cities.items(), key=lambda x: -len(x[1]["events"]))],
        "hol": meta.get("hol"),
    })

date = sys.argv[sys.argv.index("--date") + 1] if "--date" in sys.argv else datetime.date.today().strftime("%d/%m/%Y")
data = {"year": hol["year"], "updated": date, "nlEvents": nl_events, "countries": countries}
block = "window.INTL = " + json.dumps(data, ensure_ascii=False, separators=(",", ":")) + ";"

page = PAGE.read_text(encoding="utf-8")
cur = re.search(r"window\.INTL = (\{.*?\});(?=\n)", page, flags=re.S)
if cur:
    old = json.loads(cur.group(1)); old.pop("updated", None)
    if old == {k: v for k, v in data.items() if k != "updated"}:
        data["updated"] = json.loads(cur.group(1)).get("updated", date)
        block = "window.INTL = " + json.dumps(data, ensure_ascii=False, separators=(",", ":")) + ";"
new, n = re.subn(r"window\.INTL = \{.*?\};(?=\n)", lambda _: block, page, count=1, flags=re.S)
if n != 1:
    sys.exit("INTL block not found in index.html")

print(f"events: {len(events)}  NL: {nl_events}  countries: " +
      ", ".join(f'{x["c"]} {sum(len(y["events"]) for y in x["cities"])}' for x in countries))
if missing:
    print("countries without holiday data (shown as 'will be added'):", ", ".join(missing))
if unmatched:
    print("UNMATCHED events (add the city to city-map.json):")
    for e in unmatched:
        print("  -", e)
    sys.exit(2)
if new != page:
    PAGE.write_text(new, encoding="utf-8")
    print("index.html updated")
else:
    print("no change")
