# ouidb-json

JSON (and raw) version of the IEEE OUI database, published from `http://standards-oui.ieee.org/oui/oui.txt`.

It is updated every night by a GitHub Actions workflow ([`.github/workflows/daily-job.yml`](.github/workflows/daily-job.yml)) that runs [`scripts/update_ouidb.py`](scripts/update_ouidb.py), a dependency-free Python script. It only commits when the upstream IEEE data actually changes. The workflow can also be triggered manually from the Actions tab.

To generate the files locally:

```sh
python3 scripts/update_ouidb.py                 # download oui.txt from IEEE and regenerate ouidb.json
python3 scripts/update_ouidb.py --input oui.txt # regenerate ouidb.json from a local oui.txt
```

## Published files

| File | Description |
|---|---|
| `ouidb.json` | The OUI database parsed and converted to JSON |
| `ouidb.json.gz` / `ouidb.json.bz2` | Compressed variants of `ouidb.json` |
| `oui.txt` | The raw IEEE `oui.txt`, mirrored verbatim |
| `oui.txt.gz` / `oui.txt.bz2` | Compressed variants of `oui.txt` |
| `ouidb.schema.json` | JSON Schema describing `ouidb.json` |

This repo also acts as a **mirror of the raw `oui.txt`**. The IEEE host sits behind an anti-bot WAF that blocks many datacenter / cloud IP ranges (the connection is dropped before HTTP), so downloading `oui.txt` directly often fails from CI runners and cloud servers. If that happens to you, fetch it from here instead.

### Direct (raw) URLs

- JSON: `https://raw.githubusercontent.com/leon2035/ouidb-json/master/ouidb.json`
- JSON (gzip): `https://raw.githubusercontent.com/leon2035/ouidb-json/master/ouidb.json.gz`
- JSON (bzip2): `https://raw.githubusercontent.com/leon2035/ouidb-json/master/ouidb.json.bz2`
- Raw `oui.txt`: `https://raw.githubusercontent.com/leon2035/ouidb-json/master/oui.txt`
- Raw `oui.txt` (gzip): `https://raw.githubusercontent.com/leon2035/ouidb-json/master/oui.txt.gz`
- Raw `oui.txt` (bzip2): `https://raw.githubusercontent.com/leon2035/ouidb-json/master/oui.txt.bz2`

### jsDelivr CDN URLs

- JSON: `https://cdn.jsdelivr.net/gh/leon2035/ouidb-json@master/ouidb.json`
- JSON (gzip): `https://cdn.jsdelivr.net/gh/leon2035/ouidb-json@master/ouidb.json.gz`
- JSON (bzip2): `https://cdn.jsdelivr.net/gh/leon2035/ouidb-json@master/ouidb.json.bz2`
- Raw `oui.txt`: `https://cdn.jsdelivr.net/gh/leon2035/ouidb-json@master/oui.txt`
- Raw `oui.txt` (gzip): `https://cdn.jsdelivr.net/gh/leon2035/ouidb-json@master/oui.txt.gz`
- Raw `oui.txt` (bzip2): `https://cdn.jsdelivr.net/gh/leon2035/ouidb-json@master/oui.txt.bz2`

jsDelivr caches branch URLs (`@master`) for up to 12 hours, so the CDN may lag behind the latest commit. To pin a specific version, replace `@master` with a commit hash (e.g. `@b57a48f`).

## JSON format
```
[
  {
    "prefix": "000000",
    "organization": {
      "name": "Xerox Corporation",
      "address": {
        "line1": "M/S 105-50C",
        "line2": "Webster  NY  14580",
        "countryCode": "US"
      }
    }
  }
  ....
  {
    "prefix": "FCFFAA",
    "organization": {
    "name": "IEEE Registration Authority",
    "address": {
      "line1": "445 Hoes Lane",
      "line2": "Piscataway NJ 08554",
      "countryCode": "US"
    }
  }
}
]
```

## Acknowledgements

This repository is a fork of [jfisbein/ouidb-json](https://github.com/jfisbein/ouidb-json) by [Joan Fisbein](https://github.com/jfisbein). The parsing and normalization rules in `scripts/update_ouidb.py` are adapted from the original Java project [jfisbein/ouidb-to-json-publisher](https://github.com/jfisbein/ouidb-to-json-publisher). Many thanks to the original author for creating and maintaining both projects.

The OUI data itself is published by the [IEEE Registration Authority](https://standards.ieee.org/products-programs/regauth/).
