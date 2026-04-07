#!/usr/bin/env python3

import os
import pwd
from pathlib import Path

sudo_user = os.environ.get("SUDO_USER")
home = Path(pwd.getpwnam(sudo_user).pw_dir) if sudo_user else Path.home()