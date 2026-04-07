#!/usr/bin/env python3

import subprocess
import shutil
import os
from pathlib import Path
import log

HOME = Path.home()

GOROOT = "/usr/local/go"
GOPATH = HOME / "go-workspace"
GOBIN = GOPATH / "bin"


def go_env():
    env = os.environ.copy()
    env["GOROOT"] = GOROOT
    env["GOPATH"] = str(GOPATH)
    env["PATH"] = f"{GOROOT}/bin:{GOBIN}:{env['PATH']}"
    return env


def has_binary(name):
    return shutil.which(name, path=go_env()["PATH"]) is not None


log.ok("Running system updates")
subprocess.run(
    ["sudo", "apt-get", "update", "-y"],
    stdout=subprocess.DEVNULL,
    check=True,
)

log.ok("Running system upgrades")
subprocess.run(
    ["sudo", "apt-get", "upgrade", "-y"],
    stdout=subprocess.DEVNULL,
    check=True,
)


if has_binary("go"):
    log.ok("Go is installed")
else:
    log.err("Go is NOT installed")
    log.info("Installing Go")
    subprocess.run(["sudo", "./dependencies/go.py"], stdout=subprocess.DEVNULL, check=True)


if has_binary("subfinder"):
    log.ok("Subfinder is installed")
else:
    log.err("Subfinder is NOT installed")
    log.info("Installing Subfinder")
    subprocess.run(
        ["go", "install", "github.com/projectdiscovery/subfinder/v2/cmd/subfinder@latest"],
        env=go_env(),
        stdout=subprocess.DEVNULL,
        check=True,
    )


if has_binary("httpx"):
    log.ok("Httpx is installed")
else:
    log.err("Httpx is NOT installed")
    log.info("Installing Httpx")
    subprocess.run(
        ["go", "install", "github.com/projectdiscovery/httpx/cmd/httpx@latest"],
        env=go_env(),
        stdout=subprocess.DEVNULL,
        check=True,
    )


if has_binary("amass"):
    log.ok("Amass is installed")
else:
    log.err("Amass is NOT installed")
    log.info("Installing Amass")
    env = go_env()
    env["CGO_ENABLED"] = "0"
    subprocess.run(
        ["go", "install", "github.com/owasp-amass/amass/v5/cmd/amass@main"],
        env=env,
        stdout=subprocess.DEVNULL,
        check=True,
    )


if shutil.which("assetfinder"):
    log.ok("Assetfinder is installed")
else:
    log.err("Assetfinder is NOT installed")
    log.info("Installing Assetfinder")
    subprocess.run(["sudo", "apt-get", "install", "-y", "assetfinder"], stdout=subprocess.DEVNULL, check=True)


if shutil.which("eyewitness"):
    log.ok("Eyewitness is installed")
else:
    log.err("Eyewitness is NOT installed")
    log.info("Installing Eyewitness")
    subprocess.run(["sudo", "apt-get", "install", "-y", "eyewitness"], stdout=subprocess.DEVNULL, check=True)


if has_binary("nuclei"):
    log.ok("Nuclei is installed")
else:
    log.err("Nuclei is NOT installed")
    log.info("Installing Nuclei")
    subprocess.run(
        ["go", "install", "github.com/projectdiscovery/nuclei/v3/cmd/nuclei@latest"],
        env=go_env(),
        stdout=subprocess.DEVNULL,
        check=True,
    )
    
downloads = Path.home() / "Downloads"
script_path = downloads / "phoneinfoga_install.sh"

if shutil.which("phoneinfoga"):
    log.ok("Phoneinfoga is installed")
else:
    log.err("Phoneinfoga is NOT installed")
    log.info("Installing PhoneInfoga")

    # Download install script
    subprocess.run(
        [
            "curl",
            "-sSL",
            "https://raw.githubusercontent.com/sundowndev/phoneinfoga/master/support/scripts/install",
            "-o",
            str(script_path),
        ],
        check=True,
    )

    # Make executable
    script_path.chmod(0o755)

    # Run it from Downloads
    subprocess.run(
        ["bash", str(script_path)],
        cwd=str(downloads),
        stdout=subprocess.DEVNULL,
        check=True,
    )
    
    subprocess.run(["sudo", "mv", "./phoneinfoga", "/usr/local/bin/phoneinfoga"], cwd=str(downloads), stdout=subprocess.DEVNULL, check=True)
    
    if shutil.which("phoneinfoga"):
        log.ok("Phoneinfoga is installed")
    else:
        log.err("Phoneinfoga installation failed")
        
if shutil.which("sherlock"):
    log.ok("Sherlock is installed")
else:
    log.err("Sherlock is NOT installed")
    log.info("Installing Sherlock")
    subprocess.run(["pipx", "install", "sherlock-project"], stdout=subprocess.DEVNULL, check=True)


log.ok("All dependencies installed successfully")
