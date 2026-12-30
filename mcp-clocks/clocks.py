"""FatePal. Prepare aligned, explicit BaZi and Zi Wei MCP requests offline."""

import argparse
from datetime import datetime, timedelta, timezone
from hashlib import sha256
import json
import math
from pathlib import Path
import re
import sys
from zoneinfo import ZoneInfo, ZoneInfoNotFoundError

ROOT = Path(__file__).resolve().parent
PROFILES = ("civil_00", "civil_23", "solar_00", "solar_23")
FIELDS = ("date", "time", "latitude", "longitude", "offset", "gender")
PALACES = ("lifePalaceIndex", "bodyPalaceIndex", "fiveElementsClass", "palaces", "transformations")
TOOLS = {"fatepal": ("local_chart", "local_ziwei_palaces"),
         "openfate": ("calculate_bazi_chart", "calculate_ziwei_chart")}


def require(ok, message):
    if not ok:
        raise ValueError(message)


def compact(value):
    return json.dumps(value, ensure_ascii=False, separators=(",", ":"), allow_nan=False)


def digest(value):
    data = json.dumps(value, ensure_ascii=False, sort_keys=True,
                      separators=(",", ":"), allow_nan=False).encode("utf-8")
    return sha256(data).hexdigest()


def read_lines(file):
    with file.open(encoding="utf-8") as source:
        return [json.loads(line) for line in source if line.strip()]


def load(data=ROOT / "data"):
    settings = read_lines(data / "settings.jsonl")
    refs = read_lines(data / "references.jsonl")
    matrix = {(r["input_id"], r["profile"]): r for r in settings}
    index = {r["case"]: r for r in refs}
    require(len(matrix) == len(settings) == 1236 and len(index) == len(refs) == 371,
            "Check the data files and the edition.")
    return matrix, index


def local_time(record, zone=None):
    """Validate a minute with a known UTC offset. An offset already includes DST."""
    require(isinstance(record, dict) and set(record) == set(FIELDS), "Expected " + ", ".join(FIELDS))
    text = f"{record['date']}T{record['time']}"
    require(re.fullmatch(r"[0-9]{4}-[0-9]{2}-[0-9]{2}T[0-9]{2}:[0-9]{2}", text),
            "Use YYYY-MM-DD and HH:mm.")
    try:
        wall = datetime.fromisoformat(text)
    except ValueError as error:
        raise ValueError("Invalid date or minute.") from error
    require(1901 <= wall.year <= 2098, "Use a year from 1901 through 2098.")
    for key in ("offset", "longitude", "latitude"):
        require(type(record[key]) in (int, float) and abs(record[key]) <= 180 and math.isfinite(record[key]),
                f"Invalid {key}.")
    hrs = record["offset"]
    require(-12 <= hrs <= 14 and abs(hrs * 60 - round(hrs * 60)) < 1e-8, "Use an offset in whole minutes.")
    require(abs(record["latitude"]) < 90, "Latitude must be between the poles.")
    require(record["gender"] in ("male", "female"), "Select the engine parameter male or female.")
    aware = wall.replace(tzinfo=timezone(timedelta(minutes=round(hrs * 60))))
    if zone is not None:
        require(isinstance(zone, str) and len(zone) <= 96 and
                re.fullmatch(r"UTC|[A-Za-z_]+(?:/[A-Za-z0-9_+-]+)+", zone),
                "Check the IANA zone.")
        try:
            observed = aware.astimezone(ZoneInfo(zone))
        except (ValueError, ZoneInfoNotFoundError) as error:
            raise ValueError("Unknown zone or unavailable system time-zone data.") from error
        require(observed.replace(tzinfo=None) == wall and observed.utcoffset() == aware.utcoffset(),
                "This offset does not occur at that local minute in the selected zone.")
    return aware


def arguments(server, base, profile, zone=None):
    require(profile in PROFILES, "Choose an explicit clock and day boundary.")
    require(server in TOOLS, "Choose a supported MCP server.")
    at = local_time(base, zone)
    solar = profile.startswith("solar_")
    midnight = profile.endswith("_00")
    if server == "fatepal":
        birth = dict(base, solar=solar, midnight=midnight)
        if zone:
            birth["timeZone"] = zone
        return (dict(input=birth, includeClocks=True, includeCycle=True), dict(input=birth, language="en"))
    chart = dict(year=at.year, month=at.month, day=at.day, hour=at.hour, minute=at.minute, second=0,
                 gender=base["gender"], longitude=base["longitude"], timezone=base["offset"],
                 dstOffset=0, enableTrueSolarTime=solar,
                 dayBoundaryMode="MIDNIGHT_00" if midnight else "ZI_HOUR_23")
    palaces = dict(datetime=at.isoformat(), gender=base["gender"], longitude=base["longitude"],
                   clock="apparent-solar" if solar else "civil", leapMonth="split-halves",
                   dayBoundary="midnight" if midnight else "zi-23")
    return chart, palaces


def transcript(server, base, profile, zone=None):
    values = arguments(server, base, profile, zone)
    yield dict(jsonrpc="2.0", id=1, method="initialize",
               params=dict(protocolVersion="2025-11-25", capabilities={},
                           clientInfo=dict(name="fatepal-clock-check", version="1.1.0")))
    yield dict(jsonrpc="2.0", method="notifications/initialized")
    for i, (name, args) in enumerate(zip(TOOLS[server], values), 2):
        yield dict(jsonrpc="2.0", id=i, method="tools/call", params=dict(name=name, arguments=args))


def base_of(row):
    return {k: row[k] for k in FIELDS}


def compare(row, matrix):
    """Compare the selected profile with separately observed omissions."""
    uid = row["input_id"]
    b = matrix[uid, "solar_23"]
    z = matrix[uid, "civil_23"]
    changes = [k for k, x, y in zip(("year", "month", "day", "hour"), row["pillars"].split(),
                                    b["pillars"].split()) if x != y]
    return dict(changed_pillars=changes, ziwei_changed=row["ziwei_sha256"] != z["ziwei_sha256"],
                omitted=dict(pillars=b["pillars"], bazi_clock=b["bazi_clock"], ziwei_clock=z["ziwei_clock"],
                             ziwei_date=z["ziwei_date"], life=z["life"], body=z["body"]))


def unique_fields(values):
    data = dict(values)
    require(len(data) == len(values), "Duplicate fields.")
    return data


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("case", nargs="?", help="Printed ID, e.g. FPX-025-B or beijing-2")
    parser.add_argument("--profile", choices=PROFILES)
    parser.add_argument("--requests", choices=TOOLS)
    parser.add_argument("--stdin", action="store_true", help="Prepare requests from one explicit JSON object on stdin")
    opts = parser.parse_args()
    if opts.stdin:
        require(opts.requests and opts.profile and not opts.case, "--stdin requires --profile and --requests, no case ID.")
        payload = sys.stdin.buffer.read(4097)
        require(0 < len(payload) <= 4096, "Supply one short record.")
        try:
            base = json.loads(payload.decode("utf-8"), object_pairs_hook=unique_fields)
        except (UnicodeError, json.JSONDecodeError, RecursionError, ValueError) as error:
            raise ValueError("Invalid or ambiguous JSON.") from error
        require(isinstance(base, dict), "Expected an object.")
        if "timeZone" in base:
            require(isinstance(base["timeZone"], str), "Supply a zone name or omit timeZone.")
        zone = base.pop("timeZone", None)
        profile = opts.profile
    else:
        matrix, index = load()
        key = opts.case or "FPX-025-B"
        require(key in index, "Unknown case. IDs are case sensitive.")
        ref = index[key]
        zone = ref["zone"]
        profile = opts.profile or ref["profile"]
        row = matrix[ref["input_id"], profile]
        base = base_of(row)
        if not opts.requests:
            print(json.dumps(dict(case=key, recorded_profile=ref["profile"], selected=row,
                                  comparison=compare(row, matrix)), indent=2, ensure_ascii=False))
            return
    for message in transcript(opts.requests, base, profile, zone):
        print(compact(message))


if __name__ == "__main__":
    try:
        main()
    except (ValueError, OverflowError, OSError) as exc:
        raise SystemExit(str(exc)) from None
