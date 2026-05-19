#!/usr/bin/env python
import sys

stats = {}

for line in sys.stdin:
    line = line.strip()
    if not line:
        continue

    source, rate, date = line.split("\t")
    rate = float(rate)

    if source not in stats:
        stats[source] = {
            "count": 0,
            "sum": 0.0,
            "min": rate,
            "max": rate,
            "min_date": date,
            "max_date": date,
        }

    stats[source]["count"] += 1
    stats[source]["sum"] += rate

    if rate < stats[source]["min"]:
        stats[source]["min"] = rate
        stats[source]["min_date"] = date

    if rate > stats[source]["max"]:
        stats[source]["max"] = rate
        stats[source]["max_date"] = date

for source, value in stats.items():
    avg = value["sum"] / value["count"]
    print("%s\tcount=%d\tavg=%.6f\tmin=%.6f\tmin_date=%s\tmax=%.6f\tmax_date=%s" % (
        source,
        value["count"],
        avg,
        value["min"],
        value["min_date"],
        value["max"],
        value["max_date"],
    ))