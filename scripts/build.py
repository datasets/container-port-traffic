"""Build container port traffic by country and year since 2010 from UN Trade and Development (UNCTAD)
table US.ContPortThroughput (bulk download, a 7-Zip archive holding one CSV).

Writes data/by-country.csv, data/world-and-regions.csv, archive/US_ContPortThroughput.7z and
archive/sources.json. Standard library, plus bsdtar or 7z to unpack. Run: python3 scripts/build.py
"""
import csv
import datetime
import hashlib
import io
import json
import shutil
import subprocess
import time
import urllib.error
import urllib.request
from pathlib import Path

ROOT = Path(__file__).resolve().parent.parent
URL = "https://unctadstat-api.unctad.org/bulkdownload/US.ContPortThroughput/US_ContPortThroughput"
UA = "DataHub (+https://datahub.io)"
MEASURE = "TEU (Twenty foot Equivalent Unit)"
HEADER = ["Year", "Economy", "Economy Label", MEASURE, MEASURE + " Footnote", MEASURE + " Missing value"]
REGIONS = {"5100": "africa", "5200": "americas", "5300": "asia", "5400": "europe", "5500": "oceania"}
NOTES = {"": "", "Estimated": "Estimated",
         "Revised more than 20% in relation to the previous update.": "Revised by more than 20% since the previous release"}


def fetch():
    for attempt in range(1, 6):
        try:
            with urllib.request.urlopen(urllib.request.Request(URL, headers={"User-Agent": UA}), timeout=120) as r:
                return r.read()
        except urllib.error.HTTPError as e:
            if e.code < 500 or attempt == 5:  # a refusal is final; only server faults are retried
                raise
        except (urllib.error.URLError, TimeoutError, ConnectionError):
            if attempt == 5:
                raise
        time.sleep(10 * attempt)


def unpack(path):
    if shutil.which("bsdtar"):
        cmd = ["bsdtar", "-xOf", str(path), "US_ContPortThroughput.csv"]
    else:
        assert shutil.which("7z"), "need bsdtar or 7z to unpack the download"
        cmd = ["7z", "e", "-so", str(path), "US_ContPortThroughput.csv"]
    return subprocess.run(cmd, check=True, capture_output=True).stdout.decode("utf-8-sig")


def write(name, header, rows):
    (ROOT / "data").mkdir(exist_ok=True)
    with open(ROOT / "data" / name, "w", newline="") as f:
        w = csv.writer(f, lineterminator="\n")
        w.writerow(header)
        w.writerows(rows)


def main():
    body = fetch()
    assert body.startswith(b"7z\xbc\xaf\x27\x1c"), "the download is not a 7-Zip archive"
    raw, meta = ROOT / "archive" / "US_ContPortThroughput.7z", ROOT / "archive" / "sources.json"
    if not (raw.exists() and raw.read_bytes() == body and meta.exists()):
        raw.parent.mkdir(exist_ok=True)
        raw.write_bytes(body)
        meta.write_text(json.dumps({"url": URL, "retrieved": datetime.date.today().isoformat(), "bytes": len(body),
                                    "sha256": hashlib.sha256(body).hexdigest()}, indent=2) + "\n")
    reader = csv.DictReader(io.StringIO(unpack(raw)))
    assert reader.fieldnames == HEADER, reader.fieldnames
    with open(ROOT / "scripts" / "economies.csv", newline="") as f:
        economies = {r["unctad_code"]: r for r in csv.DictReader(f)}

    countries, totals = {}, {}
    for r in reader:
        year, code, value = int(r["Year"]), r["Economy"], r[MEASURE]
        note, missing = r[MEASURE + " Footnote"], r[MEASURE + " Missing value"]
        if len(code) == 4:  # world, regions, income and trade groups
            if code == "0000" or code in REGIONS:
                totals[year, code] = int(value)
            continue
        assert code in economies, f"new economy {code} {r['Economy Label']}: add it to scripts/economies.csv"
        assert economies[code]["unctad_name"] == r["Economy Label"], (code, r["Economy Label"])
        if missing == "Not applicable":  # the economy did not exist in that year
            continue
        assert missing in ("", "Not publishable") and bool(value) == (missing == ""), r
        assert note in NOTES, note
        key = (economies[code]["country"], year)
        assert key not in countries, f"two rows for {key}"
        countries[key] = (year, key[0], economies[code]["country_code"], int(value) if value else "",
                          "Not published by UNCTAD" if missing else NOTES[note])

    years = sorted({y for _, y in countries})
    assert years[0] == 2010 and years[-1] >= 2024 and years == list(range(2010, years[-1] + 1)), years
    assert len({(r[0], r[2]) for r in countries.values()}) == len(countries), "country_code and year repeat"
    write("by-country.csv", ["year", "country", "country_code", "teu", "note"], [countries[k] for k in sorted(countries)])

    summary = []
    for y in years:
        world, parts = totals[y, "0000"], [totals[y, c] for c in REGIONS]
        values = [r[3] for r in countries.values() if r[0] == y and r[3] != ""]
        assert abs(sum(parts) - world) <= 5, f"{y}: regions do not add up to the world"  # source rounds each total
        assert 0.98 * world < sum(values) <= world, f"{y}: countries against the world"
        assert len(values) >= 95, f"{y}: only {len(values)} countries with figures"
        china = countries["China", y][3]
        summary.append([y, world, *parts, china, round(100 * china / world, 2), len(values)])
    write("world-and-regions.csv", ["year", "world", *REGIONS.values(), "china", "china_share_percent", "countries_with_figures"], summary)
    print(f"{len(countries)} country rows, {len({k[0] for k in countries})} countries, {years[0]}-{years[-1]}")


if __name__ == "__main__":
    main()
