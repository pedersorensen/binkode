# BinKode — project context for Claude Code

A small browser game that teaches a 7-year-old binary numbers, inspired by the
Quercetti "Rami Code" pyramid marble toy. Text is **Danish**, kept simple and
age-appropriate. The whole game is a single self-contained `index.html` (no
build step, no dependencies, no framework — vanilla HTML/CSS/JS in one file).
It is also packaged as an installable PWA.

## How to run
No build. Serve the folder over http and open it:

    python3 -m http.server 8099
    # then open http://localhost:8099/index.html

`file://` works for plain testing but the **service worker / PWA install only
works over http(s)** (localhost counts as secure for the same machine).

## Files
- `index.html` — the entire game (markup + CSS + JS in one file).
- `manifest.webmanifest` — PWA metadata.
- `sw.js` — service worker, stale-while-revalidate: it answers from the cache
  and refreshes the cache in the background, so an installed copy shows a
  change on its second launch. A new file must be added to `ASSETS` to work
  offline from the first launch.
- `icon-*.png` — app icons.
- `make-icons.py` — regenerates the icons (Pillow). Edit here, don't hand-paint.

## The core mental model (don't break this)
The middle of the screen is the **complete binary decision tree**, drawn in full
at all times. The ball starts at the top spanning the whole range `[0..max]`.
At depth `i`, bit `i` (MSB first) halves the range: `0` → lower half (left),
`1` → upper half (right). After N forks it lands in exactly one leaf, and that
leaf lines up 1:1 with a numbered slot underneath. The landing slot == the
binary value. This "successive halving" is the whole teaching point — every
feature should reinforce it, not obscure it.

Place values are labelled down the left edge of the tree (8,4,2,1…).

## Code structure (all inside the IIFE in index.html)
State (top of script): `bits` (4/5/6, manual, never auto-advances), `mode`,
`target`, `bitsState[]` (index 0 = MSB), `preview`, plus per-mode state
(`countVal`, `secret`, `gLo`/`gHi`, `lastGuess`, `guessOver`).

Render pipeline — `render()` calls, in order:
- `buildLevers()` — the bit toggles. Interactive only in `set` mode.
- `buildSlots()` — the 0..max slot row. Adds `dense` (≥5 bits, hides resting
  numbers), `readmode` (hides the lit number so the answer isn't given away),
  `guessmode` (clickable live slots + dimmed dead range).
- `buildRun()` — draws the full SVG tree. Highlights the taken path + marble
  when `preview` is on; in guess mode it dims branches outside `[gLo,gHi]`.
- `buildPrompt()`, `buildAnswers()`, `buildBar()`, `updateLive()`.

Helpers: `bitsCount()`, `maxVal()`, `place(i)`, `currentValue()`, `setBitsTo(v)`.

## Modes (the `mode` variable; switch buttons map in `MODES`)
- **set** ("Sæt tallet") — number shown; child flips levers; *Tjek* / *Hjælp*.
- **read** ("Læs tallet") — levers preset to target; 4 answer choices. The lit
  slot's number is **hidden** on purpose (reading the value is the question).
- **count** ("Tæl op") — read-only levers; +1 / −1 / Nulstil drive `countVal`;
  shows the carry cascade. Readout `= N` visible here.
- **guess** ("Gæt tallet") — binary search: app picks `secret`, child taps a
  slot, gets Højere/Lavere, surviving range `[gLo,gHi]` collapses and the dead
  half of the tree dims. No marble in this mode.

## Conventions / decisions already made (keep these)
- Danish, simple words, friendly. No scary or complex copy.
- **Levels are manual** via the "Cifre: 4/5/6" picker and must stay put — no
  auto-advancing difficulty.
- Win feedback is calm: a star/🎯, one short praise word, confetti, a Next button.
- No external libs, no localStorage/sessionStorage. Single file.
- Avoid giving away answers: be careful any new mode doesn't print the target
  number where it shouldn't (see the `readmode`/guess number-hiding CSS).

## Design tokens (CSS `:root`)
`--bg`/`--bg2` navy board, `--accent` red (#ff3b30, the toy's marble),
`--blue`/`--blue-deep` levers, `--on` green (correct), `--gold` highlights.

## Good next features (discussed, not yet built)
- **Beskeder** (messages): 8-bit letters, spell a short Danish word — gives
  binary a real-world purpose (text encoding). Highest-value next mode.
- **Fewest-guesses counter** in guess mode, to surface "always halve" strategy.
- **Kapløb**: marble auto-drops a level per second; set each lever in time.
- **Farvekode**: map values to colors/pictures so a pre-reader can play.
- Optional sound (soft click on lever, chime on win) with a mute toggle.

## Testing
There's no test framework. Quick smoke test with Playwright if available:
load the page, click each of the four mode buttons, assert no `pageerror`.
Manually verify the marble lands in the slot equal to the binary value (this
was unit-checked once for all values at 4/5/6 bits and held).
