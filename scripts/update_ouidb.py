#!/usr/bin/env python3
"""Download the IEEE OUI database (oui.txt) and convert it to ouidb.json.

Usage:
    python3 scripts/update_ouidb.py [--input oui.txt] [--out-dir .]

Without --input, oui.txt is downloaded from IEEE and saved verbatim to
<out-dir>/oui.txt. ouidb.json is always regenerated. Standard library only.
"""

import argparse
import json
import re
import sys
import time
import urllib.request
from pathlib import Path

OUI_URL = "https://standards-oui.ieee.org/oui/oui.txt"
MIN_RECORDS = 30000  # sanity check: the real file has ~40k entries

# The IEEE host sits behind an anti-bot WAF; look like a browser.
HEADERS = {
    "User-Agent": "Mozilla/5.0 (Windows NT 10.0; Win64; x64) AppleWebKit/537.36 "
                  "(KHTML, like Gecko) Chrome/134.0.0.0 Safari/537.36",
    "Accept": "text/html,application/xhtml+xml,application/xml;q=0.9,*/*;q=0.8",
    "Accept-Language": "en-US,en;q=0.9",
}


def download(attempts=5, delay=5):
    req = urllib.request.Request(OUI_URL, headers=HEADERS)
    for i in range(attempts):
        try:
            with urllib.request.urlopen(req, timeout=60) as resp:
                return resp.read().decode("utf-8", errors="replace")
        except Exception as e:  # noqa: BLE001 - retry on any network/HTTP error
            print(f"Download attempt {i + 1}/{attempts} failed: {e!r}", file=sys.stderr)
            if i + 1 < attempts:
                time.sleep(delay * 2 ** i)
    raise SystemExit("Failed to download oui.txt")


# ------------------------------------------------------------- normalizing

def clean(text):
    """Tidy whitespace and comma/period spacing of a raw line."""
    t = text.strip().removesuffix(",")
    t = re.sub(r",\.ltd", ". Ltd", t, flags=re.I)
    t = re.sub(r",(\w)", r", \1", t, flags=re.ASCII)  # space after ','
    t = t.replace(" ,", ",")                          # no space before ','
    t = re.sub(r" {2,}", " ", t)
    t = t.replace(" .", ".")
    return t.strip()


def capitalize_words(text, min_len):
    """Title-case words longer than min_len, leaving short words (e.g. 'CO',
    'NY') and words containing '/' or '.' (e.g. 'M/S', 'No.5') untouched."""
    return " ".join(
        w.capitalize() if len(w) > min_len and "/" not in w and "." not in w else w
        for w in text.split()
    )


def replace_suffix(text, suffix, replacement):
    if text.lower().endswith(suffix.lower()):
        return text[: len(text) - len(suffix)] + replacement
    return text


NAME_SUFFIXES = [
    (" Ltd", " Ltd"), (" Inc", " Inc"), (", Inc", " Inc"), (", Ltd", " Ltd"),
    (" Gmbh", " GmbH"), (" Co. Ltd", " Ltd"), (" Co Ltd", " Ltd"), (" CO., LT", " Ltd"),
]


def normalize_name(name):
    name = capitalize_words(name.strip().removesuffix("."), 3)
    name = re.sub(r" Inc\.orporated", " Inc", name, flags=re.I)
    for suffix, replacement in NAME_SUFFIXES:
        name = replace_suffix(name, suffix, replacement)
    return name.replace("Apple Inc", "Apple")


def normalize_address_line(line):
    if not line:
        return None
    line = capitalize_words(line, 2)
    line = replace_suffix(line, " St.", " St")
    line = replace_suffix(line, " Pkwy", " Parkway")
    return line.replace(" AVE.", " Ave.").replace(" BLVD.", " Blvd.")


# ----------------------------------------------------------------- parsing

ADDRESS_FIELDS = ("line1", "line2", "countryCode")


def parse(raw):
    """oui.txt layout per entry:

        28-6F-B9   (hex)        Org name
        286FB9     (base 16)    Org name
                                address line 1   (may be blank)
                                address line 2   (may be blank)
                                country code
    """
    db = {}
    address, slot = None, len(ADDRESS_FIELDS)
    for line in raw.splitlines():
        line = clean(line)
        if "(hex)" in line:
            prefix, _, name = line.partition("(hex)")
            prefix = prefix.replace("-", "").strip().upper()
            address, slot = {}, 0
            # duplicated prefixes exist in oui.txt; the last one wins
            db[prefix] = {"prefix": prefix,
                          "organization": {"name": normalize_name(name), "address": address}}
        elif address is not None and slot < len(ADDRESS_FIELDS) and "(base 16)" not in line:
            value = normalize_address_line(line)
            if value:
                address[ADDRESS_FIELDS[slot]] = value
            slot += 1
    return [db[k] for k in sorted(db)]


def main():
    ap = argparse.ArgumentParser(description=__doc__.splitlines()[0])
    ap.add_argument("--input", type=Path, help="parse a local oui.txt instead of downloading")
    ap.add_argument("--out-dir", type=Path, default=Path("."))
    args = ap.parse_args()

    raw = args.input.read_bytes().decode("utf-8", errors="replace") if args.input else download()
    records = parse(raw)
    if len(records) < MIN_RECORDS:
        raise SystemExit(f"Only {len(records)} records parsed, refusing to overwrite files")

    if not args.input:
        (args.out_dir / "oui.txt").write_bytes(raw.encode("utf-8"))
    (args.out_dir / "ouidb.json").write_bytes(
        json.dumps(records, indent=2, ensure_ascii=False).encode("utf-8"))
    print(f"Wrote {len(records)} records", file=sys.stderr)


if __name__ == "__main__":
    main()
