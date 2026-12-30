# BinKode — common tasks. Run `just` to list.

set windows-shell := ["powershell.exe", "-NoProfile", "-Command"]

port := "8099"

# list recipes
default:
    @just --list

# serve over http (PWA/service worker needs this, not file://)
run:
    python3 -m http.server {{port}}

# regenerate app icons (Pillow)
icons:
    python3 make-icons.py
