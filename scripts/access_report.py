"""Hourly access report for the Coherence Gate demo on Cloud Run.

Reads the service's request logs (read-only, `gcloud logging read`) and prints who visited,
which pages they opened, what they used, and where they came from. No state, no writes.

    uv run python scripts/access_report.py --since 1h [--service coherence-gate-demo] [--project signal-intel-prod]
"""
from __future__ import annotations

import argparse
import collections
import json
import subprocess
import sys

NOISE = ("/favicon.ico", "/api/status/", "/api/state")   # polling and browser chrome, not a person's action


def fetch(project: str, service: str, since: str, limit: int) -> list[dict]:
    flt = (f'resource.type="cloud_run_revision" AND resource.labels.service_name="{service}" '
           f'AND logName:"requests"')
    out = subprocess.run(["gcloud", "logging", "read", flt, "--project", project, f"--freshness={since}",
                          f"--limit={limit}", "--format=json"], capture_output=True, text=True, check=False)
    if out.returncode != 0:
        sys.exit(f"gcloud logging read failed: {out.stderr.strip()[:300]}")
    return json.loads(out.stdout or "[]")


def path_of(url: str) -> str:
    url = url.split("?")[0]
    parts = url.split("/", 3)
    return "/" + parts[3] if len(parts) > 3 else "/"


def agent_label(ua: str) -> str:
    ua = ua or "?"
    for key, label in (("CrOS", "ChromeOS/Chrome"), ("iPhone", "iPhone"), ("Android", "Android"),
                       ("Macintosh", "Mac"), ("Windows", "Windows"), ("Linux", "Linux"),
                       ("bot", "bot"), ("curl", "curl"), ("python", "python")):
        if key.lower() in ua.lower():
            return label
    return ua[:40]


def main() -> None:
    ap = argparse.ArgumentParser()
    ap.add_argument("--project", default="signal-intel-prod")
    ap.add_argument("--service", default="coherence-gate-demo")
    ap.add_argument("--since", default="1h", help="gcloud freshness window, e.g. 1h, 6h, 2d")
    ap.add_argument("--limit", type=int, default=1000)
    ap.add_argument("--own-ip", default="", help="your own IP, reported separately so you are not counted as a visitor")
    ap.add_argument("--timeline", action="store_true", help="also print every click per visitor in time order")
    a = ap.parse_args()

    rows = fetch(a.project, a.service, a.since, a.limit)
    if not rows:
        print(f"{a.service}: no requests in the last {a.since}.")
        return
    ts = sorted(r["timestamp"] for r in rows)
    visitors: dict[str, dict] = {}
    for r in rows:
        h = r.get("httpRequest", {})
        ip = h.get("remoteIp", "?")
        v = visitors.setdefault(ip, {"hits": 0, "pages": collections.Counter(), "agents": collections.Counter(),
                                     "referers": collections.Counter(), "first": r["timestamp"], "last": r["timestamp"],
                                     "errors": 0, "posts": collections.Counter(), "clicks": []})
        v["hits"] += 1
        v["clicks"].append((r["timestamp"], h.get("requestMethod", "?"), path_of(h.get("requestUrl", "")), str(h.get("status", "?"))))
        p = path_of(h.get("requestUrl", ""))
        if not p.startswith(NOISE):
            v["pages"][p] += 1
        if h.get("requestMethod") == "POST":
            v["posts"][p] += 1
        v["agents"][agent_label(h.get("userAgent", ""))] += 1
        if h.get("referer") and a.service not in h["referer"]:
            v["referers"][h["referer"][:80]] += 1
        if int(h.get("status", 0) or 0) >= 400:
            v["errors"] += 1
        v["first"] = min(v["first"], r["timestamp"]); v["last"] = max(v["last"], r["timestamp"])

    print(f"{a.service} · last {a.since} · {len(rows)} requests from {len(visitors)} IP(s) · {ts[0][11:19]}Z to {ts[-1][11:19]}Z")
    for ip, v in sorted(visitors.items(), key=lambda kv: -kv[1]["hits"]):
        who = "you" if ip == a.own_ip else ip
        agents = ", ".join(k for k, _ in v["agents"].most_common(2))
        print(f"\n{who} · {v['hits']} requests · {v['first'][11:19]}Z to {v['last'][11:19]}Z · {agents}"
              + (f" · {v['errors']} error responses" if v["errors"] else ""))
        if v["pages"]:
            print("  pages: " + ", ".join(f"{p} x{n}" if n > 1 else p for p, n in v["pages"].most_common(8)))
        else:
            print("  pages: only polling / favicon")
        if v["posts"]:
            print("  actions (POST): " + ", ".join(f"{p} x{n}" for p, n in v["posts"].most_common(5)))
        if v["referers"]:
            print("  came from: " + ", ".join(k for k, _ in v["referers"].most_common(3)))
        if a.timeline:
            for t, m, p, st in sorted(v["clicks"]):
                if not p.startswith(NOISE):
                    print(f"    {t[:10]} {t[11:19]}Z  {m:4} {p}  {st}")


if __name__ == "__main__":
    main()
