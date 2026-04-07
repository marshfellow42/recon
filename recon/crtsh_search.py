#!/usr/bin/env python3

import argparse
import os
import re
import sys
import requests

import log  # external logger

BANNER = r"""
+-+-+-+-+-+-+-+-+-+-+-+-+-+-+-+-+-+-+-+
|      ..| search crt.sh v 2.0 |..    |
+   site : crt.sh Certificate Search  +
|            Twitter: az7rb           |
+-+-+-+-+-+-+-+-+-+-+-+-+-+-+-+-+-+-+-+
"""

def help_message():
    print("Options:\n")
    print("-h     Help")
    print("-d     Search Domain Name       | Example: crtsh_search.py -d hackerone.com")
    print("-o     Search Organization Name | Example: crtsh_search.py -o hackerone+inc")
    print("")

def clean_results(lines):
    cleaned = set()

    email_regex = re.compile(r"[A-Za-z0-9._%+-]+@[A-Za-z0-9.-]+\.[A-Za-z]{2,4}")

    for line in lines:
        if not line:
            continue

        line = line.replace("\\n", "\n")

        for sub in line.splitlines():
            sub = sub.replace("*.", "")
            sub = email_regex.sub("", sub)
            sub = sub.strip()

            if sub:
                cleaned.add(sub)

    return sorted(cleaned)

def fetch_json(url):
    try:
        r = requests.get(url, timeout=20)
        r.raise_for_status()
        return r.json()
    except Exception as e:
        log.err(f"Request failed: {e}")
        return None

def domain_search(req):
    if not req:
        log.err("Domain name is required.")
        sys.exit(1)

    log.info(f"Searching domain: {req}")
    url = f"https://crt.sh?q=%.{req}&output=json"

    data = fetch_json(url)
    if not data:
        log.err(f"No results found for domain {req}")
        sys.exit(1)

    raw = []
    for entry in data:
        raw.append(entry.get("common_name", ""))
        raw.append(entry.get("name_value", ""))

    results = clean_results(raw)

    if not results:
        log.err("No valid results found.")
        sys.exit(1)

    os.makedirs("output", exist_ok=True)
    output_file = f"output/domain.{req}.txt"

    with open(output_file, "w") as f:
        f.write("\n".join(results))

    print("\n" + "\n".join(results) + "\n")
    log.ok(f"Total saved: {len(results)} domain(s)")
    log.ok(f"Output saved in {output_file}")

def organization_search(req):
    if not req:
        log.err("Organization name is required.")
        sys.exit(1)

    log.info(f"Searching organization: {req}")
    url = f"https://crt.sh?q={req}&output=json"

    data = fetch_json(url)
    if not data:
        log.err(f"No results found for organization {req}")
        sys.exit(1)

    raw = [entry.get("common_name", "") for entry in data]
    results = clean_results(raw)

    if not results:
        log.err("No valid results found.")
        sys.exit(1)

    os.makedirs("output", exist_ok=True)
    output_file = f"output/org.{req}.txt"

    with open(output_file, "w") as f:
        f.write("\n".join(results))

    print("\n" + "\n".join(results) + "\n")
    log.ok(f"Total saved: {len(results)} domain(s)")
    log.ok(f"Output saved in {output_file}")

def main():
    print(BANNER)

    parser = argparse.ArgumentParser(add_help=False)
    parser.add_argument("-h", action="store_true")
    parser.add_argument("-d", metavar="DOMAIN")
    parser.add_argument("-o", metavar="ORG")

    args = parser.parse_args()

    if len(sys.argv) == 1 or args.h:
        help_message()
        sys.exit(0)

    if args.d:
        domain_search(args.d)
    elif args.o:
        organization_search(args.o)
    else:
        help_message()

if __name__ == "__main__":
    main()
