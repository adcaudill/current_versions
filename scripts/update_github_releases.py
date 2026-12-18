#!/usr/bin/env python3
"""Record the latest release ("latest" only) of products that publish
their releases on GitHub and maintain only the newest one, from each
repository's releases (pre-releases and drafts skipped), or from its tags
for a project that tags releases without publishing them.

To track another product, add its current_versions key, repository, tag
pattern (one group per version component), and source to PRODUCTS.
"""
import json
import re
import sys
from urllib.request import Request, urlopen

JSON_PATH = "../current_versions.json"
URLS = {
    "releases": "https://api.github.com/repos/{}/releases?per_page=100",
    "tags": "https://api.github.com/repos/{}/tags?per_page=100",
}

# current_versions key -> (repository, tag pattern, source)
PRODUCTS = {
    "aiohttp": ("aio-libs/aiohttp", re.compile(r"^v(\d+)\.(\d+)\.(\d+)$"), "releases"),
    "apache_druid": ("apache/druid", re.compile(r"^druid-(\d+)\.(\d+)\.(\d+)$"), "releases"),
    "apache_hugegraph": ("apache/hugegraph", re.compile(r"^v?(\d+)\.(\d+)\.(\d+)$"), "releases"),
    "apache_superset": ("apache/superset", re.compile(r"^(\d+)\.(\d+)\.(\d+)$"), "releases"),
    # OFBiz tags its releases (release24.09.09) without publishing them.
    "apache_ofbiz": ("apache/ofbiz-framework", re.compile(r"^release(\d+)\.(\d+)\.(\d+)$"), "tags"),
}


def latest(repo, tag_re, source):
    req = Request(URLS[source].format(repo), headers={"Accept": "application/vnd.github+json", "User-Agent": "current-versions"})
    with urlopen(req, timeout=30) as response:
        items = json.load(response)
    found = {}  # numeric version -> as tagged (OFBiz writes 24.09.09)
    for r in items:
        if r.get("prerelease") or r.get("draft"):
            continue
        m = tag_re.match(r.get("tag_name") or r.get("name", ""))
        if m:
            found[tuple(int(g) for g in m.groups())] = ".".join(m.groups())
    return found[max(found)] if found else None


def main():
    with open(JSON_PATH, "r", encoding="utf-8") as f:
        data = json.load(f)
    failed, changed = [], []
    for key, (repo, tag_re, source) in PRODUCTS.items():
        try:
            version = latest(repo, tag_re, source)
        except Exception as e:
            print(f"Error fetching {repo} releases: {e}", file=sys.stderr)
            version = None
        if not version:
            failed.append(key)
            continue
        entry = {"latest": version}
        if data["software"].get(key) != entry:
            data["software"][key] = entry
            changed.append(f"{key}={version}")
    if changed:
        with open(JSON_PATH, "w", encoding="utf-8") as f:
            json.dump(data, f, indent="\t")
        print("Updated: " + ", ".join(changed))
    else:
        print("All up to date")
    if failed:
        print("Could not determine: " + ", ".join(failed), file=sys.stderr)
        sys.exit(1)


if __name__ == "__main__":
    main()
