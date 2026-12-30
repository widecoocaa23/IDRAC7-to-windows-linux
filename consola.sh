#!/bin/sh
cd "$(dirname "$0")" || exit 1
exec python3 consola-linux.py --idrac 192.168.1.120 --proxy http://192.168.1.10:18080
