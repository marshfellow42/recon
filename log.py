#!/usr/bin/env python3

from colorama import Fore, Style, init
import sys

init(autoreset=True)

# Disable colors if output is redirected (good practice)
USE_COLOR = sys.stdout.isatty()

def _c(color):
    return color if USE_COLOR else ""

def ok(msg):
    print(f"{_c(Fore.GREEN)}[+] {msg}{Style.RESET_ALL}")

def err(msg):
    print(f"{_c(Fore.RED)}[-] {msg}{Style.RESET_ALL}")

def info(msg):
    print(f"{_c(Fore.BLUE)}[*] {msg}{Style.RESET_ALL}")

def warn(msg):
    print(f"{_c(Fore.YELLOW)}[!] {msg}{Style.RESET_ALL}")
