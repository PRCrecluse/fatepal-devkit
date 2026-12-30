"""Offline regression tests. Run from this directory with python3 -m unittest."""

from datetime import timezone
import json
import math
from pathlib import Path
import shutil
import subprocess
import sys
from tempfile import TemporaryDirectory
import unittest

from build import build
from clocks import (PROFILES, ROOT, arguments, base_of, compact, compare, load,
                    local_time, transcript)
from verify import verify


class ClockTest(unittest.TestCase):
    @classmethod
    def setUpClass(cls):
        cls.matrix, cls.refs = load()
        cls.ny = dict(date="2024-11-03", time="01:30", longitude=-74, latitude=40.75,
                      offset=-4, gender="female")
        cls.zone = "America/New_York"

    def row(self, key, profile=None):
        ref = self.refs[key]
        return self.matrix[ref["input_id"], profile or ref["profile"]]

    def cli(self, *args, payload=b"", ok=True):
        run = subprocess.run([sys.executable, "-B", str(ROOT / "clocks.py"), *args],
                             cwd=ROOT.parent, input=payload, capture_output=True)
        self.assertEqual(run.returncode == 0, ok, run.stderr)
        if not ok:
            self.assertFalse(run.stdout)
            self.assertNotIn(b"Traceback", run.stderr)
            self.assertNotIn(b"test-address", run.stderr)
        return run.stdout

    def test_totals(self):
        counts = verify()
        self.assertEqual(counts["case_differences"],
                         dict(same=239, bazi_only=69, ziwei_only=18, both=45))
        self.assertEqual(counts["unique_differences"],
                         dict(same=238, bazi_only=68, ziwei_only=18, both=45))
        hidden = 0
        for key in self.refs:
            row = self.row(key)
            answer = compare(row, self.matrix)
            hidden += answer["ziwei_changed"] and all(
                row[k] == answer["omitted"][k] for k in ("life", "body"))
        self.assertEqual(hidden, 42)

    def test_repeat_occurrences(self):
        for case, alias in (("FPX-049-A", "new-york-1"), ("FPX-049-B", "new-york-2")):
            self.assertEqual(self.row(case), self.row(alias))
        self.assertNotEqual(self.row("new-york-1")["utc"], self.row("new-york-2")["utc"])

    def test_folds_and_gaps(self):
        for offset, utc_hour in ((-4, 5), (-5, 6)):
            t = local_time(dict(self.ny, offset=offset), self.zone)
            self.assertEqual(t.astimezone(timezone.utc).hour, utc_hour)
            with self.assertRaises(ValueError):
                local_time(dict(self.ny, date="2024-03-10", time="02:30", offset=offset), self.zone)
        with self.assertRaises(ValueError):
            local_time(dict(self.ny, offset=-6), self.zone)

    def test_fixed_offsets(self):
        for offset, zone in ((5.75, "+05:45"), (-3.5, "-03:30"), (0, "+00:00"), (14, "+14:00")):
            a, b = arguments("openfate", dict(self.ny, offset=offset), "civil_00")
            self.assertEqual(a["timezone"], offset)
            self.assertEqual(a["dstOffset"], 0)
            self.assertTrue(b["datetime"].endswith(zone))

    def test_invalid_fields(self):
        for change in (dict(date="2023-02-29"), dict(time="24:00"), dict(time="02:50:01"),
                       dict(date="2099-05-20"), dict(date="1900-12-31"), dict(offset=14.1),
                       dict(offset=-13), dict(offset=5.555), dict(offset=True), dict(offset="5"),
                       dict(latitude=90), dict(latitude=-90), dict(longitude=-180.1),
                       dict(latitude=math.inf), dict(longitude=math.nan), dict(gender=None),
                       dict(unrelated="field")):
            with self.subTest(change=change), self.assertRaises(ValueError):
                local_time(dict(self.ny, **change))
        for zone in (0, "", "../etc", "Etc//UTC", "Bad/Zone", "/UTC", "x" * 97):
            with self.subTest(zone=zone), self.assertRaises(ValueError):
                local_time(self.ny, zone)
        with self.assertRaises(ValueError):
            arguments("unknown", self.ny, "civil_23")
        with self.assertRaises(ValueError):
            arguments("fatepal", self.ny, "guess")

    def test_adapters(self):
        for profile in PROFILES:
            solar, zero = profile.startswith("solar"), profile.endswith("00")
            fp = list(transcript("fatepal", self.ny, profile, self.zone))
            for msg in fp[2:]:
                self.assertEqual(msg["params"]["arguments"]["input"],
                                 dict(self.ny, solar=solar, midnight=zero, timeZone=self.zone))
            a, b = arguments("openfate", self.ny, profile, self.zone)
            self.assertEqual(a["enableTrueSolarTime"], solar)
            self.assertEqual(a["dayBoundaryMode"], "MIDNIGHT_00" if zero else "ZI_HOUR_23")
            self.assertEqual(b["clock"], "apparent-solar" if solar else "civil")
            self.assertEqual(b["dayBoundary"], "midnight" if zero else "zi-23")
            self.assertEqual(b["datetime"], "2024-11-03T01:30:00-04:00")

    def test_example_and_precision(self):
        example = json.loads(self.cli())
        row = example["selected"]
        self.assertEqual(row, self.row("FPX-025-B"))
        self.assertEqual(row["bazi_clock"], "2024-02-29T00:31:26")
        self.assertEqual(row["pillars"].split()[-1], "壬子")
        self.assertEqual(row["life"], "寅")
        self.assertEqual(example["comparison"]["changed_pillars"], [])
        self.assertEqual(example["comparison"]["omitted"]["life"], "丑")
        z = self.row("FPX-026-B")
        self.assertEqual(z["bazi_clock"][-8:], "02:57:15")
        self.assertEqual(z["ziwei_clock"][-8:], "02:57:16")
        self.assertEqual(self.row("beijing-2", "civil_00")["pillars"].split()[:2], ["甲辰", "丙寅"])
        self.assertEqual(self.row("beijing-2", "solar_00")["pillars"].split()[:2], ["癸卯", "乙丑"])

    def test_commands(self):
        for name in ("openfate", "fatepal"):
            for key in ("new-york-2", "FPX-001-A"):
                lines = self.cli(key, "--requests", name, "--profile", "solar_23").splitlines()
                expected = transcript(name, base_of(self.row(key)), "solar_23", self.refs[key]["zone"])
                self.assertEqual(list(map(json.loads, lines)), list(expected))
        self.cli("unknown", ok=False)

    def test_stdin(self):
        flags = ("--stdin", "--profile", "civil_00", "--requests", "fatepal")
        msg = compact(dict(self.ny, timeZone=self.zone)).encode()
        out = self.cli(*flags, payload=msg)
        self.assertEqual(list(map(json.loads, out.splitlines())),
                         list(transcript("fatepal", self.ny, "civil_00", self.zone)))
        for payload in (b"", b"[]", b"{}", b"\xff", b"[" * 4000, b" " * 4096 + msg,
                        b'{"offset":-5,' + msg[1:], b'{"name":"test-address",' + msg[1:],
                        compact(dict(self.ny, timeZone=None)).encode(), msg + msg):
            self.cli(*flags, payload=payload, ok=False)
        self.cli("FPX-025-B", *flags, payload=msg, ok=False)
        self.cli("--stdin", payload=msg, ok=False)

    def test_data_rejection(self):
        with TemporaryDirectory() as td:
            data = Path(td) / "data"
            shutil.copytree(ROOT / "data", data)
            with (data / "references.csv").open("ab") as stream:
                stream.write(b"bad,row\n")
            with self.assertRaises(ValueError):
                verify(data)

    def test_reproducible_site(self):
        with TemporaryDirectory() as td:
            out = Path(td) / "site"
            build(out)
            build(out)
            for locale in ("", "zh-cn", "zh-tw"):
                self.assertIn("FPX-025-B", (out / locale / "index.md").read_text(encoding="utf-8"))
                self.assertIn("application/ld+json", (out / locale / "index.html").read_text(encoding="utf-8"))
            sample = out / "index.html"
            sample.write_bytes(b"preserve")
            with self.assertRaises(ValueError):
                build(out)
            self.assertEqual(sample.read_bytes(), b"preserve")


if __name__ == "__main__":
    unittest.main()
