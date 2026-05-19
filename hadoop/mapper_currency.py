#!/usr/bin/env python
import sys

for line in sys.stdin:
    line = line.strip()
    if not line or line.startswith("source,"):
        continue

    parts = line.split(",")
    if len(parts) < 5:
        continue

    source = parts[0]
    date = parts[3]
    rate = parts[4]

    try:
        rate_value = float(rate)
    except ValueError:
        continue

    print("%s\t%s\t%s" % (source, rate_value, date))