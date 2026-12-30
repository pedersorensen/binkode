# BinKode — developer bundle

A single-file browser game teaching binary numbers to a young child, in Danish,
built around the binary "pyramid" marble toy. Vanilla HTML/CSS/JS, no build,
no dependencies. Also an installable PWA.

## Continue in Claude Code
Open this folder in Claude Code. Start by reading **CLAUDE.md** — it has the
architecture, the modes, and the design decisions to preserve. Then just say
what you want to change; everything lives in `index.html`.

## Run it
No build step. Serve over http (needed for the PWA/service worker):

    python3 -m http.server 8099
    # open http://localhost:8099/index.html

(Opening `index.html` via file:// works for plain play, but the service worker
won't register, so it won't be installable that way.)

## Edit
- Game = `index.html` (markup, CSS in `<style>`, JS in one IIFE at the bottom).
- Installed copies pick up a change on their second launch: `sw.js` answers
  from its cache and refreshes that cache in the background.
- Icons: edit `make-icons.py` and run it (`pip install pillow` first); don't
  hand-edit the PNGs.

## Files
    index.html              the whole game
    manifest.webmanifest    PWA metadata
    sw.js                   service worker (offline cache)
    baloo2.woff2            UI font (Baloo 2, latin subset, SIL OFL 1.1)
    icon-192/512/maskable   app icons
    make-icons.py           regenerates the icons
    CLAUDE.md               context for Claude Code
    .gitignore

## Install on a phone
Serve over https (e.g. drop the folder on Netlify/Cloudflare Pages, or behind a
reverse proxy on a home server with TLS), open the URL, then "Add to Home
Screen" (iOS Safari) or "Install app" (Android Chrome).

## Ideas not yet built (see CLAUDE.md for the full list)
Beskeder (8-bit letters spelling words), a timed "race the marble" mode,
picture/color targets for pre-readers, and optional sound with a mute toggle.
