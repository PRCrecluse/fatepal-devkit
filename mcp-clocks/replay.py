"""Optional live replay against two trusted local Node entry points.

The default checks one synthetic example. --all checks all 1,236 profiles
and checks both omission controls on 309 distinct inputs. It repeats the
35 timed city examples with the time-zone label on the FatePal side.
"""

import argparse
import json
import os
from pathlib import Path
from queue import Queue, Empty
import shutil
import subprocess
import tempfile
from threading import Thread

from clocks import (PALACES, PROFILES, TOOLS, arguments, base_of, compact, digest, load,
                    require, transcript)
from verify import verify


class Client:
    def __init__(self, name, program, node, directory):
        self.n = 0
        self.name = name
        path = Path(program).resolve(strict=True)
        args = [node, str(path)]
        if name == "fatepal":
            args += ["--allow-local-inputs", "--allow-chart-studies"]
        env = {k: os.environ[k] for k in ("SYSTEMROOT", "WINDIR", "LANG", "LC_ALL") if k in os.environ}
        env.update(HOME=directory, USERPROFILE=directory, TZ="UTC", TMPDIR=directory,
                   PATH=str(Path(node).parent), NO_COLOR="1")
        self.proc = subprocess.Popen(args, stdin=subprocess.PIPE, stdout=subprocess.PIPE,
                                     env=env, cwd=directory)
        self.queue = Queue()
        self.thread = Thread(target=self.receive, daemon=True)
        self.thread.start()

    def receive(self):
        try:
            for line in self.proc.stdout:
                self.queue.put(line)
        finally:
            self.queue.put(None)

    def send(self, msg):
        self.proc.stdin.write((compact(msg) + "\n").encode("utf-8"))
        self.proc.stdin.flush()

    def ask(self, method, params):
        self.n += 1
        self.send(dict(jsonrpc="2.0", id=self.n, method=method, params=params))
        while True:
            try:
                line = self.queue.get(timeout=60)
            except Empty as error:
                raise RuntimeError(self.name + " did not answer.") from error
            require(line, self.name + " closed its output.")
            msg = json.loads(line)
            if "id" in msg:
                require(msg["id"] == self.n and "result" in msg, self.name + " returned a protocol error.")
                return msg["result"]

    def start(self, row):
        init = next(transcript(self.name, base_of(row), row["profile"]))
        intro = self.ask("initialize", init["params"])
        identity = intro["serverInfo"]
        expected = {"fatepal": ("fatepal-local", "1.5.0"), "openfate": ("openfate-bazi-mcp", "0.8.0")}
        require((identity["name"], identity["version"]) == expected[self.name], "Check server version.")
        require(intro["protocolVersion"] == "2025-11-25", "Unexpected protocol version.")
        self.send(dict(jsonrpc="2.0", method="notifications/initialized"))
        available = {x["name"] for x in self.ask("tools/list", {})["tools"]}
        require(set(TOOLS[self.name]) <= available, "Required tools unavailable.")

    def calculate(self, row, omission=None, zone=None):
        params = arguments(self.name, base_of(row), row["profile"], zone)
        if omission:
            require(self.name == "openfate", "The omission control uses the OpenFate adapter.")
            for key in ("enableTrueSolarTime", "dayBoundaryMode"):
                del params[0][key]
            for key in ("clock", "dayBoundary"):
                del params[1][key]
            if omission == "defaults":
                del params[0]["dstOffset"]
                del params[1]["leapMonth"]
        output = []
        for tool, payload in zip(TOOLS[self.name], params):
            r = self.ask("tools/call", dict(name=tool, arguments=payload))
            require(not r.get("isError"), "Rejected request for " + tool)
            val = r.get("structuredContent")
            if val is None:
                val = json.loads(r["content"][0]["text"])
            output.append(val["data"] if self.name == "openfate" else val)
        return output

    def close(self):
        try:
            self.proc.stdin.close()
            self.proc.wait(timeout=6)
        except (BrokenPipeError, subprocess.TimeoutExpired):
            if self.proc.poll() is None:
                self.proc.kill()
            self.proc.wait()
        self.thread.join(timeout=1)
        self.proc.stdout.close()


def validate(client, row, other=None, *, baseline=False, zone=None):
    omitted = other is not None
    zw = other if omitted else row
    omission = ("defaults" if baseline else "clock") if omitted else None
    a, z = client.calculate(row, omission, zone)
    label = client.name + " " + row["example"] + " " + row["profile"]
    require(len(z["palaces"]) == 12 and len(z["transformations"]) == 4, label)
    require(digest({k: z[k] for k in PALACES}) == zw["ziwei_sha256"], label + " palaces")
    for key in ("life", "body"):
        require(z["palaces"][z[key + "PalaceIndex"]]["branch"] == zw[key], label + " " + key)
    if client.name == "fatepal":
        pillars = a["summary"]["pillars"]
        bclock = a["clocks"]["baziClock"]
        zclock = a["clocks"]["ziweiClock"]
        date = a["clocks"]["ziweiDate"]
        instant = a["clocks"]["instant"]
        onset = a["cycle"]["status"]
    else:
        b = a["chart"]
        pillars = " ".join(b["pillars"][column]["ganZhi"] for column in ("year", "month", "day", "hour"))
        t = b["calendar"]["calculationSolar"]
        bclock = "{year:04}-{month:02}-{day:02}T{hour:02}:{minute:02}:{second:02}".format(**t)
        zclock, date, instant = (z["timing"][k] for k in ("clockDateTime", "placementDate", "instant"))
        onset = b["daYun"]["timing"]["status"]
        require(b["metadata"]["dstOffset"] == 0 and z["timing"]["leapMonth"] == "split-halves", label)
        if omitted:
            require(a["policy"]["dayBoundaryMode"] == "ZI_HOUR_23" and
                    a["policy"]["trueSolarTimeApplied"] and z["timing"]["clock"] == "civil" and
                    z["timing"]["dayBoundary"] == "zi-23", label + " omitted defaults")
    require([pillars, bclock, onset, instant] ==
            [row["pillars"], row["bazi_clock"], row["onset_status"], row["utc"]], label + " pillars or clock")
    require([zclock, date] == [zw["ziwei_clock"], zw["ziwei_date"]], label + " Zi Wei clock")


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--fatepal", required=True, help="Path to FatePal Local Tools 1.0.0 fatepal.mjs")
    parser.add_argument("--openfate", required=True, help="Path to OpenFate MCP 0.8.0 dist/stdio.js")
    parser.add_argument("--node", default="node")
    modes = parser.add_mutually_exclusive_group()
    modes.add_argument("--case", default="FPX-025-B")
    modes.add_argument("--all", action="store_true")
    opts = parser.parse_args()
    node = shutil.which(opts.node)
    require(node, "Node.js is required.")
    node = str(Path(node).resolve())
    verify()
    matrix, refs = load()
    require(opts.case in refs, "Unknown public ID.")
    selected = refs[opts.case]
    rows = list(matrix.values()) if opts.all else [matrix[selected["input_id"], selected["profile"]]]
    groups = list(dict.fromkeys(x["input_id"] for x in rows))
    with tempfile.TemporaryDirectory() as tmp:
        for tag in ("fatepal", "openfate"):
            client = Client(tag, getattr(opts, tag), node, tmp)
            try:
                client.start(rows[0])
                for row in rows:
                    validate(client, row)
                print(tag, "explicit profiles checked", len(rows), flush=True)
                if tag == "fatepal":
                    zoned = 0
                    for ref in (refs.values() if opts.all else [selected]):
                        if ref["zone"]:
                            for profile in (PROFILES if opts.all else [ref["profile"]]):
                                validate(client, matrix[ref["input_id"], profile], zone=ref["zone"])
                                zoned += 1
                    print(tag, "zone-labelled profiles checked", zoned, flush=True)
                if tag == "openfate":
                    for uid in groups:
                        for baseline in (False, True):
                            validate(client, matrix[uid, "solar_23"], matrix[uid, "civil_23"], baseline=baseline)
                    print(tag, "omission controls checked", 2 * len(groups), flush=True)
            finally:
                client.close()


if __name__ == "__main__":
    main()
