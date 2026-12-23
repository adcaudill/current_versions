# current_versions (retired)

**This repository is retired, and its data is no longer updated** (last on 23 December 2026).

The data now lives in [yawast](https://github.com/adcaudill/yawast2), which it was made for, in a new format with end-of-life dates:

- [`internal/versions/software.json`](https://github.com/adcaudill/yawast2/blob/main/internal/versions/software.json): each product's newest release, its release lines, and when support for each ends, updated twice a week.
- [`internal/versions/sources.yaml`](https://github.com/adcaudill/yawast2/blob/main/internal/versions/sources.yaml): the products and where their versions come from. Corrections are welcome there.

`current_versions.json` stays here, unchanged, for tools that still read it. What it says gets older every day: releases after that date are unknown to it. For the same data from its main source, see [endoflife.date](https://endoflife.date/).

What follows describes the repository as it was.

---

## About

A JSON file containing the current version of various server software packages. This is intended for use with security scanning tools.

### Getting the file

For now, the easiest way to access the file is via: https://raw.githubusercontent.com/adcaudill/current_versions/main/current_versions.json

### Format

Each entry under `software` maps release lines to the newest version available for them:

```json
"nginx": {
	"latest": "1.31.10",
	"1.31": "1.31.10",
	"1.30": "1.30.8"
}
```

* `latest` is always present: the newest release of the product. Existing consumers can rely on it alone.
* Other keys are `major.minor` release lines that are still maintained, each mapped to that line's newest version. For nginx these are the mainline (odd minor) and stable (even minor) lines.
* When a product lists release lines, a line that is **not** listed is no longer maintained.
* A line may map to a version on a different line when its users should upgrade to that one (for example, Apache Tomcat `10.0` maps to the newest `10.1` release).
* A product with both release lines and rolling releases has a key for each. Jenkins: `jenkins` lists the maintained LTS lines (`2.580` → `2.580.3`, and `latest`, the newest LTS release); `jenkins_weekly` has only `latest`, the newest weekly release (two-part versions, such as `2.594`).

### Sources

Every entry is updated daily by a script in [`scripts/`](scripts), and changes arrive as an automated pull request:

| Entry | Source |
|-------|--------|
| `apache_httpd` | httpd.apache.org |
| `apache_tomcat` | tomcat.apache.org |
| `nginx` | nginx.org |
| `openssh` | the portable releases on cdn.openbsd.org (`latest` only, without the portable patch level: OpenSSH maintains only its latest release) |
| `dropbear` | the release tags of [mkj/dropbear](https://github.com/mkj/dropbear) (`latest` only) |
| `aiohttp`, `apache_druid`, `apache_hugegraph`, `apache_ofbiz`, `apache_superset` | their GitHub releases, or tags for OFBiz (`update_github_releases.py`, `latest` only: each maintains only its newest release; add a product by adding it to `PRODUCTS`) |
| `php` | php.net |
| `wordpress` | wordpress.org |
| `openssl`, `python`, `perl`, `kibana`, `jira` (Jira Software), `confluence`, `apache_airflow`, `apache_spark`, `grafana`, `jetty` (Eclipse Jetty), `jenkins`, `jenkins_weekly` | [endoflife.date](https://endoflife.date) (`update_endoflife.py`; add a product by adding it to `PRODUCTS`) |

`aspnet`, `aspnet_mvc`, and `iis` change rarely and are maintained by hand.

### Updates

If you find a package listed with an outdated version number, please open a PR to correct it! Thanks!

### License

This data is licensed under the MIT license, and is thus available under very liberal terms. See the [LICENSE](https://github.com/adcaudill/current_versions/blob/main/LICENSE) file for details.
