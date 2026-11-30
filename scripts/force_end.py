#!/usr/bin/env python3
"""Print the first-half force-end timestamp: 04:30 America/Chicago."""
import datetime as dt
from zoneinfo import ZoneInfo
CT = ZoneInfo("America/Chicago")
now = dt.datetime.now(CT)
end = now.replace(hour=4, minute=30, second=0, microsecond=0)
if now.hour >= 12:
    end += dt.timedelta(days=1)
print(end.strftime("%Y-%m-%dT%H:%M:%S"))
