"""Reproduce the published aggregates using only anonymous measurement rows."""
import csv
from pathlib import Path
from statistics import median

def summary(rows):
    assert all(int(x["decoder_frames"])>0 for x in rows)
    return dict(points=len(rows), files=len({x["file"] for x in rows}),
                seconds=round(sum(float(x["seconds"]) for x in rows),3),
                rated=round(sum(float(x["rated_seconds"]) for x in rows),3),
                frames=sum(int(x["decoder_frames"]) for x in rows),
                dropped=sum(int(x["discarded_run"]) for x in rows),
                gaps_measured=sum(int(x["intervals"]) for x in rows),
                median_max_ms=median(float(x["max_gap_ms"]) for x in rows if x["max_gap_ms"]),
                max_ms=max(float(x["max_gap_ms"] or 0) for x in rows),
                startup_ms=max(float(x["startup_gap_ms"] or 0) for x in rows),
                flags=sum(int(x["passed"])==0 for x in rows))

def results():
    path=Path(__file__).resolve().parents[1]/"docs"/"measurements.csv"
    with path.open(newline="") as src:
        data=list(csv.DictReader(src))
    baseline=[x for x in data if x["run"]=="baseline"]
    latest={x["point"]:x for x in data if x["mode"]=="normal"}
    rows=list(latest.values())
    assert len(data)==242 and len(latest)==188
    for name,group in [("Baseline",baseline),("Retest",[x for x in data if x["run"]=="retest"]),
                       ("Latest per point",rows),("4K movies",[x for x in rows if x["group"]=="4K"])]:
        print(name,summary(group))
    for row in baseline:
        if row["passed"]=="0":
            current=latest[row["point"]]
            print(row["point"],row["max_gap_ms"],"->",current["max_gap_ms"],"ms")

if __name__=="__main__":
    results()
