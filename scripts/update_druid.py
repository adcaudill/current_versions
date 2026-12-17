#!/usr/bin/env python3
"""Record the latest Apache Druid release ("latest": "39.0.0"), from the
releases of apache/druid (tagged druid-39.0.0). Druid maintains only its
latest release, so there are no release lines."""
import json
import re
import sys
from urllib.request import Request, urlopen

JSON_PATH = "../current_versions.json"
RELEASES_URL = "https://api.github.com/repos/apache/druid/releases?per_page=100"
TAG_RE = re.compile(r"^druid-(\d+)\.(\d+)\.(\d+)$")


def latest_druid():
    try:
        req = Request(RELEASES_URL, headers={"Accept": "application/vnd.github+json", "User-Agent": "current-versions"})
        with urlopen(req) as response:
            releases = json.load(response)
    except Exception as e:
        print(f"Error fetching Druid releases: {e}", file=sys.stderr)
        return None
    found = set()
    for r in releases:
        if r.get("prerelease") or r.get("draft"):
            continue
        m = TAG_RE.match(r.get("tag_name", ""))
        if m:
            found.add(tuple(int(g) for g in m.groups()))
    if not found:
        return None
    version = ".".join(str(n) for n in max(found))
    print(f"Found Apache Druid {version}")
    return version


def main():
    version = latest_druid()
    if not version:
        print("Could not determine the latest Apache Druid release.", file=sys.stderr)
        sys.exit(1)
    with open(JSON_PATH, "r", encoding="utf-8") as f:
        data = json.load(f)
    entry = {"latest": version}
    if data["software"].get("apache_druid") == entry:
        print(f"Apache Druid is already up to date: {entry}")
        return
    data["software"]["apache_druid"] = entry
    with open(JSON_PATH, "w", encoding="utf-8") as f:
        json.dump(data, f, indent="\t")
    print(f"Updated Apache Druid to {entry}")


if __name__ == "__main__":
    main()
