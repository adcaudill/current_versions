#!/usr/bin/env python3
import json
import re
import sys
from urllib.request import urlopen

JSON_PATH = "../current_versions.json"
NGINX_DOWNLOAD_URL = "https://nginx.org/en/download.html"

VERSION_RE = re.compile(r"nginx-(\d+\.\d+\.\d+)\.tar\.gz")


def _section_version(html, start, end):
    """Return the first release tarball version between two section headings."""
    i = html.find(start)
    if i < 0:
        return None
    j = html.find(end, i + len(start)) if end else -1
    section = html[i:j] if j > i else html[i:]
    match = VERSION_RE.search(section)
    return match.group(1) if match else None


def get_nginx_versions():
    """Return (mainline, stable) versions from the nginx download page."""
    try:
        with urlopen(NGINX_DOWNLOAD_URL) as response:
            html = response.read().decode("utf-8")
    except Exception as e:
        print(f"Error fetching nginx versions: {e}", file=sys.stderr)
        return None, None

    mainline = _section_version(html, "Mainline version", "Stable version")
    stable = _section_version(html, "Stable version", "Legacy versions")
    print(f"Found nginx mainline: {mainline}, stable: {stable}")
    return mainline, stable


def branch(version):
    return ".".join(version.split(".")[:2])


def update_json_with_nginx_versions(mainline, stable):
    """Record "latest" (mainline, for backwards compatibility) and one entry
    per maintained line. Lines that are no longer maintained are dropped, so
    consumers can treat any unlisted line as unsupported."""
    try:
        with open(JSON_PATH, "r", encoding="utf-8") as f:
            data = json.load(f)

        entry = {"latest": mainline, branch(mainline): mainline}
        if stable:
            entry[branch(stable)] = stable

        if data["software"].get("nginx") == entry:
            print(f"nginx versions are already up to date: {entry}")
            return False

        data["software"]["nginx"] = entry

        with open(JSON_PATH, "w", encoding="utf-8") as f:
            json.dump(data, f, indent="\t")

        print(f"Updated nginx versions to {entry}")
        return True
    except Exception as e:
        print(f"Error updating JSON: {e}", file=sys.stderr)
        return False


def main():
    mainline, stable = get_nginx_versions()

    if not mainline:
        print("Could not determine latest nginx version.", file=sys.stderr)
        sys.exit(1)
    if not stable:
        print("Warning: could not determine the nginx stable version.", file=sys.stderr)

    update_json_with_nginx_versions(mainline, stable)


if __name__ == "__main__":
    main()
