"""Offline contract check using an external copy of the FatePal checker."""
import argparse
import json
import subprocess
import sys
from pathlib import Path
from collections import Counter
from hashlib import sha256


def main():
    ap=argparse.ArgumentParser(description=__doc__)
    ap.add_argument("checker", type=Path, help="Path to fatepal_bazi_check.py")
    ap.add_argument("--cases",type=Path,default=Path(__file__).with_name("cases.jsonl"))
    arg=ap.parse_args()
    cmd=[sys.executable,"-IB",str(arg.checker.resolve())]
    version=subprocess.check_output(cmd+["--version"],text=True).strip()
    raw=arg.cases.read_bytes()
    rows=[json.loads(l) for l in raw.decode('utf-8').splitlines()]
    ids=set()
    differences=[]
    for r in rows:
        case=r["id"]
        if case in ids or r["synthetic"] is not True:
            raise ValueError("Duplicate ID or non-synthetic record: "+case)
        ids.add(case)
        p=subprocess.run(cmd+["--json","--",r['input']],capture_output=True,encoding="utf-8",timeout=10)
        result=json.loads(p.stdout)
        order=['format'] if "format" in r["failed"] else ["year","month","day","hour","year_month","day_hour"]
        expected=[(key,"fail" if key in r["failed"] else "skip" if key in r["skipped"] else "pass",
                   {"year_month":r["expected_month"],"day_hour":r["expected_hour"]}.get(key)) for key in order]
        actual=[(i["rule"],i["status"],i.get("expected")) for i in result["checks"]]
        value=[p.returncode,result["ok"],result["pillars"],actual]
        target=[r['exit_code'],r['ok'],r['pillars'],expected]
        if value!=target:
            differences.append({"id":case,"expected":target,"actual":value})
    print(json.dumps(dict(version=version,data_sha256=sha256(raw).hexdigest(),
        count=len(rows),matched=len(rows)-len(differences),categories=Counter(r["category"] for r in rows),
        expected_valid=sum(r['ok'] for r in rows),differences=differences),ensure_ascii=False,indent=2))
    return int(bool(differences) or not rows)


if __name__=="__main__":
    raise SystemExit(main())
