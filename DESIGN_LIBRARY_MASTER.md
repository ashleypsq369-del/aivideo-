# CODELAUNCH DESIGN LIBRARY — MASTER SPECIFICATION

## Combined from: Visual Gap Analysis (63 gaps) + Illustration Briefs + UI/UX Live-Coding Gaps (13) — compared against lesson_studio.html line by line

**Status legend:**
- 🟥 MISSING — nothing in the HTML renders this
- 🟧 POOR — a board/window exists but the design fails the teaching job (details below)
- 🟩 GOOD — reuse as-is; production-ready

---

# PART A — THE VERDICT ON EVERY DESIGN

## A1. Concept diagrams (whiteboard boards)

| # | Design need | HTML has | Verdict | What's wrong with what exists |
|---|---|---|---|---|
| 1 | HTTP request-response cycle | `netT("request")` — 3 chained boxes | 🟧 POOR | Just "Browser→DNS→Server" chain with a travelling dot. No URL, no GET/POST label, no status code, no response body, no render step. A learner cannot see *what a request is*. |
| 2 | DNS resolution | `netT("dns-chain")` — 5 chained boxes | 🟧 POOR | Chain of names, no lookup moment, no IP answer, no padlock. |
| 3 | HTML nested structure | — | 🟥 MISSING | Nothing renders head/body nesting. |
| 4 | Tag anatomy | — | 🟥 MISSING | No dissection of open-tag/content/close-tag. |
| 5 | Relative file paths | `B("file-paths")` — nodes + edges + path string | 🟧 POOR | Abstract node graph. No actual folder tree, no `..` animation, no you-are-here marker. `design-paths` hero is better but manuscript-only. |
| 6 | CSS cascade | `B("cascade")` — rules + specificity + strikethrough | 🟩 GOOD | Reuse. Add layer-stack variant (T-07) for origin cascade. |
| 7 | CSS box model | `WB.bm` — 4 nested rects with pop | 🟧 POOR | No labels on rings, no width annotation, **no box-sizing comparison** — the single most useful box-model visual. |
| 8 | Flexbox axes | `B("flexbox")` — justify-content values | 🟧 POOR | Shows 3 justify values with boxes. **No main/cross axis arrows** — the concept that explains *why* justify and align are different. |
| 9 | CSS grid | `B("grid")` — numbered cells | 🟧 POOR | Cells with numbers. **No track line numbers (1,2,3,4), no span zones, no 1fr/2fr labels.** |
| 10 | Responsive breakpoints | `br` live iframe resize | 🟩 GOOD (responsive_motion) | The flagship. Generalize. |
| 11 | DOM tree + source | `B("dom-link")` — 3 chained boxes | 🟧 POOREST | Three boxes: "code / node / page". **The most important concept in CL01 has the weakest board.** Needs full tree + source pairing (T-11). |
| 12 | querySelector targeting | — | 🟥 MISSING | No selector→node spotlight. |
| 13 | Event listener flow | `menuExample` (menu.js two-panel) | 🟧 POOR | One bespoke example. No reusable user→button→listener→handler sequence. |
| 14 | Git three zones | `B("git-areas")` — 3 nodes + icons | 🟧 POOR | Nodes exist, **arrows have no command labels** (`git add`, `git commit`), no file-block transit, no status output. |
| 15 | Commit history | `B("commits")` — green circles + edges | 🟧 POOR | **No hashes, no HEAD pointer, no branch divergence, no new-commit animation.** |
| 16 | Local↔remote push/pull | `netT("push")` — 3 boxes | 🟧 POOR | "Computer→GitHub→Live site" chain. No commit sync, no push/pull direction arrows. |
| 17 | Variable as box | — | 🟥 MISSING | Nothing visualises variables in memory. `js-stepper` shows values as text only. |
| 18 | If/else fork | `flowchart` template (diamond option) | 🟧 POOR | Chain supports `?` diamond, but no YES/NO colour paths, no truthiness panel. |
| 19 | Loop with exit | `B("cycle")` — orbiting dot | 🟧 POOR | A cycle never exits. **A loop's defining feature is its exit.** Needs test/exit branch + counter badge. |
| 20 | Function machine | — | 🟥 MISSING | Nothing. The most important programming abstraction. |
| 21 | Scope boundaries | — | 🟥 MISSING | Nothing renders nested visibility. |
| 22 | Array + operations | `B("array")` — indexed boxes + highlight | 🟩 GOOD base | Add push/pop/for-of sweeps (animation, not new board). |
| 23 | Object key-value | — | 🟥 MISSING | Nothing. |
| 24 | Data→template→DOM | — | 🟥 MISSING | Nothing. |
| 25 | State cycle | — | 🟥 MISSING | Nothing. |
| 26 | Fetch pipeline + JSON | — | 🟥 MISSING | Nothing async. |
| 27 | Promise states | — | 🟥 MISSING | Nothing. |
| 28 | venv bubble | — | 🟥 MISSING | Nothing. |
| 29 | Indentation blocks | — | 🟥 MISSING | Nothing Python-specific. |
| 30 | List vs tuple | — | 🟥 MISSING | Nothing. |
| 31 | Dict lookup | — | 🟥 MISSING | Nothing. |
| 32 | String slicing | — | 🟥 MISSING | Nothing. |
| 33 | Try/except paths | — | 🟥 MISSING | Nothing. |
| 34 | Class blueprint | — | 🟥 MISSING | Nothing. |
| 35 | Inheritance tree | `B("tree")` — generic tree | 🟧 POOR | Generic. No IS-A labels, no inherited-vs-own method zones. |
| 36 | 3-tier architecture | — | 🟥 MISSING | Nothing. |
| 37 | ERD | — | 🟥 MISSING | Nothing. Biggest CL04 hole. |
| 38 | SQL clause anatomy | — | 🟥 MISSING | Nothing. |
| 39 | JOIN Venn | — | 🟥 MISSING | Nothing. |
| 40 | Hashing one-way | — | 🟥 MISSING | Nothing. |
| 41 | JWT anatomy | — | 🟥 MISSING | Nothing. |
| 42 | RBAC matrix | `B("tb")` table card could host | 🟧 POOR | No ✓/✗ colour grid designed. |
| 43 | Index vs scan | — | 🟥 MISSING | Nothing. |
| 44 | Component tree↔UI | — | 🟥 MISSING | Nothing. |
| 45 | React render cycle | — | 🟥 MISSING | Nothing. |
| 46 | useEffect timeline | `B("script-loading")` Gantt | 🟧 PARTIAL | Gantt exists; not React-lifecycle-shaped. |
| 47 | Load/Error/Success states | — | 🟥 MISSING | Nothing. |
| 48 | Router map | — | 🟥 MISSING | Nothing. |
| 49 | Server/client boundary | — | 🟥 MISSING | Nothing. |
| 50 | SSR/SSG/CSR | — | 🟥 MISSING | Nothing. |
| 51 | Layered architecture | — | 🟥 MISSING | Nothing. |
| 52 | Branch+PR+merge | — | 🟥 MISSING | Nothing. |
| 53 | OWASP threat map | — | 🟥 MISSING | Nothing. |
| 54 | SQL injection | — | 🟥 MISSING | Nothing. |
| 55 | CI/CD pipeline | `flowchart` chain could host | 🟧 POOR | No failure-halt, no gate badges. |
| 56 | Container vs VM | — | 🟥 MISSING | Nothing. |
| 57 | Docker layers | — | 🟥 MISSING | Nothing. |
| 58 | Observability | — | 🟥 MISSING | Nothing. |
| 59 | Architecture template | — | 🟥 MISSING | Nothing. |

## A2. Live-feel / UI-UX gaps

| # | Design need | HTML has | Verdict |
|---|---|---|---|
| 60 | Split code→live render | `vs` + `br` separate; `portfolio_demo.html` bespoke | 🟥 MISSING as a generalized design |
| 61 | DevTools click-highlight | `dt` static rows | 🟧 POOR |
| 62 | Console live output | `tm` py REPL (different feel) | 🟥 MISSING |
| 63 | Network waterfall | `dt` rows | 🟧 POOR |
| 64 | Python notebook cell→output | — | 🟥 MISSING |
| 65 | SQL result grid | `tb` card (static) | 🟧 POOR |
| 66 | React partial update | — | 🟥 MISSING |
| 67 | Error stack trace | — | 🟥 MISSING |
| 68 | Browser render pipeline | — | 🟥 MISSING |
| 69 | Auth flow sequence | — | 🟥 MISSING |
| 70 | Docker build/run | — | 🟥 MISSING |
| 71 | Merge conflict | — | 🟥 MISSING |

**Final count: 52 MISSING · 19 POOR · 3 GOOD.**

---

# PART B — THE NEW DESIGN LIBRARY

Every design below is specified for implementation as either:
- **WB-BOARD** — a whiteboard SVG template (like existing `B(...)` templates)
- **STAGE** — a full-window animated scene (like `design-countdown`)
- **UPGRADE** — an enhancement of an existing board

Each carries:
- 🎨 how it looks and animates
- 🧠 the teaching moment it serves
- **VISUAL / AUDITORY / KINESTHETIC / READING** — how each learner style consumes it
- **GUIDE / MAPPER / CHALLENGER / COACH / STORYTELLER** — how each teacher deploys it

---

## DESIGN 01 — HTTP REQUEST-RESPONSE STAGE
*Replaces the 3-box `request` chain. Unblocks L001, L034, L036, L054, L061, L020.*

**Type:** STAGE (full window, 4 beats)
**Look:** Browser card (chrome UI, URL bar showing `codelaunch.dev` being *typed*) left; server rack right; internet cloud between. Beat 1: URL types + Enter key flashes. Beat 2: amber packet labelled `GET /index.html` flies browser→server (the flying-packet `animateMotion` already exists in `browser-server`). Beat 3: server "processes" (gear icon spins), green packet `200 OK · HTML` flies back. Beat 4: browser window fills with rendered page (children fade-up, existing `u` keyframes).

**Teaching moment:** the entire request-response mental model — the first concept of the curriculum.

- **VISUAL learner:** the packet flight *is* the lesson. Watch twice.
- **AUDITORY learner:** narration names each beat as the packet moves — "the request… travels… the server… responds."
- **KINESTHETIC learner:** pauses after beat 2 — "predict what comes back" — before the response reveals.
- **READING learner:** each packet carries a readable label; status-code legend below.
- **GUIDE:** walks it slowly, one beat per sentence, max 14 words.
- **MAPPER:** shows it once, then reuses the shape for DNS (D-02) and fetch (D-26) — same map, different labels.
- **CHALLENGER:** reveals beats 1-2, hides 3-4 — "what does the server send back?"
- **COACH:** pairs it with an immediate quiz: "which packet is the request?"
- **STORYTELLER:** frames it as ordering food — browser the customer, cloud the waiter, server the kitchen.

---

## DESIGN 02 — DNS RESOLUTION SEQUENCE
*Upgrades `dns-chain`. L020, L080.*

**Type:** WB-BOARD, 4-step horizontal
**Look:** Step cards L→R: ① browser with speech bubble `www.codelaunch.dev?` ② resolver with 🔍 ③ DNS server answering `104.21.0.1` (IP in green mono) ④ browser connecting to that IP with 🔒 padlock. Each step pops in order; a dashed thread connects them.
**Styles:** VISUAL — the 4 frames; KINESTHETIC — predict the IP before step ③; READING — each card has its label text. CHALLENGER — hide step ④. STORYTELLER — "the internet's phone book."

---

## DESIGN 03 — HTML NESTED BOX SKELETON
*New. L002, L006, L009.*

**Type:** WB-BOARD
**Look:** `<html>` frame (purple border) containing `<head>` band (blue tint, 35% height) with `title/meta/link` chips and `<body>` band (green tint) with `h1/p/img` chips. Reveal: frame → head → its chips → body → its chips. Right margin: two annotations — `head = invisible` / `body = everything you see`.
**Styles:** VISUAL — colour zones; READING — every chip labelled with its tag; AUDITORY — narration walks outer→inner ("inside html… first the head… then the body…"); KINESTHETIC — learner predicts which zone `<title>` lands in before the chip appears. GUIDE — this is its step-by-step signature design. MAPPER — the map-first teacher opens every HTML lesson with it.

---

## DESIGN 04 — TAG ANATOMY DISSECTION
*New. L002, L007.*

**Type:** WB-BOARD
**Look:** 48px mono `<h1>` `Hello World` `</h1>`; colour: tags blue, content white. Down-arrows to labels `opening` / `content` / `closing`. Second row: `<img src="photo.jpg" alt="Me" />` with labelled zones: `tag` `attribute` `value` `self-closing`. The forward-slash and the space-before-slash both get amber callouts (the two classic typos).
**Styles:** READING — this is their design; every part named. CHALLENGER — "spot the error" variant with a mismatched close-tag.

---

## DESIGN 05 — FOLDER TREE + TERMINAL PAIR
*New. L001, L003, L008, L041, L056.*

**Type:** STAGE (split window)
**Look:** Left 45% — folder tree (📁 codelaunch-site / 📄 index.html style.css script.js). Right 55% — terminal (reuse `tm` bash styling): `$ pwd` → `/Users/alex/codelaunch-site` (amber), `$ ls` → three files (green). Dotted link-lines connect each `ls` output row to its tree file. Reveal: tree first, then pwd types, then ls types, then links draw.
**Styles:** KINESTHETIC — this *is* their design; the terminal is the star. VISUAL — the link-lines prove the terminal "sees" the same files. GUIDE — pairs each command with "what do you expect to see?"

---

## DESIGN 06 — RELATIVE PATH TRACE
*Upgrades `file-paths` board; generalizes `design-paths` hero beyond manuscript. L003, L008, L049.*

**Type:** WB-BOARD
**Look:** Real folder tree (not abstract nodes): `site/ pages/about.html (amber "you are here" pill) images/photo.jpg (green "target" pill)`. An animated path-arrow: from about.html, UP one level (chip `..` appears on the up-segment), then DOWN into images/. Path assembles below character-by-character: `../images/photo.jpg`. Final bar: `src="../images/me.jpg"`.
**Styles:** VISUAL — the traced arrow; KINESTHETIC — "you are standing at about.html — point to where ../ goes" (pause before the up-arrow). COACH — immediate drill: "write the path from index.html to photo.jpg."

---

## DESIGN 07 — BOX MODEL RINGS + BOX-SIZING COMPARE
*Upgrades `WB.bm`. L011.*

**Type:** WB-BOARD, two panels
**Look:** Left — four labelled rings (content blue `content`, padding green, border dark, margin dashed) revealed inner→outer, each ring's name on its band; width annotation `total = content + padding + border`. Right — same element with `box-sizing: border-box`: width badge `stays 20rem`, padding/border drawn *inside* the fixed edge (amber arrows pulling them in).
**Styles:** VISUAL — the definitive CSS visual; KINESTHETIC — "add 2rem padding — does the total grow?" (answer flips panels); READING — full annotations. CHALLENGER — shows only the left panel, asks what border-box changes before revealing right.

---

## DESIGN 08 — FLEXBOX AXES + JUSTIFY STATES
*Upgrades `B("flexbox")`. L013.*

**Type:** WB-BOARD
**Look:** Top — container with 3 boxes, a large amber horizontal arrow through it labelled `main axis →` and a vertical blue arrow `cross axis` — plus the tag `justify-content controls THIS →` pointing at main, `align-items controls ↕`. Below — the existing 3 justify states (keep them; they're good) now with the main-axis arrow persisting over each.
**Styles:** VISUAL — the axes *are* the lesson; MAPPER — connects this to grid axes (D-09) as "same idea, two dimensions."

---

## DESIGN 09 — GRID TRACKS + SPAN
*Upgrades `B("grid")`. L014.*

**Type:** WB-BOARD
**Look:** 3×2 grid with dashed column lines numbered `1 2 3 4` (top) and row lines `1 2 3` (left); track sizes `1fr 2fr 1fr` under columns. Item A spanning columns 1–2 (blue, label `span 2`); item B spanning rows 1–2 (green, `row 1/3`). Code chip: `grid-column: 1 / span 2`. Reveal: lines draw first (numbered), then items place.
**Styles:** READING — the numbers are the placement system; CHALLENGER — "which line numbers does the blue item start and end on?"

---

## DESIGN 10 — DOM TREE + SOURCE SYNC
*Replaces `dom-link` (the weakest board). L016, L031, L032.*

**Type:** STAGE (adapted from `portfolio_demo.html` — generalize it)
**Look:** Left 40% — HTML source (syntax-coloured). Right 60% — node tree: `document → html → head/body → h1/p/button`. Dotted sync-lines from each source tag to its node. One node (`p`) gets an amber mutation badge `textContent = "Loaded"` — and its source line highlights simultaneously.
**Styles:** VISUAL — the mapping; KINESTHETIC — "type it, watch the tree grow" (each source line typed adds its node); READING — full labels. GUIDE — the signature DOM design, used in all three DOM lessons.

---

## DESIGN 11 — QUERYSELECTOR SPOTLIGHT
*New. L016.*

**Type:** WB-BOARD
**Look:** The DOM tree (from D-10). A selector chip appears: `#status`. An amber spotlight beam (reuse `#spot` scrim concept in SVG) sweeps the tree, locks onto the matching node (node glows, others dim to 40%). Capture chip: `const status = document.querySelector("#status")` with an arrow from variable to the captured node.
**Styles:** KINESTHETIC — predict which node matches before the beam locks; CHALLENGER — give a wrong selector, "why does it return null?"

---

## DESIGN 12 — EVENT LISTENER SEQUENCE
*Generalizes `menuExample`. L017, L032, L084.*

**Type:** WB-BOARD, 4-actor L→R
**Look:** 👤 user → (arrow `click`) → 🖱️ button rect → (⚡ `event fires`) → listener chip → (🔧) → handler function box (green, `runs your code`) → return arrow `UI updates`. Step badges ①②③④ on arrows. Reveal strictly in event order.
**Styles:** AUDITORY — narration reads the numbers; KINESTHETIC — "you are the listener — what runs when I click?" STORYTELLER — "the button is a doorbell; the handler is whoever comes to the door."

---

## DESIGN 13 — GIT ZONES WITH COMMANDS + FILE TRANSIT
*Upgrades `B("git-areas")`. L018, L112.*

**Type:** WB-BOARD
**Look:** Three zones (keep folder/package/database icons) but now: arrows labelled `git add →` and `git commit →`; a 📄 file-block shown mid-transit (dashed ghost in source, solid in destination); a `git status` output chip below that changes after each move (`unstaged → staged → committed`). Return arrows `git checkout` / `git reset`.
**Styles:** KINESTHETIC — the file physically moving; READING — command labels on every arrow; COACH — drill: "which command moves it from zone 2 to 3?"

---

## DESIGN 14 — COMMIT CHAIN WITH HEAD
*Upgrades `B("commits")`. L018, L112.*

**Type:** WB-BOARD
**Look:** 5 circles, each with a short hash chip (`a1b2c3`) and message. `HEAD →` amber pointer on the last. Animation: a 6th commit circle *appears* at the tip, HEAD slides to it. Then branch version: a second chain diverges from circle 3 (see D-52).
**Styles:** VISUAL — history as a physical line; CHALLENGER — "delete HEAD's commit — where are you now?" (detached-HEAD teaser).

---

## DESIGN 15 — VARIABLE BOX FARM
*New. L021, L042. The first programming-mental-model design.*

**Type:** WB-BOARD
**Look:** Three labelled boxes: `age → [25]` (blue `number` chip), `name → ["Alex"]` (amber `string`), `isActive → [true]` (green `boolean`). One box wears a 🔒 `const` badge; another flips `25 → 26` on a `let` badge. Type chips float above each box.
**Styles:** VISUAL — boxes in memory; READING — type chips; AUDITORY — "a variable is a labelled box" repeated per example. GUIDE — the opening design of every variables lesson.

---

## DESIGN 16 — DECISION FORK
*Upgrades flowchart diamond. L022, L043, L051.*

**Type:** WB-BOARD
**Look:** Entry → diamond `age >= 18?` (amber). YES path green down-left → `grantAccess()`. NO path red down-right → `denyAccess()`. Rejoin at bottom. Side panel — truthiness chips: `1 → truthy` `"" → falsy` `null → falsy` `[] → truthy` (the surprise set).
**Styles:** CHALLENGER — *their* design: hide both branches, "you are the compiler — which path?"; KINESTHETIC — trace with a finger on screen.

---

## DESIGN 17 — LOOP WITH EXIT
*Replaces `B("cycle")` for loop lessons. L023, L043.*

**Type:** WB-BOARD
**Look:** Circular: `[init i=0]` → `[test i<3?]` → YES ↓ `[body]` → `[update i++]` → back to test. NO exits right → `[exit]` green. A counter badge animates `i=0 → 1 → 2 → exit`. The orbiting dot (exists) stays but now *leaves* through the exit.
**Styles:** VISUAL + KINESTHETIC — predict when it exits; COACH — the infinite-loop warning: remove the update step, watch `i=0` forever (red pulse).

---

## DESIGN 18 — FUNCTION MACHINE
*New. L024, L044, L052.*

**Type:** WB-BOARD
**Look:** Left — input chips `a=3` `b=4` (blue). Centre — machine box `add(a, b)` (purple, gear icon, process label `a + b`). Right — output chip `7` (green). Second run below: `add(10,5) → 15` — same machine, values flow through. A `return` arrow carries the output out.
**Styles:** every style uses this; CHALLENGER — "what breaks if the machine forgets `return`?" (output chip shows `undefined` grey).

---

## DESIGN 19 — SPLIT LIVE CODE → LIVE RENDER
*The flagship new STAGE. Unblocks ~14 CL01 lessons. L002–L017.*

**Type:** STAGE (generalize `portfolio_demo.html`)
**Look:** Left 45% editor (reuse `vs` exact CSS). Right 55% browser (reuse `br`). **The sync**: each code line completion pulses amber on the corresponding rendered element; typing `<h1>` → the h1 appears *as the tag closes*. Save moment: dirty-dot clears → .4s browser flash → styled version (after CSS lines). States: `empty → typing → element → save-flash → styled`.
**Styles:** KINESTHETIC — *their* core design; the whole lesson is build-along; VISUAL — the sync-pulse; GUIDE — narrates each line *before* it types (intent before syntax, per manuscript Part C); CHALLENGER — "type it yourself, predict the render, then watch."

---

## DESIGN 20 — DEVTOOLS ELEMENTS + HIGHLIGHT + STYLE EDIT
*New STAGE. L005, L011, L013, L030, L031, L038, L090.*

**Type:** STAGE
**Look:** Mini-viewport strip on top (the page). Below — DevTools (reuse `dt` CSS): Elements tree left (selected row `#8AB4F8`), Styles sidebar right (rule blocks with checkboxes). **The coupling:** selecting a node draws the amber overlay on that element in the viewport. **The live edit:** uncheck `padding: 16px` → overlay visibly shrinks. Also render the DevTools margin/padding overlay colours (blue margin, green padding — the signature debugging look).
**Styles:** KINESTHETIC — debugging is doing; VISUAL — the overlay; MAPPER — "DevTools is the map between what you see and what the code says."

---

## DESIGN 21 — LIVE CONSOLE
*New STAGE. L005, L021, L022, L030, L032, L038.*

**Type:** STAGE
**Look:** Console (dark, `›` blue prompt). Typed input → Enter → output below: strings white, DOM elements blue, `undefined` grey. **Coercion moment:** `1 + "2"` → `"12"` (amber chip: type coercion!). **Error moment:** red block `Uncaught TypeError: Cannot read properties of null` + `at script.js:12` (see D-26 stack trace companion).
**Styles:** CHALLENGER — "predict the output" before Enter; READING — every value readable; COACH — drill series of expressions.

---

## DESIGN 22 — NETWORK WATERFALL
*Upgrades `dt` Network tab. L005, L034, L035, L036, L061, L070, L087, L090, L092.*

**Type:** STAGE
**Look:** Network panel; rows appear sequentially as the "page loads". Each row: name, method chip (GET green/POST amber), status (200 green, 404 red), size, and a **timing waterfall bar** — segmented blue DNS / green connect / grey wait / amber download, widths proportional. A 404 row turns red and cross-links to a console error.
**Styles:** VISUAL — the waterfall *is* latency made visible; READING — every row labelled; MAPPER — connects to the fetch pipeline (D-26).

---

## DESIGN 23 — PROMISE TRAFFIC LIGHT + AWAIT PAUSE
*New. L035, L036.*

**Type:** WB-BOARD
**Look:** Left — traffic light: 🟡 `pending` / 🟢 `fulfilled → .then()` / 🔴 `rejected → .catch()`. Right — `const data = await fetch(url)` with a ⏸ badge on `await` and `code resumes here ↓` — the "pause only this function" insight.
**Styles:** KINESTHETIC — "the function is waiting; the rest of the app is not" (show a second parallel track continuing); CHALLENGER — "which light if the server is down?"

---

## DESIGN 24 — CLASS BLUEPRINT → INSTANCES
*New. L052, L082, L107.*

**Type:** WB-BOARD
**Look:** Left — blueprint sheet (grid-paper) `class Course:` with fields `title, completed` + method `complete()`. Right — two instances: `Course("HTML")` (completed ✗) and `Course("CSS")` (completed ✓). Build arrows labelled `Course()` from blueprint to each. `self` annotated as "the instance the method is working on".
**Styles:** VISUAL — blueprint/houses; STORYTELLER — the blueprint metaphor narrated; CHALLENGER — "can `Course("HTML")` see CSS's title? Why not?"

---

## DESIGN 25 — SQL QUERY → RESULT GRID
*New STAGE. All CL04 (L063–L080).*

**Type:** STAGE
**Look:** Top — query editor (keywords coloured: SELECT blue, FROM green, WHERE amber, ORDER BY purple — ties to D-42 clause anatomy). Green ▶ Run button. Bottom — result grid: header row #2C3E50, zebra rows, `NULL` italic grey, footer `5 rows · 0.012s`. **JOIN moment:** two queries → wider result with column-source tints (user columns blue, orders green).
**Styles:** READING — tables are their medium; KINESTHETIC — "modify the WHERE, re-run, watch rows change"; COACH — drill: "how many rows if age > 21?"

---

## DESIGN 26 — ERROR STACK TRACE ANATOMY
*New. L030, L032, L035, L051, L099, L111.*

**Type:** WB-BOARD (companion card)
**Look:** Red header `TypeError` badge + message. Stack frames: `at handleSubmit (form.js:42)` — current frame expanded showing 3 source lines, error line amber. Annotation arrows: `← the function`, `← line 42`, `← the failing property`. Flip: the fix turns it green (reuse dw WRONG→RIGHT).
**Styles:** READING — every part named; CHALLENGER — "read the stack top-down — where do you look first?"

---

## DESIGN 27 — REACT PARTIAL RE-RENDER
*New. L082–L086, L097, L098.*

**Type:** STAGE
**Look:** Mini app (3 cards, one with a counter). Click `+` → **the component tree flashes amber (re-render) but only the counter DOM node gets a green update chip** — all else shows a blue "no change" ghost. Then props-flow arrows animate down the tree, each carrying a `title="L001"` chip. Diff view: two tree snapshots, changed node circled green.
**Styles:** VISUAL — the flash-and-chip pattern; CHALLENGER — "what re-renders if the parent's state changes?" (everything below it).

---

## DESIGN 28 — AUTH FLOW SEQUENCE STRIP
*New. L071, L072, L073, L094.*

**Type:** STAGE (6-panel L→R comic)
**Look:** ① login form (password masked) ② POST arrow → server with 🔒 bcrypt chip ③ JWT card (3 colour segments — header/payload/signature) ④ browser storage drawer ⑤ request with `Authorization: Bearer …` chip attached ⑥ `200 ✓` vs expired `401` → redirect.
**Styles:** MAPPER — the full journey map; KINESTHETIC — "you are the token — travel the strip"; CHALLENGER — "steal the token — what can you now do? what can't you?"

---

## DESIGN 29 — DOCKER BUILD + RUN + PORT BRIDGE
*New. L117, L118, L119, L120, L128.*

**Type:** STAGE, two frames
**Look:** Frame 1 — build log streaming: `Step 3/5 : RUN npm ci` → green `Using cache` chips on cached layers. Frame 2 — topology: host box containing container box (app + Node), port bridge arrow `:8080 → :80`, browser hitting `localhost:8080` ✓.
**Styles:** VISUAL + KINESTHETIC — "run it yourself" framing; READING — the log lines.

---

## DESIGN 30 — MERGE CONFLICT RESOLUTION
*New. L018, L112, L128.*

**Type:** STAGE, 3 frames
**Look:** ① two commit chains converging, red ✗ collision spark ② the file with conflict markers — `<<<<<<< HEAD` (yours, blue box), `=======`, `>>>>>>> feature` (theirs, green box) ③ resolved: one version, clean merged circle.
**Styles:** CHALLENGER — "whose version do you keep? What do you tell your teammate?"; STORYTELLER — "two people edited the same sentence."

---

## DESIGN 31 — BROWSER RENDER PIPELINE
*New. L005, L016, L097, L111, L115, L120.*

**Type:** WB-BOARD assembly line
**Look:** 5 stations L→R: `HTML bytes` → `DOM tree` (mini tree) → `+CSSOM` (second amber tree) → `Render tree` (merged, only visible nodes — a `display:none` node greys and drops) → `Paint` (page thumbnail assembles). A page-token travels, transforming at each station.
**Styles:** MAPPER — the master map of "how a page becomes pixels"; CHALLENGER — "which station does a CSS file affect? A JS file?"

---

## DESIGN 32 — ERD WITH CROW'S FOOT
*New. The biggest CL04 hole. L063, L075, L064, L065.*

**Type:** WB-BOARD
**Look:** `user` table (blue header: `id PK`, name, email) — `project` table (purple header: `id PK`, title, `owner_id FK` amber). Crow's-foot line project→user labelled `1 → many`. Legend: `PK primary` / `FK foreign`. Many-to-many variant adds the join table.
**Styles:** MAPPER — *their* signature: see the whole, zoom in; READING — key labels.

---

## DESIGN 33 — JOIN VENN + TABLE MERGE
*New. L065.*

**Type:** WB-BOARD
**Look:** Two circles (users, orders) overlapping; overlap labelled `INNER JOIN`. Below: the two tables merge into one wider result — columns keep source tints. LEFT JOIN variant: left circle fully tinted.
**Styles:** VISUAL — Venn is instinctive; KINESTHETIC — "drag the orders rows into the overlap."

---

## DESIGN 34 — HASHING ONE-WAY MACHINE
*New. L071.*

**Type:** WB-BOARD
**Look:** `"MyPassword123"` → 🔧 bcrypt gear → hash string. Reverse arrow **blocked** with 🚫. Login moment: re-hash → compare ✓ (two hash chips matching). Caption: "the database never sees your password."
**Styles:** STORYTELLER — "a blender: you can blend, you can't unblend"; CHALLENGER — "why can't the site email you your password?"

---

## DESIGN 35 — RBAC MATRIX
*New. L073.*

**Type:** WB-BOARD
**Look:** 3×4 grid: roles (Admin/Editor/Viewer) × actions (Read/Write/Delete/Admin), ✓ green / ✗ red. Animation: an Editor tries delete → ✗ pops; tries read → ✓.
**Styles:** READING — the matrix; CHALLENGER — "you're a Viewer — list everything you *can't* do."

---

## DESIGN 36 — INDEX VS TABLE SCAN
*New. L076.*

**Type:** WB-BOARD, split
**Look:** Left — a red pointer walking 1000 row-blocks one by one (`1000 comparisons`). Right — a small sorted index tree, pointer jumps (`~10 comparisons`). Speed chips.
**Styles:** VISUAL — the speed difference *felt*; COACH — "measure first" (ties to L097 profiling).

---

## DESIGN 37 — COMPONENT TREE ↔ RENDERED UI
*New. L082, L083, L088.*

**Type:** WB-BOARD
**Look:** Left — tree: `App → Header, Main → ProjectList → 3× ProjectCard`. Right — mini UI (header bar, 3 cards). Colour-matched regions; sync dotted-lines.
**Styles:** MAPPER — the React mental model in one image; VISUAL — region colours.

---

## DESIGN 38 — LOADING/ERROR/SUCCESS STATE CARDS
*New. L035, L087, L090, L038.*

**Type:** WB-BOARD, 3 cards + transition arrows
**Look:** 🟡 spinner `Loading…` / 🔴 `Error: Failed to fetch` / 🟢 data list. Arrows: `fetch → Loading → (fail→Error | success→Success) → retry → Loading`.
**Styles:** COACH — "every fetch you ever write ships these three states" — their checklist design; KINESTHETIC — build-along.

---

## DESIGN 39 — PYTHON NOTEBOOK CELL → OUTPUT
*New. All CL03 (L041–L060).*

**Type:** STAGE
**Look:** Cell with `In [1]:` (blue). Run → `In [*]` → output card expands: printed text, or mini line-chart, or **pandas DataFrame** (header bar, zebra rows, index column). venv moment: prompt prefix `(.venv)` green. `pip install` progress bar.
**Styles:** KINESTHETIC — the REPL loop (type→run→see→adjust); READING — the DataFrame table.

---

## DESIGN 40 — STRING SLICE RULER
*New. L048.*

**Type:** WB-BOARD
**Look:** `"CodeLaunch"` letters; index ruler above (0–9) and below (negative). Sliding window `[2:7]` highlights `deLau`. `[2:7]` chip; `[-1]` arrow to last char.
**Styles:** VISUAL — the window; KINESTHETIC — "slide the window to [0:4]".

---

## DESIGN 41 — TRY/EXCEPT DUAL PATH
*New. L051, L035.*

**Type:** WB-BOARD
**Look:** `try:` block, success arrow (green) flowing through, error arrow (red) jumping to `except:` block, both converging on `finally:` (amber, "ALWAYS runs").
**Styles:** CHALLENGER — "which lines run if line 2 throws? Trace them."

---

## DESIGN 42 — VENV BUBBLE
*New. L041.*

**Type:** WB-BOARD
**Look:** Grey system Python with global packages. Two project bubbles (blue/green), each with own package chips; `python -m venv .venv` creates a bubble; `source .venv/bin/activate` enters it. Package installed inside cannot cross the membrane.
**Styles:** VISUAL — the membrane; STORYTELLER — "each project gets its own kitchen."

---

## DESIGN 43 — SSR/SSG/CSR TIMELINES
*New. L092.*

**Type:** WB-BOARD, 3 horizontal timelines
**Look:** CSR — `request → empty HTML → JS loads → renders → visible` (slowest first paint). SSR — `request → server renders → full HTML → visible`. SSG — `build time → CDN → request → instant`. Trade-off chips under each.
**Styles:** MAPPER — the deployment decision map; CHALLENGER — "your site is a blog — which one?"

---

## DESIGN 44 — SERVER/CLIENT BOUNDARY WORLD
*New. L091.*

**Type:** WB-BOARD split-world
**Look:** Left (🖥️ server): DB access, secrets, no JS. Right (🌐 client): useState, effects, onClick. Centre gate: `'use client'`. Component chips placed each side.
**Styles:** MAPPER — *their* design for Next.js; CHALLENGER — "put useState in a server component — what happens?"

---

## DESIGN 45 — OWASP RADIAL THREAT MAP
*New. L113.*

**Type:** WB-BOARD
**Look:** Centre `Your App`; 6 spokes: 💉 Injection / 🔑 Broken Auth / 📤 XSS / 🔄 CSRF / 🔓 Access Control / 📊 Misconfig. Each spoke has a shield chip for the mitigation.
**Styles:** CHALLENGER — threat modelling is their pedagogy: "pick a spoke — how would you attack?"; MAPPER — the security landscape map.

---

## DESIGN 46 — CI/CD PIPELINE WITH FAILURE HALT
*New. L117, L118.*

**Type:** WB-BOARD
**Look:** Horizontal stages: `push → tests → lint → build → staging → prod`. A red ✗ at `tests` **halts** — remaining stages grey out, notification bubble reaches a developer avatar. Green path completes to prod with a 🚀.
**Styles:** COACH — pipeline-as-checklist; KINESTHETIC — "your push broke the build — read the halt."

---

## DESIGN 47 — CONTAINER VS VM LAYERS
*New. L119.*

**Type:** WB-BOARD, two stacks
**Look:** VM stack (app→deps→**guest OS**→hypervisor→host — tall, red "minutes to boot"). Container stack (app→deps→**runtime**→host — thin, green "milliseconds").
**Styles:** VISUAL — the height difference *is* the point; READING — layer labels.

---

## DESIGN 48 — DOCKER LAYER CACHE
*New. L119.*

**Type:** WB-BOARD
**Look:** 5 stacked layers. Change at layer 4 → layers 1–3 turn green `CACHED`, only 4–5 rebuild amber. Caption: "order layers least-often-changed first."
**Styles:** COACH — the Dockerfile-ordering rule made visual.

---

## DESIGN 49 — OBSERVABILITY 3 SIGNALS
*New. L111, L120.*

**Type:** WB-BOARD, 3 panels
**Look:** 📋 Logs (red error line), 📊 Metrics (line chart with a spike), 🔗 Traces (waterfall bars). Alert arrow: spike → logs → trace → the slow query highlighted.
**Styles:** CHALLENGER — "production is down — which signal do you read first?"

---

## DESIGN 50 — ARCHITECTURE TEMPLATE (capstone)
*New. L101, L126–L130.*

**Type:** WB-BOARD, editable
**Look:** Empty labelled boxes: Browser / API / Database / Auth / CDN / External APIs — with connection arrows, **label slots blank** for the learner's own services. The capstone diagram the learner fills in.
**Styles:** MAPPER + CHALLENGER — the capstone is their pedagogy.

---

## REMAINING UPGRADES (D-51–D-63) — one-line specs

- **D-51 Scope boxes** — nested global→function boxes, visibility arrows down-only, 🚫 outside. *(L024/L044)*
- **D-52 Branch+PR graph** — main line, feature branches diverge/rejoin, PR badge, review bubbles. *(L112)*
- **D-53 Object key-value card + access arrow** — `user.name` arrow lands on row, returns chip. *(L027/L047)*
- **D-54 Dict lookup scan** — amber pointer sweeps keys, lands, returns value. *(L047)*
- **D-55 List vs tuple** — whiteboard vs engraved stone; append vs new-stone. *(L046)*
- **D-56 Indentation bands** — colour-coded indent levels; error variant. *(L043)*
- **D-57 Data→Template→DOM** — array items animate into rendered `<li>`s. *(L031/L037)*
- **D-58 State cycle + drawer** — user→state→render loop; localStorage drawer. *(L033/L084)*
- **D-59 SQL clause anatomy** — colour-coded SELECT/FROM/WHERE/ORDER + filter+sort animation on a mini table. *(L064)*
- **D-60 3-tier stack** — Browser→FastAPI→PostgreSQL with protocol labels. *(L061/L095)*
- **D-61 Normalisation before/after** — duplicated rows red → split tables + FK. *(L063)*
- **D-62 JWT anatomy** — 3-segment token, decode→JSON, tamper→red. *(L071/L094)*
- **D-63 useEffect timeline** — mount/re-render/unmount markers, effect+cleanup bars. *(L086)*

---

# PART C — HOW THE LIBRARY MAPS TO ROLES

## C1. Learner-style routing (how the engine picks)

| Style | Prefers | Engine priority |
|---|---|---|
| **VISUAL** | D-01, 03, 07, 08, 09, 10, 22, 27, 31, 32, 37, 47 — anything with colour-coded spatial structure and animated packets/paths | `adaptive_prefer_diagram` → WB-BOARD designs first |
| **AUDITORY** | D-12 (numbered narration), 18, 23, 34, 42 — designs whose *beat order* matches spoken sentences; minimal motion | `adaptive_animation_level: minimal` → static-then-reveal, narration-paced |
| **KINESTHETIC** | D-05, 11, 16, 17, 19, 20, 25, 29, 39, 40 — anything with a *do-it* moment: type, run, predict, drag, click | `adaptive_prefer_live_code` → STAGE designs + countdown heroes |
| **READING** | D-04, 13, 26, 32, 35, 59, 47 — dense labelled anatomy, tables, matrices | `adaptive_text_density: high` → annotation rows, full labels |

## C2. Teacher-style deployment (how each persona sequences the same designs)

| Teacher | Signature use | Example with D-01 |
|---|---|---|
| **GUIDE** (small steps, we-language) | Every design shown **fully, slowly** — one beat per sentence, max 14 words | Walks all 4 beats: "we type the address… see the request… the server works… and here comes the response." |
| **MAPPER** (map first, then zoom) | Opens lessons with the *whole* design, then revisits zoomed | Shows D-01 complete, then D-31 (render pipeline): "this is where that response becomes pixels." |
| **CHALLENGER** (problem first) | Shows partial design, hides the answer beat, demands a prediction | Plays beats 1–2 only: "the request left — what exactly comes back? Write it, then watch." |
| **COACH** (recall-dense) | Design followed immediately by a quiz beat on its parts | D-01 → "which packet was the request? What code did the server return?" |
| **STORYTELLER** (situation first) | Wraps the design in an analogy frame before revealing it | "A restaurant. You order… D-01 *is* the order and the meal." |

## C3. Implementation contract for every design

1. **Stage size 1280×720**, dark-scheme first; reuse existing CSS tokens (`--acc #F2B84B`, `COL` board palette, `vs/tm/dt` window styles).
2. **Beat-reveal IDs** — every animated element has an `#id`; one narration sentence = one reveal.
3. **Each design = one `B(...)` template or one `build_*_steps()` function** — pluggable into the existing dispatcher priorities.
4. **Paired learner hints** — each design stamps `adaptive_design_id` so the adaptive layer can prefer it per style.
5. **Editable source** — SVG in `visual_library/svg/` so you can restyle without engine changes.

---

**Bottom line: 52 designs are missing, 19 exist but under-teach, 3 are production-ready. This library of 63 designs — 50 fully specified above — closes every gap across all 130 lessons, and every design is labelled for its learner styles and teacher personas so the engine and the instructors both know exactly when and how to use it.**
