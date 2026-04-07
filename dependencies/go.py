#!/usr/bin/env python3

import sys
from pathlib import Path

PROJECT_ROOT = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(PROJECT_ROOT))

import os
import pwd
import tarfile
import requests
import subprocess
from pathlib import Path
from urllib.parse import urlparse
import log
from constants import home

# Fail early if not root
if os.geteuid() != 0:
    raise PermissionError("Run this script as root to install Go into /usr/local")

def get_latest_go_url(os_name="linux", arch="amd64"):
    resp = requests.get("https://go.dev/dl/?mode=json", timeout=10)
    resp.raise_for_status()
    releases = resp.json()

    latest = releases[0]  # latest stable release

    for f in latest["files"]:
        if (
            f["os"] == os_name
            and f["arch"] == arch
            and f["kind"] == "archive"
            and f["filename"].endswith(".tar.gz")
        ):
            return "https://go.dev/dl/" + f["filename"]

    raise RuntimeError("Could not find matching Go archive")

go_url = get_latest_go_url()
filename = Path(urlparse(go_url).path).name

archive_path = home / "Downloads" / filename
archive_path.parent.mkdir(parents=True, exist_ok=True)

with requests.get(go_url, stream=True) as r:
    r.raise_for_status()
    with open(archive_path, "wb") as f:
        for chunk in r.iter_content(chunk_size=8192):
            if chunk:
                f.write(chunk)

with tarfile.open(archive_path, "r:gz") as tar:
    tar.extractall(path="/usr/local/", filter="data")

shell = os.environ.get("SHELL", "")

if shell.endswith("zsh"):
    rc_file = home / ".zshrc"
elif shell.endswith("bash"):
    rc_file = home / ".bashrc"

exports = [
    'export GOPATH="$HOME/go-workspace"\n',
    'export GOROOT="/usr/local/go"\n',
    'export PATH="$PATH:$GOROOT/bin:$GOPATH/bin"\n'
]

existing = rc_file.read_text() if rc_file.exists() else ""

with rc_file.open("a") as f:
    f.write("\n# Go installation\n")
    for line in exports:
        if line not in existing:
            f.write(line)

result = subprocess.run(["/usr/local/go/bin/go", "version"], capture_output=True, text=True)

if result.returncode == 0:
    log.ok(f"Go is installed: {result.stdout.strip()}")
    print(f"Reload your shell or run: source {rc_file}")
else:
    log.err("Go installation failed")
