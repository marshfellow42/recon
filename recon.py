#!/usr/bin/env python3

import log
import directories
from datetime import datetime
import subprocess
from constants import home

subprocess.run(["./dependencies.py"], check=True)

with open("hosts.txt", "r") as f:
    hosts = [line.strip() for line in f if line.strip()]

for host in hosts:
    hostname = host.replace("https://", "").replace("http://", "").replace("www.", "").split("/")[0].split(":")[0]
    log.ok(f"Target: {hostname}")

    now = datetime.now()
    formatted_time = now.strftime("%Y%m%d%H%M%S")
    
    output_file = directories.scans_dir / f"nmap_{hostname}_{formatted_time}.txt"

    subprocess.run(["nmap", "-T4", "--top-ports", "1000", "-oN", output_file, hostname], check=True)
    
    if output_file.exists():
        with open(output_file, "r") as f:
            content = f.read()
            interesting_ports = ["8080", "8443", "8888", "3000", "8000", "9000", "8081"]
            
            if any(port in content for port in interesting_ports):
                log.warn(f"Interesting ports found on {hostname} - consider full scan")
                
    # https://youtu.be/Kg09aktVJL4?si=2ImpDRxg6Yly4Lu-
                
    """
    # Check a single URL
httpx -url example.com

# Read from a file (urls.txt) and output results (e.g., to results.txt)
httpx -l urls.txt -o results.txt

# Get live hosts with status codes, titles, and tech detection (from a file)
httpx -l hosts.txt -title -tech-detect -status-code -silent -o live_hosts.txt
    """