"""Audit the public clock experiment with the Python 3.9+ standard library."""

from collections import Counter
import csv
import json
import re
from datetime import timezone
from clocks import (ROOT, PROFILES, TOOLS, base_of, compare, digest, load,
                    local_time, require, transcript)


def verify(root=ROOT / "data"):
    matrix, refs = load(root)
    stats = json.loads((root / "summary.json").read_bytes())
    for name, items in (("settings", matrix), ("references", refs)):
        with (root / (name + ".csv")).open(encoding="utf-8", newline="") as stream:
            rows = list(csv.DictReader(stream))
        expected = [{k: "" if v is None else str(v) for k, v in r.items()} for r in items.values()]
        require(rows == expected, name + " CSV and JSON Lines differ.")
    bases = {}
    for (uid, profile), row in matrix.items():
        base = base_of(row)
        require(profile in PROFILES and digest(base)[:12] == uid, "Check input ID and profile.")
        require(bases.setdefault(uid, base) == base, "Input hash collision.")
        instant = local_time(base).astimezone(timezone.utc).strftime("%Y-%m-%dT%H:%M:00.000Z")
        require(instant == row["utc"], "Wrong instant.")
        require(row["example"] in refs and refs[row["example"]]["input_id"] == uid, "Missing example.")
        require(re.fullmatch("[a-f0-9]{64}", row["ziwei_sha256"]), "Incomplete palace comparison.")
        require(len(row["pillars"].split()) == 4, "Expected four pillars.")
        require(row["onset_status"] in {"CALCULATED", "UNAVAILABLE"}, "Check onset status.")
        if profile.startswith("civil"):
            require(row["bazi_clock"] == row["ziwei_clock"] == f"{base['date']}T{base['time']}:00",
                    "Civil clock shifted.")
        for server in TOOLS:
            seq = list(transcript(server, base, profile))
            require(len(seq) == 4 and [m["params"]["name"] for m in seq[2:]] == list(TOOLS[server]),
                    "Unexpected tool.")
    require(len(bases) == stats["inputs"] == 309 and len(matrix) == stats["rows"], "Input count.")
    require(len({row["utc"] for row in matrix.values()}) == stats["utc_instants"] == 252,
            "Count distinct UTC instants separately.")
    unique, all_records = {}, []
    for key, ref in refs.items():
        uid, profile = ref["input_id"], ref["profile"]
        row = matrix[uid, profile]
        local_time(base_of(row), ref["zone"])
        impact = compare(row, matrix)
        bazi = bool(impact["changed_pillars"])
        zw = impact["ziwei_changed"]
        result = "both" if bazi and zw else "bazi_only" if bazi else "ziwei_only" if zw else "same"
        require(unique.setdefault((uid, profile), result) == result, "Duplicate outcome.")
        all_records.append(result)
    require(len(unique) == stats["effective_settings"] == 369 and len(all_records) == stats["cases"],
            "Case count.")
    require(Counter(all_records) == stats["case_differences"] and
            Counter(unique.values()) == stats["unique_differences"], "Omission totals.")
    require(stats["version"] == "1.1.0" and list(PROFILES) == stats["profiles"], "Different edition.")
    contrasts = {"civil_00__solar_00", "civil_23__solar_23",
                 "civil_00__civil_23", "solar_00__solar_23"}
    require(set(stats["fixed_input_comparisons"]) == contrasts, "Four controlled comparisons required.")
    for pair, result in stats["fixed_input_comparisons"].items():
        left, right = pair.split("__")
        counts = Counter()
        for uid in bases:
            a, b = matrix[uid, left], matrix[uid, right]
            p = a["pillars"] != b["pillars"]
            z = a["ziwei_sha256"] != b["ziwei_sha256"]
            counts.update(bazi=int(p), ziwei=int(z), either=int(p or z), both=int(p and z))
        require(counts == result, "Controlled comparison changed.")
    return stats


if __name__ == "__main__":
    verified = verify()
    print(f"{verified['cases']} cases, {verified['effective_settings']} effective settings, "
          f"{verified['inputs']} inputs, {verified['rows']} rows checked.")
    print(json.dumps(verified["case_differences"], sort_keys=True))
