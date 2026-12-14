#!/usr/bin/env python3
"""Record the latest Dropbear release ("latest": "2025.88"), from the
release tags of its repository (DROPBEAR_2025.88). Dropbear maintains only
its latest release."""
import json
import re
import sys
from urllib.request import Request, urlopen

JSON_PATH = "../current_versions.json"
TAGS_URL = "https://api.github.com/repos/mkj/dropbear/tags?per_page=100"
TAG_RE = re.compile(r"^DROPBEAR_(\d{4})\.(\d+)$")


def latest_dropbear():
    try:
        req = Request(TAGS_URL, headers={"Accept": "application/vnd.github+json", "User-Agent": "current-versions"})
        with urlopen(req) as response:
            tags = json.load(response)
    except Exception as e:
        print(f"Error fetching Dropbear releases: {e}", file=sys.stderr)
        return None
    releases = set()
    for t in tags:
        m = TAG_RE.match(t.get("name", ""))
        if m:
            releases.add((int(m.group(1)), int(m.group(2))))
    if not releases:
        return None
    year, n = max(releases)
    version = f"{year}.{n}"
    print(f"Found Dropbear {version}")
    return version


def main():
    version = latest_dropbear()
    if not version:
        print("Could not determine the latest Dropbear release.", file=sys.stderr)
        sys.exit(1)
    with open(JSON_PATH, "r", encoding="utf-8") as f:
        data = json.load(f)
    entry = {"latest": version}
    if data["software"].get("dropbear") == entry:
        print(f"Dropbear is already up to date: {entry}")
        return
    data["software"]["dropbear"] = entry
    with open(JSON_PATH, "w", encoding="utf-8") as f:
        json.dump(data, f, indent="\t")
    print(f"Updated Dropbear to {entry}")


if __name__ == "__main__":
    main()
