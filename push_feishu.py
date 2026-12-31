"""SideStar -> Feishu push.

Usage: FEISHU_WEBHOOK=<url> python push_feishu.py [YYYY-MM-DD]
Reads data/days/<date>.json and posts a text message to the Feishu bot webhook.
Stdlib only.
"""
import json
import os
import sys
import urllib.request
from datetime import datetime, timedelta, timezone

BJ = timezone(timedelta(hours=8))
date = sys.argv[1] if len(sys.argv) > 1 else datetime.now(BJ).strftime("%Y-%m-%d")
here = os.path.dirname(os.path.abspath(__file__))
path = os.path.join(here, "data", "days", date + ".json")

webhook = os.environ.get("FEISHU_WEBHOOK", "")
if not webhook:
    sys.exit("FEISHU_WEBHOOK not set")
if not os.path.exists(path):
    sys.exit("no data for " + date)

with open(path, encoding="utf-8") as f:
    data = json.load(f)

picks = data.get("picks", [])[:10]
lines = ["[SideStar] Daily GitHub Gaining Stars Ranking " + data.get("date", date)]
for p in picks:
    lines.append(
        "%d. %s  +%s* %s %s / %sh"
        % (
            p.get("rank", 0),
            p.get("full_name", p.get("name", "")),
            p.get("gained", "?"),
            p.get("grade", ""),
            p.get("form", ""),
            p.get("hours", "?"),
        )
    )
    lines.append("   " + p.get("url", ""))

payload = json.dumps({"msg_type": "text", "content": {"text": "\n".join(lines)}})
req = urllib.request.Request(
    webhook, data=payload.encode("utf-8"), headers={"Content-Type": "application/json"}
)
with urllib.request.urlopen(req, timeout=20) as resp:
    print(resp.read().decode("utf-8"))
