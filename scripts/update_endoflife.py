#!/usr/bin/env python3
"""Update products whose release data comes from endoflife.date.

For each product in PRODUCTS, this writes the newest release of every
maintained (not end-of-life) release line, plus "latest", the newest of
those. Lines that are end-of-life are left out, which tells consumers they
are no longer maintained (see the README's format notes).

To track another product, add its current_versions key and endoflife.date
product name to PRODUCTS; the product must use numeric major.minor[.patch]
versions.
"""
import json
import re
import sys
from urllib.request import Request, urlopen

JSON_PATH = "../current_versions.json"
API_URL = "https://endoflife.date/api/v1/products/{}"
USER_AGENT = "current_versions-updater (+https://github.com/adcaudill/current_versions)"

# current_versions key -> endoflife.date product
PRODUCTS = {
    "openssl": "openssl",
    "python": "python",
    "perl": "perl",
    "kibana": "kibana",
    "jira": "jira-software",
    "confluence": "confluence",
    "apache_airflow": "apache-airflow",
    "apache_spark": "apache-spark",
    "grafana": "grafana",
    "jetty": "eclipse-jetty",
}

# Products whose release lines and rolling releases are tracked apart:
# endoflife.date product -> (key for its maintained lines, key for its
# newest rolling release). Jenkins: LTS lines (2.580.3, named "2.580") and
# weekly releases (2.594, in the cycle named "2"), which have no lines.
SPLIT = {
    "jenkins": ("jenkins", "jenkins_weekly"),
}

VERSION_RE = re.compile(r"^\d+\.\d+(?:\.\d+)*$")
LINE_RE = re.compile(r"^\d+\.\d+$")


def version_key(v):
    return tuple(int(p) for p in v.split("."))


def fetch_releases(product):
    req = Request(API_URL.format(product), headers={"User-Agent": USER_AGENT, "Accept": "application/json"})
    with urlopen(req, timeout=30) as response:
        doc = json.load(response)
    return doc["result"]["releases"]


def maintained_lines(releases, named_only=False):
    """Map each maintained major.minor line to its newest release. With
    named_only, only releases whose cycle is named as a line count."""
    lines = {}
    for r in releases:
        if r.get("isEol") or not r.get("latest"):
            continue
        if named_only and not LINE_RE.match(r.get("name", "")):
            continue
        version = r["latest"].get("name", "")
        if not VERSION_RE.match(version):
            continue  # pre-releases and non-numeric versions
        line = r.get("name", "")
        if not LINE_RE.match(line):
            line = ".".join(version.split(".")[:2])
        if line not in lines or version_key(version) > version_key(lines[line]):
            lines[line] = version
    return lines


def rolling_latest(releases):
    """The newest maintained release of cycles not named as a line."""
    best = None
    for r in releases:
        if r.get("isEol") or not r.get("latest") or LINE_RE.match(r.get("name", "")):
            continue
        version = r["latest"].get("name", "")
        if VERSION_RE.match(version) and (best is None or version_key(version) > version_key(best)):
            best = version
    return best


def build_entry(lines):
    latest = max(lines.values(), key=version_key)
    entry = {"latest": latest}
    for line in sorted(lines, key=version_key, reverse=True):
        entry[line] = lines[line]
    return entry


def main():
    with open(JSON_PATH, "r", encoding="utf-8") as f:
        data = json.load(f)

    failed = []
    changed = []
    for key, product in PRODUCTS.items():
        try:
            lines = maintained_lines(fetch_releases(product))
        except Exception as e:  # network or format problems: keep existing data
            print(f"Error fetching {product} from endoflife.date: {e}", file=sys.stderr)
            failed.append(key)
            continue
        if not lines:
            print(f"No maintained {product} releases found; keeping existing data.", file=sys.stderr)
            failed.append(key)
            continue
        entry = build_entry(lines)
        if data["software"].get(key) != entry:
            data["software"][key] = entry
            changed.append(f"{key}={entry['latest']}")

    for product, (lines_key, rolling_key) in SPLIT.items():
        try:
            releases = fetch_releases(product)
        except Exception as e:  # network or format problems: keep existing data
            print(f"Error fetching {product} from endoflife.date: {e}", file=sys.stderr)
            failed.extend([lines_key, rolling_key])
            continue
        lines = maintained_lines(releases, named_only=True)
        rolling = rolling_latest(releases)
        if not lines or not rolling:
            print(f"No maintained {product} releases found; keeping existing data.", file=sys.stderr)
            failed.extend([lines_key, rolling_key])
            continue
        for key, entry in ((lines_key, build_entry(lines)), (rolling_key, {"latest": rolling})):
            if data["software"].get(key) != entry:
                data["software"][key] = entry
                changed.append(f"{key}={entry['latest']}")

    if changed:
        with open(JSON_PATH, "w", encoding="utf-8") as f:
            json.dump(data, f, indent="\t")
        print("Updated: " + ", ".join(changed))
    else:
        print("endoflife.date products are already up to date.")
    if failed:
        sys.exit(1)


if __name__ == "__main__":
    main()
