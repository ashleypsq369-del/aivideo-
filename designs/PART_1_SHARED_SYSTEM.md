# CODELAUNCH DESIGN LIBRARY — PART 1: SHARED SYSTEM + INTEGRATION CONTRACT

*This part defines the foundation every design uses. Build this once; every design in Parts 2–7 inherits it.*

---

## 1. Stage geometry

Every design renders inside the existing lesson_studio stage:

```
#screen  →  1280 × 720 (design canvas, letterboxed to 1920×1080 at capture)
```

- **WB-BOARD designs** render into `#wbs` (SVG, `viewBox="0 0 960 480"`) inside the `#wb` whiteboard window.
- **STAGE designs** render into `#hero` or a dedicated full-screen layer (see §4).

## 2. Design tokens (must match lesson_studio.html)

```css
:root {
  /* Board palette (COL array) */
  --c-blue:   #1F5FBF;   /* concepts, structure */
  --c-amber:  #B45309;   /* highlight, attention, working state */
  --c-green:  #15803D;   /* success, correct, output */
  --c-purple: #6D28D9;   /* abstract, React, authorisation */
  --c-red:    #B91C1C;   /* error, wrong, danger */
  --c-teal:   #0F766E;   /* alternate success, tools */

  /* Stage chrome */
  --acc:      #F2B84B;   /* gold spotlight, badges, active */
  --ink:      #1B2430;   /* text on light */
  --bg-soft:  #F4F2EC;   /* light panel */
  --bg-dark:  #141F37;   /* dark card */
  --bg-page:  #E7E8EA;   /* lesson board page */
  --line:     #DBEAFE;   /* grid lines */

  /* Terminal / editor feel (from #vs, #tm) */
  --ed-bg:    #1F1F1F;   --ed-bar: #181818;  --ed-sel: #04395E;
  --ed-tab:   #0078D4;   --tm-bash: #2B0A22; --tm-ps:   #012456;
  --syn-kw:   #569CD6;   --syn-str: #CE9178; --syn-num: #B5CEA8;
  --syn-cm:   #6A9955;

  /* Fonts */
  --font-ui:  "Segoe UI", Arial, sans-serif;
  --font-mono:"JetBrains Mono", Consolas, monospace;
}
```

## 3. Reveal engine (how designs animate)

Every animated element gets `class="rv"` plus `style="--i:N"` (beat index, 0-based). One shared keyframe:

```css
.rv { opacity: 0; transform: translateY(14px);
      animation: rv-in .55s cubic-bezier(.2,.7,.3,1) forwards;
      animation-delay: calc(var(--i, 0) * var(--beat-gap, 90ms)); }
@keyframes rv-in { to { opacity: 1; transform: none; } }

/* Draw-on arrows / paths (SVG) — class="d" already exists in studio:
   stroke-dashoffset 1000→0 over 0.9s, delay = --i × beat-gap */

/* Pop (scale) for nodes/boxes — class="pop" already exists */
```

**Beat contract:** the engine advances one beat per narration sentence. At beat N, all elements with `--i <= N` are visible. That's the entire animation system — you place elements, assign beat indices, done.

## 4. STAGE layer structure (for full-screen designs)

```html
<!-- Inside #screen, after #hero -->
<div id="dz" class="design-stage" hidden>
  <div class="dz-frame">          <!-- 1200×640 content area, centred -->
    <!-- design-specific markup -->
  </div>
</div>
```

```css
.design-stage { position:absolute; inset:0; z-index:60;
  display:flex; align-items:center; justify-content:center;
  background: radial-gradient(80% 120% at 50% 30%, #1D8FD0 0%, transparent 55%),
              linear-gradient(160deg, #071A33, #0B3A6F); }
.dz-frame { width:1200px; height:640px; }
```

## 5. Shared components (build these once, reuse everywhere)

### 5.1 Browser mini-window
```html
<div class="bw">                    <!-- browser window -->
  <div class="bw-bar"><span class="bw-addr mono">codelaunch.dev</span></div>
  <div class="bw-page"></div>        <!-- rendered content lands here -->
</div>
```
```css
.bw { background:#fff; border-radius:10px; overflow:hidden;
      box-shadow:0 12px 40px rgba(0,0,0,.45); }
.bw-bar { height:34px; background:#E8EAED; display:flex; align-items:center;
          padding:0 12px; gap:8px; }
.bw-addr { background:#fff; border-radius:14px; height:22px; flex:1;
           font:13px var(--font-mono); padding:2px 10px; color:#5f6368; }
```

### 5.2 Server rack
```html
<div class="srv"><div class="srv-u"></div><div class="srv-u"></div><div class="srv-u"></div></div>
```
```css
.srv { display:flex; flex-direction:column; gap:6px; padding:14px;
       background:#141F37; border-radius:8px; border:2px solid #38BDF8; }
.srv-u { height:26px; background:#0B1526; border-radius:4px;
         border-left:3px solid var(--c-green); }
```

### 5.3 Flying packet (request/response)
```html
<svg class="packet p-req" viewBox="0 0 60 36">
  <rect x="2" y="4" width="56" height="28" rx="4" fill="var(--c-amber)"/>
  <text x="30" y="23" text-anchor="middle" font-size="11"
        font-weight="700" fill="#fff">GET</text>
</svg>
```
```css
.packet { position:absolute; width:60px; }
.p-req  { offset-path: path("M 120 300 C 400 160, 680 160, 860 300");
          animation: fly 2.2s ease-in-out forwards; }
.p-res  { offset-path: path("M 860 360 C 680 520, 400 520, 120 360");
          animation: fly 2.2s ease-in-out .4s forwards; }
@keyframes fly { from { offset-distance: 0%; } to { offset-distance: 100%; } }
/* fallback for Chromium: animateMotion in SVG or translate keyframes */
```

### 5.4 Code line (typed)
```html
<div class="cl"><span class="ln">12</span><span class="cl-t"></span></div>
```
```css
.cl { display:flex; font:15px var(--font-mono); min-height:24px; }
.ln { width:34px; color:#6A9955; text-align:right; padding-right:10px; }
.cl-t { white-space:pre; color:#D4D4D4; }
/* typing: engine fills .cl-t via existing char-by-char logic in #vs;
   in stages, use width-reveal on a ::after or the .tw class from studio */
```

### 5.5 Beat-badge (step numbers on arrows)
```html
<span class="bb">1</span>
```
```css
.bb { position:absolute; width:26px; height:26px; border-radius:50%;
      background:var(--acc); color:#141F37; font:700 14px var(--font-ui);
      display:flex; align-items:center; justify-content:center; }
```

### 5.6 Chip (small labelled token)
```html
<span class="chip chip-green">200 OK</span>
```
```css
.chip { display:inline-flex; align-items:center; border-radius:999px;
        padding:3px 12px; font:600 13px var(--font-mono); color:#fff; }
.chip-green{background:var(--c-green);} .chip-amber{background:var(--c-amber);}
.chip-red{background:var(--c-red);}     .chip-blue{background:var(--c-blue);}
.chip-purple{background:var(--c-purple);}
```

### 5.7 Terminal strip
```html
<div class="term"><div class="t-line">$ <span class="t-typed">pwd</span></div>
<div class="t-out">/Users/alex/codelaunch-site</div></div>
```
```css
.term { background:var(--tm-bash); border-radius:8px; padding:14px;
        font:14px var(--font-mono); color:#8AE234; }
.t-out { color:var(--acc); margin:2px 0 6px; }
```

## 6. INTEGRATION CONTRACT — how a design becomes engine-ready

**This is the most important section.** When you bring back a designed part, it must satisfy this contract and I can wire it in ~20 minutes per design.

### 6.1 File you deliver per design
One self-contained `.html` fragment:
```html
<!-- D-XX_NAME.frag.html -->
<template id="dxx">
  <div class="dz-frame" data-design="d-xx">
    <!-- your markup, all animated elements class="rv" style="--i:N" -->
  </div>
</template>
<style> /* your CSS, scoped under [data-design="d-xx"] */ </style>
```

### 6.2 Rules (non-negotiable)
1. **Root:** single `.dz-frame[data-design="d-xx"]` (or, for WB-BOARD designs, a single `<g id="dxx-root">` inside 960×480).
2. **IDs:** every beat-reveal element has an id, and its `--i` equals the beat at which it appears.
3. **Say-slots:** each beat's narration goes in a JSON you also deliver:
```json
{ "id": "d-xx",
  "beats": [
    {"i":0, "el": "el-a", "say": "Narration sentence one."},
    {"i":1, "el": "el-b", "say": "Narration sentence two."}
  ],
  "total_w": 0
}
```
   (`total_w` left 0 — the engine computes hold time from TTS.)
4. **No external assets** — inline SVG only; system fonts or the two studio fonts.
5. **Both themes:** wrap colours that must switch in `var(--c-*)` tokens; test on dark stage (default). If a light variant is needed, gate it with `body[data-style="light"]`.
6. **Pause beats:** for KINESTHETIC/CHALLENGER use, you may mark a beat `"pause": true` — the engine inserts the ⏸ countdown ring there.

### 6.3 What I do on integration (per design)
1. Register the fragment in `lesson_studio.html` template studio.
2. Write the `build_dXX_steps()` in `design_stage.py` that emits:
```python
[{"hero": {"frag": "d-xx", "fills": {...}}, "say": beats[0].say, "w": auto},
 {"dz": {"beat": 1}, "say": beats[1].say},
 ...]
```
3. Add the dispatcher priority + `adaptive_design_id` so the learner-style router (Part C of the master doc) can prefer it.
4. Add the catalog entry + tests.

### 6.4 Fill-slots (designs must expose these)
Every design declares its content slots so the engine can inject real lesson content (this is what makes ONE design serve MANY lessons):

```json
{ "id": "d-01",
  "slots": {
    "url":        {"type":"text", "default":"codelaunch.dev"},
    "method":     {"type":"text", "default":"GET"},
    "path":       {"type":"text", "default":"/index.html"},
    "status":     {"type":"text", "default":"200 OK · HTML"}
  }
}
```
In your HTML, mark slot targets: `<span data-slot="url"></span>` — the engine fills them.

---

## 7. Part roadmap (design each part, bring back, I integrate)

| Part | Contents | Designs | Lessons unlocked |
|---|---|---|---|
| **1** | Shared system (this doc) | — | foundation |
| **2** | Web foundations I: HTTP, DNS, HTML, tags, tree+terminal, paths | D-01–D-06 | L001–L008 |
| **3** | CSS: box model, flexbox, grid, cascade, tokens, responsive | D-07–D-09 + T-07/T-09/T-12/T-26 | L004, L011–L015 |
| **4** | DOM, events, Git: DOM-tree, selector, events, git zones/chain/push, split live-render | D-10–D-14, **D-19** | L016–L019 + all CL01 coding |
| **5** | Programming core: variables, fork, loop, function, scope, array, object, promise, fetch | D-15–D-18, D-21–D-23, D-26, D-53, D-57, D-58 | L021–L038 |
| **6** | Python: venv, notebook, slice, try/except, OOP, indentation, list/tuple, dict | D-39–D-42, D-24, D-31, D-51, D-55, D-56 | L041–L060 |
| **7** | Backend: SQL grid, ERD, JOIN, JWT, hashing, RBAC, 3-tier, normalisation, transactions | D-25, D-28, D-32–D-36, D-59–D-62, D-13 | L061–L080 |
| **8** | React/full-stack: component tree, partial render, states, boundary, SSR timelines, router | D-27, D-37, D-38, D-43, D-44, D-63 | L081–L105 |
| **9** | Professional: CI/CD, containers, Docker, observability, OWASP, injection, branch+PR, architecture | D-29, D-30, D-45–D-50, D-52 | L106–L130 |

**Order matters:** Part 2 first (it unblocks the most lessons), then 4 (D-19 is the flagship), then downward.

---

## 8. Style/teacher routing recap (applies to every part)

When you design, remember WHO will use each element:
- Elements a **CHALLENGER** can hide → make them cleanly separable beat groups (the last beat = the reveal)
- Elements a **KINESTHETIC** learner needs to "touch" → give them a visual affordance (button, box, terminal prompt look)
- Elements a **READING** learner reads → every zone gets its own short label, never colour alone
- **AUDITORY** pacing → beats must map 1:1 to speakable sentences (max ~14 words)

Design each part, deliver the `.frag.html` + `beats.json` + `slots.json` per §6, and I'll integrate them into the engine with dispatcher wiring, adaptive routing, and tests.
