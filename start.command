#!/bin/bash
cd "$(dirname "$0")" || exit 1
[ -f config.toml ] || python3 setup.py
python3 bot.py
