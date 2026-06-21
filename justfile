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

# bump service-worker cache (binkode-vN -> vN+1) so installed copies refresh
bump:
    python3 -c "import re; p='sw.js'; s=open(p,encoding='utf-8').read(); n=[0]; s2=re.sub(r'binkode-v(\d+)', lambda m:(n.__setitem__(0,int(m.group(1))+1) or f'binkode-v{n[0]}'), s); open(p,'w',encoding='utf-8').write(s2); print('CACHE -> binkode-v'+str(n[0]))"

# show current service-worker cache version
cache-version:
    @python3 -c "import re; print(re.search(r'binkode-v\d+', open('sw.js').read()).group())"
