#!/usr/bin/env python3
"""Record the latest OpenSSH release ("latest": "10.2"), from the portable
releases on OpenBSD's mirror. OpenSSH maintains only its latest release;
the portable patch level (p1, p2) isn't recorded, as recent servers'
identification strings leave it out."""
import json
import re
import sys
from urllib.request import urlopen

JSON_PATH = "../current_versions.json"
LISTING_URL = "https://cdn.openbsd.org/pub/OpenBSD/OpenSSH/portable/"
TARBALL_RE = re.compile(r"openssh-(\d+)\.(\d+)p(\d+)\.tar\.gz")


def latest_openssh():
    try:
        with urlopen(LISTING_URL) as response:
            html = response.read().decode("utf-8")
    except Exception as e:
        print(f"Error fetching OpenSSH releases: {e}", file=sys.stderr)
        return None
    releases = {(int(a), int(b), int(p)) for a, b, p in TARBALL_RE.findall(html)}
    if not releases:
        return None
    major, minor, _ = max(releases)
    version = f"{major}.{minor}"
    print(f"Found OpenSSH {version}")
    return version


def main():
    version = latest_openssh()
    if not version:
        print("Could not determine the latest OpenSSH release.", file=sys.stderr)
        sys.exit(1)
    with open(JSON_PATH, "r", encoding="utf-8") as f:
        data = json.load(f)
    entry = {"latest": version}
    if data["software"].get("openssh") == entry:
        print(f"OpenSSH is already up to date: {entry}")
        return
    data["software"]["openssh"] = entry
    with open(JSON_PATH, "w", encoding="utf-8") as f:
        json.dump(data, f, indent="\t")
    print(f"Updated OpenSSH to {entry}")


if __name__ == "__main__":
    main()
