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
- `baloo2.woff2` — the UI font: the latin subset of the Baloo 2 variable font
  (weights 400–800, SIL Open Font License), served from the folder.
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

Each lever sits in a column left of the tree, level with the fork it steers,
with its place value (8,4,2,1…) beside it. Its knob slides the way the marble
turns: left for 0, right for 1. The readout under the board adds the place
values up (`8 + 0 + 2 + 1 = 11`).

## Code structure (all inside the IIFE in index.html)
State (top of script): `bits` (4/5/6, manual, never auto-advances), `game`
(the game picked in the menu), `mode` (the board behaviour that game runs on),
`target`, `bitsState[]` (index 0 = MSB), `preview`, `hintBit`, plus per-game
state (`countVal`, `secret`, `gLo`/`gHi`, `lastGuess`, `guesses`, `cand`,
`guessOver`, `picking`, `addA`, `startBits`, `freeBit`, `puzzle`, `pair`,
`picked`, `word`/`wordPos`, `duoSetter`) and the streak (`streak`, `missed`).

Render pipeline — `render()` calls, in order:
- `buildLevers()` — the bit switches. Interactive only in `set` mode.
- `buildSlots()` — the 0..max row of cups plus the numbers under them. With
  ≥5 bits (`dense`) only the numbers that matter are shown; `read` mode shows
  none, so the answer isn't given away.
- `buildRun()` — draws the full SVG tree and highlights one path: the levers'
  path with the marble when `preview` is on, or in guess mode the path to the
  candidate slot, with branches outside `[gLo,gHi]` dimmed. The marble rolls
  along the rails from the highest fork whose lever changed (`rollMarble()`).
  Each fork is a gate: a flap that tips the way its row's lever points. All
  gates in a row tip together when that lever flips.
- `buildPrompt()`, `buildAnswers()`, `buildBar()`, `updateLive()`.

Anything that can hold keyboard focus (levers, the slot row, the action bar,
the answers) is updated in place across renders, never rebuilt, so focus
survives a render. Keep it that way when adding controls.

Tree geometry (`TOP_Y`, `ROW_H`, `CUP_H`) lives in JS and is handed to CSS as
custom properties on `.board`, which keeps the lever column and the cups
lined up with the SVG.

Helpers: `maxVal()`, `place(i)`, `bitOf(v,i)`, `currentValue()`,
`setBitsTo(v)`, `randomNumber(avoid)`.

## Games and board behaviours
The pill under the header opens the game menu. `GAMES` lists every game with
the board behaviour it runs on (`board`, which `newRound()` copies to `mode`);
`MENU` groups them. Code that is about how the board works tests `mode`; code
that is about one game's rules tests `game`.

Board behaviours (`mode`):
- **set** — the child flips levers; *Tjek* / *Hjælp*.
- **read** — levers preset to the target; 4 answer choices. The lit slot's
  number is **hidden** on purpose (reading the value is the question).
- **compare** — two answer buttons, each a row of binary digits. The board is
  empty until one is tapped; that number goes on the levers and its marble
  drops.
- **count** — read-only levers; −1 / +1 / +2 / Nulstil drive `countVal`; shows
  the carry cascade. The sum readout is visible here.
- **guess** — binary search: app picks `secret`, child picks a slot, gets
  Højere/Lavere, surviving range `[gLo,gHi]` collapses and the dead half of
  the tree dims. The slot row is one control: press and slide to move the
  candidate (`cand`), let go to guess; arrow keys and Enter do the same. The
  win card counts the guesses and compares them with `bits`, the number that
  halving always achieves. The only marble here is the one a guess drops.

Games (`game`):
- **set** "Sæt tallet" (set) — the number is shown; make it.
- **add** "Læg sammen" (set) — the prompt is a sum (`addA` + the rest).
- **flip** "Ét skub" (set) — the levers start one flip from the target
  (`startBits`); flipping a second lever puts the first one back.
- **missing** "Låste håndtag" (set) — only lever `freeBit` moves.
- **puzzle** "Gåder" (set) — `makePuzzle()` returns `{text, ok(v), sol,
  start}`. `ok` judges the answer, since several may be right; `sol` is one
  right answer and becomes `target`, which is what *Hjælp* steers towards.
- **read** "Læs tallet" (read).
- **compare** "Hvilket er størst?" (compare) — `pair`, `picked`.
- **code** "Hemmelig kode" (read) — a word from `WORDS`, one letter per
  question; a letter is its place in `ABC` (A = 1 … Å = 29). Needs 5 levers:
  picking the game raises `bits` from 4 and disables the 4 button.
- **count** "Tæl op" (count).
- **guess** "Gæt tallet" (guess) — *Vælg selv* sets `picking`: the next slot
  picked becomes the secret, for a second player to find.
- **duo** "To spillere" (set, then read) — one player makes a number and
  presses *Klar* (`duoReady()`), the other reads it; `duoSetter` swaps each
  round.

Only games with `goal: true` in `GAMES` mark the target on the board (gold cup,
green sum). The others would give their answer away.

**Streak.** The board header counts rounds won in a row without a wrong answer
(`streak`). A wrong answer resets it; a round with a hint does not count. It
restarts when another game is picked and is not stored.

**The marble drops before the verdict.** *Tjek* in set mode, an answer in read
mode and a guess in guess mode all go through `rollThen(verdict)`: the marble
rolls from the top, with its path shown even when the preview is off, and the
verdict runs once it has landed. Input is held while `afterRoll` is set. A new
kind of answer should use `rollThen()` too, not report at once.

## Conventions / decisions already made (keep these)
- Danish, simple words, friendly. No scary or complex copy.
- **Levels are manual** via the "Cifre: 4/5/6" picker and must stay put — no
  auto-advancing difficulty.
- Win feedback is calm: a star/🎯, one short praise word, confetti, a Next button.
- The game animates for everyone: it does not read the system's
  reduced-motion setting. Windows often has animation effects off, and
  without the marble's roll the game teaches little.
- No external libs, no localStorage/sessionStorage. All markup, CSS and JS in
  the single `index.html`; the font and the icons are the only other assets.
- Avoid giving away answers: be careful any new mode doesn't print the target
  number where it shouldn't (see the label rules at the end of `buildSlots()`).

## Design tokens (CSS `:root`)
`--bg`/`--bg2` navy page, `--accent` red (#ff3b30, the toy's marble),
`--path` cyan (lit rails, levers that are on), `--well`/`--edge` the board's
sunken parts and hairlines, `--dim` quiet text on the board, `--on` green
(correct), `--gold` highlights. The board is dark like the page; the lit path
is the brightest thing on it.

## Good next features (discussed, not yet built)
- **Skriv selv**: the reverse of Hemmelig kode — the child sets the levers to
  spell a word or their own name.
- **Kapløb**: marble auto-drops a level per second; set each lever in time.
- **Farvekode**: map values to colors/pictures so a pre-reader can play.
- Optional sound (soft click on lever, chime on win) with a mute toggle.

## Testing
There's no test framework. Quick smoke test with Playwright if available:
load the page, open the menu and pick each game, assert no `pageerror`.
Manually verify the marble lands in the slot equal to the binary value (this
was unit-checked once for all values at 4/5/6 bits and held).
