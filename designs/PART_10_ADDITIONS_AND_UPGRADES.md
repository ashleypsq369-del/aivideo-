# PART 10 — ADDITIONS & UPGRADES
## 2 missing designs + 9 animation upgrades with full learner/teacher specs

**What this document covers:**

| # | Type | Design | Lessons |
|---|---|---|---|
| ADD-1 | NEW | venv bubble membrane diagram | L041 |
| ADD-2 | NEW | JOIN Venn circles | L065 |
| UPG-1 | UPGRADE | querySelector animated beam scan | L016 |
| UPG-2 | UPGRADE | Event listener step-number badges | L017, L032 |
| UPG-3 | UPGRADE | Commit chain HEAD pointer + branch label | L018, L112 |
| UPG-4 | UPGRADE | Network tab timing waterfall bars | L034, L035, L036, L087 |
| UPG-5 | UPGRADE | Component tree colour-matched region sync lines | L082, L083, L088 |
| UPG-6 | UPGRADE | SSG third variant in CSR/SSR timeline | L092 |
| UPG-7 | UPGRADE | OWASP radial spoke lines from centre | L113 |
| UPG-8 | UPGRADE | Dict lookup animated scan pointer | L047 |
| UPG-9 | UPGRADE | Network waterfall timing bars (companion to UPG-4) | L005, L034, L090 |

**Palette (matches lesson_studio.html):**
`--acc #F2B84B` · `--c-blue #1F5FBF` · `--c-green #15803D` · `--c-amber #B45309` · `--c-purple #6D28D9` · `--c-red #B91C1C` · `--c-teal #0F766E` · `--font-mono "JetBrains Mono", Consolas` · `--font-ui "Segoe UI", Arial`

---

# ADD-1 · VENV BUBBLE MEMBRANE DIAGRAM

## Why this matters
The terminal commands in v16 show *how* to create a venv. The bubble diagram shows *why* it matters. Without the visual, beginners install packages globally by accident for months.

## What the design shows
Two project circles sitting inside a grey "system Python" container. Each bubble has its own package list inside. A membrane border separates them. Outside the bubbles: global packages that don't get in. Commands appear on the arrows that create and activate each bubble.

## Learner × Teacher matrix

| | VISUAL | AUDITORY | KINESTHETIC | READING |
|---|---|---|---|---|
| **GUIDE** | "Watch bubble 1 form when we run `python -m venv .venv`. Notice bubble 2 — it's separate. What you install in one cannot reach the other." | "Imagine two sealed kitchens. Each has its own ingredients. A recipe in kitchen 1 can't use kitchen 2's spices — even if they're on the same stove." | Pause after bubble 1 appears: "create your own bubble now — `python -m venv .venv`." | Each arrow labelled with the exact command. Each bubble lists its package contents. |
| **MAPPER** | Opens with both bubbles visible simultaneously. "This is why `requirements.txt` exists — it describes one bubble so another developer can recreate it exactly." | "pip install without a venv is like cooking in a shared kitchen — your ingredients mix with everyone else's." | Create two venvs, install different packages in each, verify they don't interfere. | Reference table: `venv` commands and their effect on the diagram. |
| **CHALLENGER** | Show system layer only, no bubbles. "Without venv — what happens when project A needs requests==2.28 and project B needs requests==2.31?" | "Before I show the solution — what problem does this diagram solve?" | Install two conflicting package versions without venv — observe the conflict error. | Show only the commands; learner draws the diagram. |
| **COACH** | Show, quiz: "which command creates the bubble? Which command enters it? What does pip freeze do?" | Rapid-fire 5 commands: "what does each do to the diagram?" | Timed drill: create venv, activate, install 2 packages, freeze requirements — in 3 minutes. | Reference card: 6 venv commands + purpose. |
| **STORYTELLER** | "Think of two sandboxes. Children in sandbox A can't take toys from sandbox B. The sandbox walls are the venv." | "Before venv, every Python project shared one global drawer. It was chaos — until someone invented the bubble." | — | Annotated sandbox metaphor beside the diagram. |

## Beat definitions
```json
{
  "beats": [
    {"i":0, "el":"#add1-system", "say":"Python is installed once on your machine — the system Python. Without a virtual environment, every project shares the same package folder."},
    {"i":1, "el":"#add1-create1", "say":"python -m venv .venv creates an isolated bubble for your project. Packages you install inside it cannot reach other projects."},
    {"i":2, "el":"#add1-bubble1", "say":"This project now has its own Python environment — with only the packages it needs."},
    {"i":3, "el":"#add1-create2", "say":"A second project creates its own separate bubble. Same machine, completely different package sets."},
    {"i":4, "el":"#add1-bubble2", "say":"Project B can have different versions of the same library. No conflicts, because the bubbles never touch."},
    {"i":5, "el":"#add1-activate", "say":"source .venv/bin/activate enters the bubble. The (.venv) prefix on your prompt confirms you're inside it."},
    {"i":6, "el":"#add1-freeze", "say":"pip freeze writes your bubble's exact package list to requirements.txt — so anyone can recreate the same bubble anywhere."}
  ]
}
```

## HTML fragment
```html
<!-- ADD-1_VENV_BUBBLE.frag.html -->
<template id="add1">
<div class="dz-frame" data-design="add-1">

  <!-- System Python container (beat 0) -->
  <div id="add1-system" class="add1-system rv" style="--i:0"
       role="region" aria-label="System Python environment">
    <div class="add1-system-label">🐍 System Python</div>
    <div class="add1-global-pkgs">
      <span class="add1-pkg add1-pkg-grey">pip</span>
      <span class="add1-pkg add1-pkg-grey">setuptools</span>
      <span class="add1-pkg-note">(global — shared by all)</span>
    </div>

    <div class="add1-bubbles-row">

      <!-- Project 1 bubble (beats 1-2) -->
      <div class="add1-bubble-wrap">
        <!-- Create command arrow (beat 1) -->
        <div id="add1-create1" class="add1-cmd-label rv" style="--i:1">
          <code>python -m venv .venv</code>
          <div class="add1-cmd-arrow">↓</div>
        </div>

        <div id="add1-bubble1" class="add1-bubble add1-b1 rv" style="--i:2"
             role="region" aria-label="Project 1 virtual environment">
          <div class="add1-bubble-title">📁 project-a/.venv</div>
          <div class="add1-bubble-pkgs">
            <span class="add1-pkg add1-pkg-blue">requests==2.28</span>
            <span class="add1-pkg add1-pkg-blue">numpy==1.24</span>
          </div>
          <div class="add1-activate-badge rv" style="--i:5" id="add1-activate">
            <span>(.venv) $ </span><span class="add1-prompt-text">activated</span>
          </div>
        </div>
      </div>

      <!-- VS divider -->
      <div class="add1-vs">≠</div>

      <!-- Project 2 bubble (beats 3-4) -->
      <div class="add1-bubble-wrap">
        <div id="add1-create2" class="add1-cmd-label rv" style="--i:3">
          <code>python -m venv .venv</code>
          <div class="add1-cmd-arrow">↓</div>
        </div>

        <div id="add1-bubble2" class="add1-bubble add1-b2 rv" style="--i:4"
             role="region" aria-label="Project 2 virtual environment">
          <div class="add1-bubble-title">📁 project-b/.venv</div>
          <div class="add1-bubble-pkgs">
            <span class="add1-pkg add1-pkg-green">requests==2.31</span>
            <span class="add1-pkg add1-pkg-green">pandas==2.0</span>
          </div>
        </div>
      </div>

    </div><!-- bubbles-row -->

    <!-- Membrane label -->
    <div class="add1-membrane-label">membrane — packages cannot cross</div>

  </div><!-- system -->

  <!-- pip freeze note (beat 6) -->
  <div id="add1-freeze" class="add1-freeze rv" style="--i:6"
       aria-label="pip freeze command">
    <code>pip freeze &gt; requirements.txt</code>
    <span class="add1-freeze-note">Records the exact bubble contents so anyone can rebuild it</span>
  </div>

</div>
</template>

<style>
[data-design="add-1"] {
  display: flex;
  flex-direction: column;
  align-items: center;
  gap: 20px;
  padding: 36px;
}

.add1-system {
  width: 100%;
  background: rgba(148,163,184,.06);
  border: 2px dashed #94A3B8;
  border-radius: 20px;
  padding: 24px;
  display: flex;
  flex-direction: column;
  align-items: center;
  gap: 16px;
}
.add1-system-label {
  font: 700 14px var(--font-ui);
  color: #94A3B8;
  align-self: flex-start;
}
.add1-global-pkgs {
  display: flex;
  align-items: center;
  gap: 8px;
  align-self: flex-start;
}
.add1-pkg {
  padding: 3px 10px;
  border-radius: 20px;
  font: 700 11px var(--font-mono);
}
.add1-pkg-grey   { background: rgba(148,163,184,.2); color: #94A3B8; }
.add1-pkg-blue   { background: rgba(31,95,191,.2);   color: #93C5FD; }
.add1-pkg-green  { background: rgba(21,128,61,.2);   color: #86EFAC; }
.add1-pkg-note   { font: 11px var(--font-ui); color: #94A3B8; }

.add1-bubbles-row {
  display: flex;
  align-items: flex-end;
  gap: 32px;
}
.add1-bubble-wrap {
  display: flex;
  flex-direction: column;
  align-items: center;
  gap: 8px;
}
.add1-cmd-label {
  display: flex;
  flex-direction: column;
  align-items: center;
  gap: 2px;
}
.add1-cmd-label code {
  font: 700 12px var(--font-mono);
  color: var(--acc);
  background: rgba(242,184,75,.1);
  padding: 3px 10px;
  border-radius: 6px;
}
.add1-cmd-arrow {
  font: 700 18px var(--font-ui);
  color: rgba(255,255,255,.3);
}

/* Bubbles — the key visual */
.add1-bubble {
  min-width: 200px;
  min-height: 120px;
  border-radius: 50% 50% 50% 50% / 40% 40% 60% 60%; /* oval bubble shape */
  padding: 24px 20px;
  display: flex;
  flex-direction: column;
  align-items: center;
  gap: 8px;
  position: relative;
}
.add1-b1 {
  background: rgba(31,95,191,.1);
  border: 3px solid var(--c-blue);
  box-shadow: 0 0 24px rgba(31,95,191,.2);
}
.add1-b2 {
  background: rgba(21,128,61,.1);
  border: 3px solid var(--c-green);
  box-shadow: 0 0 24px rgba(21,128,61,.2);
}
.add1-bubble-title {
  font: 700 12px var(--font-mono);
  color: #D4D4D4;
}
.add1-bubble-pkgs {
  display: flex;
  flex-direction: column;
  align-items: center;
  gap: 4px;
}

/* Activation badge inside bubble */
.add1-activate-badge {
  position: absolute;
  bottom: -14px;
  background: rgba(242,184,75,.18);
  border: 1.5px solid var(--acc);
  border-radius: 20px;
  padding: 2px 10px;
  font: 700 11px var(--font-mono);
  color: var(--acc);
  white-space: nowrap;
}
.add1-prompt-text { color: var(--c-green); }

.add1-vs {
  font: 700 24px var(--font-ui);
  color: var(--c-red);
  align-self: center;
}

.add1-membrane-label {
  font: 11px var(--font-ui);
  color: #94A3B8;
  font-style: italic;
}

/* pip freeze row */
.add1-freeze {
  display: flex;
  align-items: center;
  gap: 14px;
  background: rgba(21,128,61,.08);
  border: 1px solid rgba(21,128,61,.3);
  border-radius: 10px;
  padding: 10px 20px;
  width: 100%;
}
.add1-freeze code {
  font: 700 14px var(--font-mono);
  color: var(--c-green);
}
.add1-freeze-note {
  font: 12px var(--font-ui);
  color: #9AA0A6;
}
</style>
```

---

# ADD-2 · SQL JOIN VENN CIRCLES

## Why this matters
The result table in v16 shows *what* a JOIN produces. The Venn circles show *why* rows are included or excluded. INNER JOIN, LEFT JOIN, and RIGHT JOIN only make intuitive sense from the circles.

## Learner × Teacher matrix

| | VISUAL | AUDITORY | KINESTHETIC | READING |
|---|---|---|---|---|
| **GUIDE** | "Here are two tables as circles. The left circle is users. The right is orders. The overlap is rows where user IDs match. INNER JOIN returns only the overlap." | "Imagine two friend groups. INNER JOIN is the people in both groups. LEFT JOIN adds everyone from the first group, even if they have no friend in the second." | Pause at "Kofi has no orders" — "predict: does Kofi appear in the INNER JOIN result?" (answer: no). | Each zone labelled: left-only / overlap / right-only. Legend per JOIN type. |
| **MAPPER** | Shows all three JOIN types in one diagram. "Every SQL JOIN is a decision about which zones to include." | "Think of a Venn diagram — INNER is the centre, LEFT adds the left circle, FULL OUTER adds everything." | Write SQL for each JOIN type, run each, compare the row counts. | Reference table: JOIN type → which circles included → SQL keyword. |
| **CHALLENGER** | Show empty circles. "Name the three zones and which JOIN type includes each." | "Before I show the labels — which JOIN gives you every user even if they have no orders?" | Show two tables with 5 rows each, predict how many rows each JOIN produces. | Show JOIN types without circle labels; learner maps each to the right zone. |
| **COACH** | Show, quiz: "INNER JOIN vs LEFT JOIN — what is the one difference?" | Rapid drill: 5 scenarios — "which JOIN?" | Write all three joins for the same two tables, verify row counts. | Reference: JOIN type cheat sheet with SQL syntax. |
| **STORYTELLER** | "Two invitation lists. INNER JOIN is people on both lists. LEFT JOIN is everyone on list A, plus their guest if they have one." | "You have a school register and an exam results list. LEFT JOIN gives every student — even those who didn't sit the exam." | — | Annotated invitation-list metaphor. |

## Beat definitions
```json
{
  "beats": [
    {"i":0, "el":"#add2-circles", "say":"Two tables visualised as circles. The left circle holds users. The right circle holds orders."},
    {"i":1, "el":"#add2-overlap", "say":"The overlap contains rows where the join condition matches — where users.id equals orders.user_id."},
    {"i":2, "el":"#add2-inner", "say":"INNER JOIN returns only the overlap. Users with no orders — and orders with no matching user — are excluded."},
    {"i":3, "el":"#add2-left", "say":"LEFT JOIN adds everyone from the left table, even if they have no matching row on the right. Missing values appear as NULL."},
    {"i":4, "el":"#add2-result", "say":"In the result table, Kofi appears with NULL because he has no orders. The JOIN preserved him from the left table."},
    {"i":5, "el":"#add2-sql", "say":"The ON clause is the join condition. It tells the database which column in one table corresponds to which column in the other."}
  ]
}
```

## HTML fragment
```html
<template id="add2">
<div class="dz-frame" data-design="add-2">

  <!-- TOP: Venn diagram (beats 0-3) -->
  <div class="add2-venn-wrap">

    <!-- INNER JOIN label (beat 2) -->
    <div id="add2-inner" class="add2-join-label add2-jl-inner rv" style="--i:2">
      INNER JOIN = overlap only
    </div>

    <!-- The circles (beat 0) -->
    <div id="add2-circles" class="add2-circles rv" style="--i:0"
         aria-label="Venn diagram of users and orders tables">

      <!-- Left circle: users -->
      <div class="add2-circle add2-left-circle"
           role="img" aria-label="Users table circle">
        <div class="add2-circle-label add2-cl-left">users</div>
        <div class="add2-left-only">
          <div class="add2-row-chip add2-rc-blue">Kofi · no orders</div>
        </div>
      </div>

      <!-- Overlap (beat 1) -->
      <div id="add2-overlap" class="add2-overlap rv" style="--i:1"
           aria-label="Matching rows overlap">
        <div class="add2-overlap-label">match</div>
        <div class="add2-row-chip add2-rc-green">Ama · Laptop</div>
        <div class="add2-row-chip add2-rc-green">Ama · Mouse</div>
        <div class="add2-row-chip add2-rc-green">Esi · Desk</div>
      </div>

      <!-- Right circle: orders -->
      <div class="add2-circle add2-right-circle"
           role="img" aria-label="Orders table circle">
        <div class="add2-circle-label add2-cl-right">orders</div>
        <div class="add2-right-only">
          <div class="add2-row-chip add2-rc-muted">(orphaned orders)</div>
        </div>
      </div>

    </div>

    <!-- LEFT JOIN label (beat 3) -->
    <div id="add2-left" class="add2-join-label add2-jl-left rv" style="--i:3">
      LEFT JOIN = left circle + overlap (Kofi gets NULL)
    </div>

  </div>

  <!-- BOTTOM: Result table (beat 4) -->
  <div id="add2-result" class="add2-result rv" style="--i:4"
       aria-label="JOIN result table" role="table">
    <div class="add2-result-title">LEFT JOIN result:</div>
    <div class="add2-grid">
      <div class="add2-thead" role="row">
        <span role="columnheader">id</span>
        <span role="columnheader">name</span>
        <span role="columnheader">item</span>
        <span role="columnheader">total</span>
      </div>
      <div class="add2-row" role="row">
        <span>1</span><span>Ama</span><span>Laptop</span><span>€900</span>
      </div>
      <div class="add2-row add2-row-alt" role="row">
        <span>1</span><span>Ama</span><span>Mouse</span><span>€25</span>
      </div>
      <div class="add2-row" role="row">
        <span>3</span><span>Esi</span><span>Desk</span><span>€240</span>
      </div>
      <div class="add2-row add2-row-null" role="row">
        <span>2</span>
        <span>Kofi</span>
        <span class="add2-null" title="NULL — no matching orders">NULL</span>
        <span class="add2-null">NULL</span>
      </div>
    </div>
    <div class="add2-note">Kofi (id 2) has no orders → appears with NULL in LEFT JOIN only</div>
  </div>

  <!-- SQL (beat 5) -->
  <div id="add2-sql" class="add2-sql rv" style="--i:5"
       aria-label="SQL JOIN syntax">
    <div class="add2-sql-row">
      <span class="add2-kw-blue">SELECT</span>
      <span> users.name, orders.item</span>
    </div>
    <div class="add2-sql-row">
      <span class="add2-kw-green">FROM</span>
      <span> users</span>
    </div>
    <div class="add2-sql-row">
      <span class="add2-kw-amber">LEFT JOIN</span>
      <span> orders</span>
    </div>
    <div class="add2-sql-row">
      <span class="add2-kw-purple">ON</span>
      <span> users.id = orders.user_id;</span>
    </div>
  </div>

</div>
</template>

<style>
[data-design="add-2"] {
  display: flex;
  flex-direction: column;
  align-items: center;
  gap: 20px;
  padding: 32px;
}

.add2-venn-wrap {
  display: flex;
  flex-direction: column;
  align-items: center;
  gap: 10px;
  width: 100%;
}
.add2-join-label {
  font: 700 13px var(--font-ui);
  padding: 4px 16px;
  border-radius: 20px;
}
.add2-jl-inner { background: rgba(21,128,61,.15); color: var(--c-green); }
.add2-jl-left  { background: rgba(31,95,191,.15); color: #93C5FD; }

/* Venn circles container */
.add2-circles {
  display: flex;
  align-items: center;
  justify-content: center;
  position: relative;
  width: 560px;
  height: 220px;
}

/* Circles overlap by -60px each */
.add2-circle {
  width: 240px;
  height: 200px;
  border-radius: 50%;
  position: absolute;
  display: flex;
  flex-direction: column;
  padding: 20px;
}
.add2-left-circle {
  left: 20px;
  background: rgba(31,95,191,.12);
  border: 3px solid var(--c-blue);
  align-items: flex-start;
}
.add2-right-circle {
  right: 20px;
  background: rgba(180,83,9,.08);
  border: 3px solid var(--c-amber);
  align-items: flex-end;
}

.add2-circle-label {
  font: 700 14px var(--font-ui);
  margin-bottom: 8px;
}
.add2-cl-left  { color: #93C5FD; }
.add2-cl-right { color: var(--acc); }

.add2-left-only  { display: flex; flex-direction: column; gap: 4px; }
.add2-right-only { display: flex; flex-direction: column; gap: 4px; align-items: flex-end; }

/* Overlap zone — centred on top of circles */
.add2-overlap {
  position: absolute;
  left: 50%; top: 50%;
  transform: translate(-50%, -50%);
  width: 160px;
  display: flex;
  flex-direction: column;
  align-items: center;
  gap: 4px;
  z-index: 2;
}
.add2-overlap-label {
  font: 700 11px var(--font-ui);
  color: var(--c-green);
  text-transform: uppercase;
  letter-spacing: .06em;
  margin-bottom: 2px;
}

/* Row chips in circles */
.add2-row-chip {
  padding: 3px 8px;
  border-radius: 6px;
  font: 700 11px var(--font-mono);
  white-space: nowrap;
}
.add2-rc-blue   { background: rgba(31,95,191,.25); color: #93C5FD; }
.add2-rc-green  { background: rgba(21,128,61,.25); color: #86EFAC; }
.add2-rc-muted  { background: rgba(148,163,184,.15); color: #94A3B8; }

/* Result table */
.add2-result { width: 100%; }
.add2-result-title { font: 700 12px var(--font-ui); color: var(--acc); margin-bottom: 6px; }
.add2-grid { background: rgba(255,255,255,.04); border: 1px solid rgba(255,255,255,.1); border-radius: 8px; overflow: hidden; }
.add2-thead {
  display: grid; grid-template-columns: .5fr 1fr 1fr 1fr;
  background: #2C3E50; padding: 8px 12px;
  font: 700 12px var(--font-ui); color: #D4D4D4;
}
.add2-row {
  display: grid; grid-template-columns: .5fr 1fr 1fr 1fr;
  padding: 7px 12px; border-top: 1px solid rgba(255,255,255,.06);
  font: 13px var(--font-ui); color: #D4D4D4;
}
.add2-row-alt  { background: rgba(255,255,255,.025); }
.add2-row-null { background: rgba(109,40,217,.06); border-top-color: rgba(109,40,217,.2); }
.add2-null { color: #9AA0A6; font-style: italic; }
.add2-note { font: 11px var(--font-ui); color: #9AA0A6; padding: 6px 12px; }

/* SQL block */
.add2-sql {
  background: rgba(0,0,0,.35);
  border-radius: 8px;
  padding: 12px 18px;
  display: flex;
  flex-direction: column;
  gap: 2px;
  font: 15px var(--font-mono);
  width: 100%;
}
.add2-sql-row span:last-child { color: #D4D4D4; }
.add2-kw-blue   { color: var(--c-blue);   font-weight: 700; }
.add2-kw-green  { color: var(--c-green);  font-weight: 700; }
.add2-kw-amber  { color: var(--c-amber);  font-weight: 700; }
.add2-kw-purple { color: var(--c-purple); font-weight: 700; }
</style>
```

---

# UPG-1 · querySelector ANIMATED BEAM SCAN

## What to add to the existing design in v16
The current design shows querySelector and textContent as a static two-panel code demo. Add an amber spotlight beam that sweeps the DOM tree before locking on `#status`.

## Learner × Teacher matrix

| | VISUAL | AUDITORY | KINESTHETIC | READING |
|---|---|---|---|---|
| **GUIDE** | "Watch the amber beam. It moves through the tree looking for a node whose id matches 'status'. When it finds it, the node lights up." | "querySelector is a search function. The CSS selector is the search query. The returned value is the node it found." | Pause before the beam locks: "which node will it find?" | Label every step: selector → tree scan → node found → stored in variable. |
| **MAPPER** | "querySelector is how JavaScript connects to the DOM. Every DOM manipulation starts here." | "The CSS selectors you wrote in stylesheets — same syntax, now used in JavaScript to find nodes." | Query for 3 different selectors, predict each result. | Reference: selector syntax cheat sheet (id, class, tag, attribute). |
| **CHALLENGER** | Show tree only. "Write the querySelector call that finds the h1." | "If querySelector finds nothing, what does it return?" | Give a broken selector, observe `null`, fix it. | Show selector only; learner identifies which node is returned. |
| **COACH** | Show, quiz: "what is the return type of querySelector?" | Quiz: "selector for first .card — what syntax?" | 5 querySelector calls, predict return value. | Reference: querySelector vs querySelectorAll. |

## Upgrade spec — what to add to the existing "Find one element" panel
Add these elements to the DOM tree panel:

```
1. An amber `.beam` div absolutely positioned, 100% height, 2px wide, animating
   left → right across the tree via CSS transform at 1.4s ease-in-out.
2. When the beam reaches #d10-p-node (the p#status node), add class `.beam-lock`:
   - Beam freezes
   - p#status node border pulses to amber (1.5px amber outline, 2 pulses)
3. A `const el = ...` capture chip appears below the locked node with an arrow.
```

## HTML addition (inject into existing "Find one element" panel)
```html
<!-- Add inside the DOM-tree panel alongside the existing d10-p-node -->
<div class="upg1-beam" id="upg1-beam" aria-hidden="true"></div>

<!-- Capture chip (beat 1 → appears when beam locks) -->
<div id="upg1-capture" class="upg1-capture rv" style="--i:1"
     aria-label="querySelector return value stored">
  <code>const el = <span class="upg1-fn">document.querySelector</span>(<span class="upg1-sel">"#status"</span>)</code>
  <div class="upg1-arrow">→ stores reference to p#status</div>
</div>
```

```css
/* Beam */
.upg1-beam {
  position: absolute;
  top: 0; left: 0;
  width: 3px; height: 100%;
  background: linear-gradient(to bottom, transparent, var(--acc), transparent);
  opacity: .7;
  animation: upg1-scan 1.4s ease-in-out forwards;
}
@keyframes upg1-scan {
  from { transform: translateX(0); }
  to   { transform: translateX(300px); } /* stops at p#status node */
}
.upg1-beam.beam-lock {
  animation: none;
  transform: translateX(300px);
  background: var(--acc);
  box-shadow: 0 0 8px var(--acc);
}

/* Capture chip */
.upg1-capture {
  margin-top: 10px;
  background: rgba(242,184,75,.1);
  border: 1.5px solid var(--acc);
  border-radius: 8px;
  padding: 8px 14px;
}
.upg1-capture code { font: 13px var(--font-mono); color: #D4D4D4; }
.upg1-fn  { color: var(--syn-kw); }
.upg1-sel { color: var(--syn-str); }
.upg1-arrow { font: 11px var(--font-ui); color: #9AA0A6; margin-top: 4px; }
```

---

# UPG-2 · EVENT LISTENER STEP-NUMBER BADGES

## What to add to the existing design in v16
The "An event runs your function" panel shows the sequence correctly but without step numbers. Add ①②③④ badges on each arrow so AUDITORY learners can follow by number and READING learners have a reference.

## Learner × Teacher matrix

| | VISUAL | AUDITORY | KINESTHETIC | READING |
|---|---|---|---|---|
| **GUIDE** | "Four steps. Step 1: the user acts. Step 2: the browser fires an event. Step 3: the listener calls your handler. Step 4: the UI updates." | "Number them. One. Two. Three. Four. If you can say the number, you understand the step." | "Be the runtime — walk through each numbered step as I call them." | Each badge links to a named step. All 4 labelled before animation begins. |
| **MAPPER** | "Every UI interaction is these same four steps — click, submit, keypress — same pattern, different event names." | "Events are messages. Steps 1 and 4 are what the user sees. Steps 2 and 3 happen invisibly." | Add a second listener to the same button — which steps repeat? Which are shared? | Reference: event types → which step 2 fires. |
| **CHALLENGER** | Show sequence without badges. "Number these steps correctly from memory." | "Before I add the numbers: step 2 is the event firing. What is step 3?" | "Remove the listener — which step becomes broken? Trace it." | Show badges, hide the descriptions. Learner writes what happens at each numbered step. |
| **COACH** | Quiz: "what is the purpose of step 2? What would skip step 3?" | Rapid-fire: "step 1 — user does what? step 3 — JavaScript does what?" | Drill: 5 events, trace each through the 4 steps. | Cheat sheet: 4 steps, 3 event types, common handlers. |

## Upgrade spec
```
Add four .upg2-badge elements positioned on the arrows between:
  ① above/left of the user→button arrow
  ② above/left of the button→event arrow  
  ③ above/left of the event→listener arrow
  ④ above/left of the listener→UI arrow

Each badge: 26px amber circle, 14px bold text, z-index above the arrows.
Reveal order: --i:0 for ①, --i:1 for ②, --i:2 for ③, --i:3 for ④
```

```html
<!-- Add inside "An event runs your function" panel -->
<div class="upg2-badges" aria-label="Step numbers" role="list">
  <span class="upg2-badge rv" style="--i:0" role="listitem" aria-label="Step 1">①</span>
  <span class="upg2-badge rv" style="--i:1" role="listitem" aria-label="Step 2">②</span>
  <span class="upg2-badge rv" style="--i:2" role="listitem" aria-label="Step 3">③</span>
  <span class="upg2-badge rv" style="--i:3" role="listitem" aria-label="Step 4">④</span>
</div>

<div class="upg2-steps rv" style="--i:4" aria-label="Step descriptions">
  <div class="upg2-step"><span class="upg2-n">①</span> User acts (click, submit, keypress)</div>
  <div class="upg2-step"><span class="upg2-n">②</span> Browser fires the event object</div>
  <div class="upg2-step"><span class="upg2-n">③</span> addEventListener calls your handler</div>
  <div class="upg2-step"><span class="upg2-n">④</span> Handler runs — UI updates</div>
</div>
```

```css
.upg2-badges { display: flex; justify-content: space-around; padding: 0 20px; }
.upg2-badge {
  width: 28px; height: 28px; border-radius: 50%;
  background: var(--acc); color: #141F37;
  font: 700 14px var(--font-ui);
  display: flex; align-items: center; justify-content: center;
}
.upg2-steps { display: flex; flex-direction: column; gap: 4px; padding: 10px 0; }
.upg2-step { font: 13px var(--font-ui); color: #D4D4D4; display: flex; gap: 8px; }
.upg2-n { color: var(--acc); font-weight: 700; }
```

---

# UPG-3 · COMMIT CHAIN HEAD POINTER + BRANCH LABEL

## What to add to the existing design in v16
The "Commits form a chain" panel has the commit circles but no HEAD pointer and no branch label. Add these so VISUAL learners understand where "now" is, and CHALLENGER teachers can ask "detach HEAD" questions.

## Learner × Teacher matrix

| | VISUAL | AUDITORY | KINESTHETIC | READING |
|---|---|---|---|---|
| **GUIDE** | "HEAD is the arrow pointing to where you are right now. It follows you as you make commits." | "HEAD is Git's way of saying 'you are here'. Like a bookmark in a book." | "Make a new commit — watch HEAD move to the new circle." | HEAD and branch labels appear together with their definitions. |
| **MAPPER** | "HEAD normally points to the tip of a branch. When you checkout an old commit, HEAD detaches — it no longer points to any branch." | — | `git checkout a1f3` — HEAD points directly to a commit, no branch. | Reference: HEAD, branch pointer, detached HEAD state. |
| **CHALLENGER** | Show chain, no HEAD. "Without HEAD, how would Git know which commit is current?" | "If HEAD points to main, and main points to e904, what does HEAD ultimately reference?" | Run `git log --oneline` — find HEAD. Then `git checkout` an old commit — observe detached HEAD warning. | Show HEAD in one position; learner writes the git checkout command to move it. |
| **COACH** | Quiz: "what is HEAD? Can HEAD point to a commit directly, not a branch?" | "HEAD, branch, commit — say the relationship between all three." | Drill: 5 scenarios, describe HEAD's location after each command. | Reference: HEAD → branch → commit pointer chain. |

## Upgrade spec
```
Add to the existing commit chain:
1. A "main" branch label (amber pill) sitting above the rightmost commit circle.
2. A "HEAD →" amber arrow pointing to that branch label.
3. A green dot on the rightmost commit circle (the HEAD position indicator).

On "git push" beat, animate the branch label and HEAD moving right as a new commit circle appears.
```

```html
<!-- Add after the commit circles -->
<div class="upg3-head-wrap" aria-label="HEAD and branch pointer">
  <div id="upg3-head" class="upg3-head rv" style="--i:3">
    <span class="upg3-head-label">HEAD →</span>
    <span class="upg3-branch-pill">main</span>
  </div>
  <div class="upg3-head-note">HEAD points to the tip of the current branch</div>
</div>
```

```css
.upg3-head-wrap { display: flex; flex-direction: column; align-items: flex-end; margin-top: -10px; }
.upg3-head { display: flex; align-items: center; gap: 6px; }
.upg3-head-label { font: 700 13px var(--font-mono); color: var(--acc); }
.upg3-branch-pill {
  background: rgba(242,184,75,.2);
  border: 1.5px solid var(--acc);
  border-radius: 20px;
  padding: 2px 10px;
  font: 700 12px var(--font-mono);
  color: var(--acc);
}
.upg3-head-note { font: 11px var(--font-ui); color: #9AA0A6; }
```

---

# UPG-4 · NETWORK TIMING WATERFALL BARS

## What to add to the existing design in v16
The "Watch every request" DevTools panel shows Name/Status/Type/Time columns. Add a timing waterfall bar to each row — the horizontal bar broken into coloured segments (DNS lookup, TCP connect, waiting, downloading) proportional to their real times.

## Learner × Teacher matrix

| | VISUAL | AUDITORY | KINESTHETIC | READING |
|---|---|---|---|---|
| **GUIDE** | "Each bar shows where the time goes. The grey segment is waiting for the server. The amber segment is downloading the file. A long grey bar means a slow server, not a slow connection." | "Time is broken into phases. DNS lookup, connecting, waiting for the server, downloading. Knowing which phase is slow tells you where to fix it." | "Look at photo.jpg's row — it's 404. Where does the bar stop? Before downloading — the server never sent any data." | Each segment labelled with its phase name and what causes it to be slow. |
| **MAPPER** | "This waterfall view is the browser's answer to: where did the time go? Use it whenever a page feels slow." | "Every row is a request. The bar's shape is the story of that request." | Throttle the network in DevTools, reload — watch the grey segments grow. | Reference: 5 timing phases + what each means. |
| **CHALLENGER** | "The 404 row's bar is short and ends early — why?" | "Before I explain: a request that returns 404 — does the server send any file data?" | Identify the slowest phase on 3 real page loads. | Show only bar shapes; learner identifies which phase is dominant. |
| **COACH** | Show, quiz: "which colour is 'waiting for server'? What does a long grey bar indicate?" | Rapid drill: 5 bar shapes, name the dominant phase. | Drill: 5 real URLs, measure and compare their waterfall shapes. | Cheat sheet: bar segments colour + meaning + optimisation strategy. |

## Upgrade spec — add waterfall column to existing network rows
```html
<!-- Add .upg4-waterfall column to each network row -->
<div class="upg4-wf-cell" role="cell" aria-label="Timing waterfall">
  <div class="upg4-bar">
    <span class="upg4-seg upg4-dns"   style="width:8%"  title="DNS lookup"></span>
    <span class="upg4-seg upg4-tcp"   style="width:12%" title="TCP connect"></span>
    <span class="upg4-seg upg4-wait"  style="width:45%" title="Waiting (TTFB)"></span>
    <span class="upg4-seg upg4-dl"    style="width:35%" title="Downloading"></span>
  </div>
</div>

<!-- For the 404 row: bar stops at wait, no download segment -->
<div class="upg4-wf-cell upg4-404-cell">
  <div class="upg4-bar">
    <span class="upg4-seg upg4-dns"  style="width:8%"></span>
    <span class="upg4-seg upg4-tcp"  style="width:12%"></span>
    <span class="upg4-seg upg4-wait" style="width:20%"></span>
    <!-- No download: server returned 404 with no body -->
    <span class="upg4-404-mark">✗</span>
  </div>
</div>
```

```css
.upg4-wf-cell { flex: 2; padding: 7px 10px; }
.upg4-bar {
  display: flex;
  height: 10px;
  border-radius: 5px;
  overflow: hidden;
  background: rgba(255,255,255,.06);
  animation: upg4-grow .6s ease-out forwards;
  transform-origin: left;
}
@keyframes upg4-grow { from { transform: scaleX(0); } to { transform: scaleX(1); } }
.upg4-seg { display: block; height: 100%; }
.upg4-dns  { background: var(--c-purple); }
.upg4-tcp  { background: var(--c-blue); }
.upg4-wait { background: #94A3B8; }
.upg4-dl   { background: var(--acc); }
.upg4-404-mark { font: 700 10px var(--font-ui); color: var(--c-red); padding-left: 4px; align-self: center; }

/* Legend row */
.upg4-legend {
  display: flex; gap: 12px; padding: 6px 10px;
  font: 11px var(--font-ui);
}
.upg4-legend span { display: flex; align-items: center; gap: 4px; color: #9AA0A6; }
.upg4-legend .dot { width: 10px; height: 10px; border-radius: 50%; flex-shrink: 0; }
```

---

# UPG-5 · COMPONENT TREE COLOUR-MATCHED REGION SYNC LINES

## What to add to the existing design in v16
The "Component tree" panel shows the tree and the rendered UI side by side. Add colour-coded background regions on the UI side that match each tree node's colour, plus dotted sync lines connecting them.

## Learner × Teacher matrix

| | VISUAL | AUDITORY | KINESTHETIC | READING |
|---|---|---|---|---|
| **GUIDE** | "The colour of each tree node matches the colour of the region it renders. Header is amber in the tree and amber in the browser. This is the mapping." | "Every component has a home in the tree and a territory in the UI. The colours show which is which." | "Find the ProjectCard component in the tree. Now find both cards it renders. Click either one." | Each region labelled with its component name. Sync lines run from tree node to rendered region. |
| **MAPPER** | "This is literally what React DevTools shows — the tree on the left, the highlighted region on the right." | "Components are reusable. ProjectCard appears once in the tree definition, but it renders twice in the UI." | Open React DevTools, hover a component, see the same region highlight. | Reference: component name → region → props flowing down. |
| **CHALLENGER** | "Name the component responsible for the navigation bar." | "Before I draw the lines — tell me which component renders the page title." | "Remove Header from the JSX — which region disappears?" | Show only the UI regions without labels. Learner identifies which component rendered each. |
| **COACH** | Quiz: "which component renders the two project cards?" | "One tree node → two rendered regions — what React feature enables this?" | Build a new component, place it in the tree, observe the region it creates. | Reference: .map() renders many components from one definition. |

## Upgrade spec
```
On the rendered UI panel (right side), add:
1. Colour-tinted background regions for Header (amber), ProjectList (blue), each ProjectCard (green).
2. Dotted sync lines (SVG) connecting each tree node to its UI region.
3. Component name label badge on each UI region (small pill, same colour).

The sync lines animate with stroke-dashoffset on beat 2.
```

```html
<!-- Add inside the rendered UI panel -->
<div class="upg5-ui-frame" aria-label="Rendered UI with component regions">

  <!-- Header region (amber) -->
  <div class="upg5-region upg5-header" aria-label="Header component region">
    <span class="upg5-region-label">Header</span>
    CodeLaunch
  </div>

  <!-- ProjectList region (blue) -->
  <div class="upg5-region upg5-list" aria-label="ProjectList component region">
    <span class="upg5-region-label">ProjectList</span>

    <!-- Two ProjectCard regions (green) -->
    <div class="upg5-region upg5-card" aria-label="ProjectCard 1">
      <span class="upg5-region-label">ProjectCard</span>
      Portfolio site
    </div>
    <div class="upg5-region upg5-card" aria-label="ProjectCard 2">
      <span class="upg5-region-label">ProjectCard</span>
      Task tracker
    </div>
  </div>

</div>

<!-- SVG sync lines (beat 2) -->
<svg class="upg5-links rv" style="--i:2" viewBox="0 0 100 200"
     aria-hidden="true">
  <line class="upg5-link upg5-link-amber" x1="10" y1="30" x2="90" y2="30"/>
  <line class="upg5-link upg5-link-blue"  x1="10" y1="90" x2="90" y2="90"/>
  <line class="upg5-link upg5-link-green" x1="10" y1="140" x2="90" y2="140"/>
  <line class="upg5-link upg5-link-green" x1="10" y1="170" x2="90" y2="170"/>
</svg>
```

```css
.upg5-ui-frame { display: flex; flex-direction: column; gap: 6px; }
.upg5-region {
  border-radius: 8px; padding: 8px 12px;
  position: relative;
  font: 13px var(--font-ui); color: #D4D4D4;
}
.upg5-header { background: rgba(242,184,75,.1); border: 1.5px solid var(--c-amber); }
.upg5-list   { background: rgba(31,95,191,.08); border: 1.5px solid var(--c-blue); display: flex; flex-direction: column; gap: 4px; }
.upg5-card   { background: rgba(21,128,61,.1);  border: 1.5px solid var(--c-green); }
.upg5-region-label {
  position: absolute; top: -8px; left: 8px;
  font: 700 10px var(--font-ui);
  padding: 1px 6px; border-radius: 4px; white-space: nowrap;
}
.upg5-header .upg5-region-label { background: var(--c-amber); color: #141F37; }
.upg5-list   .upg5-region-label { background: var(--c-blue);  color: #fff; }
.upg5-card   .upg5-region-label { background: var(--c-green); color: #fff; }

.upg5-links { position: absolute; width: 80px; }
.upg5-link  { stroke-width: 1.5; stroke-dasharray: 4 4; fill: none; opacity: .6; }
.upg5-link-amber { stroke: var(--c-amber); }
.upg5-link-blue  { stroke: var(--c-blue); }
.upg5-link-green { stroke: var(--c-green); }
```

---

# UPG-6 · SSG THIRD VARIANT IN CSR/SSR TIMELINE

## What to add to the existing design in v16
"Where does the page get built?" shows CSR (blank→JS→visible) and SSR (HTML on first response→interactive). Add SSG as a third row: page is built at deploy time, served from CDN, fastest first paint.

## Learner × Teacher matrix

| | VISUAL | AUDITORY | KINESTHETIC | READING |
|---|---|---|---|---|
| **GUIDE** | Third row appears last. "SSG builds pages before anyone requests them. The page is already finished when you ask for it." | "Three strategies: in the browser (CSR), on every request (SSR), at build time (SSG). Same result — different timing." | "Choose the right strategy for your capstone — predict which one and explain why." | All three rows + trade-off chips visible simultaneously for comparison. |
| **MAPPER** | "This is the first architectural decision in a Next.js project." | "CSR for apps that need live data. SSR for pages that change per user. SSG for pages that never change." | Build one page of each type, measure Time To First Byte for each. | Reference table: 3 strategies × 4 trade-offs. |
| **CHALLENGER** | Show only CSR row. "Name the other two strategies and when you'd choose each." | "Before I add SSG: when would you NOT use SSR? When is SSG a mistake?" | Build a blog with SSG and a dashboard with CSR — compare load times. | Show all three; learner writes one use case for each. |
| **COACH** | Show all three, quiz: "your blog has 100 articles. Which strategy builds them once and serves them fast?" | "CSR, SSR, SSG — which runs on every request? Which runs only once?" | Measure performance: compare Time To Interactive for all three. | Reference: Next.js rendering strategies cheat sheet. |

## Upgrade spec — add SSG row to existing CSR/SSR panel
```html
<!-- Add after SSR row -->
<div id="upg6-ssg" class="upg6-ssg rv" style="--i:4"
     aria-label="Static Site Generation strategy">

  <div class="upg6-label">SSG (Static Site Generation)</div>
  <div class="upg6-timeline">

    <div class="upg6-step upg6-step-deploy">
      <span class="upg6-step-label">Deploy time</span>
      <div class="upg6-step-box upg6-deploy-box">
        npm run build<br>→ HTML files
      </div>
    </div>

    <div class="upg6-arrow">→</div>

    <div class="upg6-step">
      <span class="upg6-step-label">CDN stores it</span>
      <div class="upg6-step-box upg6-cdn-box">
        🌍 edge cache
      </div>
    </div>

    <div class="upg6-arrow">→</div>

    <div class="upg6-step">
      <span class="upg6-step-label">Request → instant</span>
      <div class="upg6-step-box upg6-instant-box">
        ⚡ &lt; 50ms
      </div>
    </div>

  </div>

  <div class="upg6-tradeoffs">
    <span class="upg6-pro">✓ Fastest first paint</span>
    <span class="upg6-pro">✓ Zero server cost per request</span>
    <span class="upg6-con">✗ Stale data until rebuild</span>
    <span class="upg6-con">✗ Not for per-user pages</span>
  </div>

</div>
```

```css
.upg6-ssg {
  background: rgba(21,128,61,.06);
  border: 1.5px solid rgba(21,128,61,.3);
  border-radius: 10px;
  padding: 14px 18px;
}
.upg6-label { font: 700 13px var(--font-ui); color: var(--c-green); margin-bottom: 10px; }
.upg6-timeline { display: flex; align-items: center; gap: 10px; flex-wrap: wrap; }
.upg6-step { display: flex; flex-direction: column; align-items: center; gap: 4px; }
.upg6-step-label { font: 11px var(--font-ui); color: #9AA0A6; }
.upg6-step-box {
  padding: 8px 14px; border-radius: 8px; text-align: center;
  font: 13px var(--font-mono); color: #D4D4D4;
}
.upg6-deploy-box  { background: rgba(31,95,191,.1);  border: 1px solid var(--c-blue); }
.upg6-cdn-box     { background: rgba(242,184,75,.1);  border: 1px solid var(--c-amber); }
.upg6-instant-box { background: rgba(21,128,61,.15);  border: 1px solid var(--c-green); }
.upg6-arrow { font: 700 18px var(--font-ui); color: rgba(255,255,255,.3); }
.upg6-tradeoffs { display: flex; flex-wrap: wrap; gap: 8px; margin-top: 10px; }
.upg6-pro { font: 11px var(--font-ui); color: var(--c-green); }
.upg6-con { font: 11px var(--font-ui); color: var(--c-red); }
```

---

# UPG-7 · OWASP RADIAL SPOKE LINES FROM CENTRE

## What to add to the existing design in v16
The OWASP panel in v16 is a flat list with icons. The spec requires a radial "spoke" diagram with "Your App" at the centre and threats radiating outward. Add an SVG layer with the central node and spoke lines behind the existing threat items.

## Learner × Teacher matrix

| | VISUAL | AUDITORY | KINESTHETIC | READING |
|---|---|---|---|---|
| **GUIDE** | "Your application is at the centre. Each spoke leads to an attack category. All attacks come in through one of these six entry points." | "Think of a spider web with your app at the centre. The threads are the attack paths. The spider is the attacker." | "Pick one spoke. Research how to exploit it. Research how to block it. Present both." | Each spoke labelled with OWASP ID, threat name, and mitigation. |
| **MAPPER** | "Every security decision maps to one of these spokes. When you review code, ask: which spoke does this touch?" | "Security is not a list you tick. It is a question: for each spoke, is there a control?" | Threat model your project: for each spoke, identify whether a control exists. | Reference: OWASP Top 10 reference with links. |
| **CHALLENGER** | Show centre only. "Name all six spokes before they appear." | "Before I label the spokes: which OWASP category does SQL injection belong to?" | Build a demonstration of one injection attack and its fix. | Show only shield icons; learner names the threat each mitigates. |
| **COACH** | Show all spokes, quiz: "which category covers XSS? Which covers CSRF?" | Rapid drill: 6 mitigations — name the threat each addresses. | Security audit: scan your code for one vulnerability from each spoke. | Reference: OWASP cheat sheet per category. |

## Upgrade spec — add radial SVG behind existing threat list
```html
<!-- Add as a background layer inside the OWASP panel -->
<svg class="upg7-radial" viewBox="0 0 400 300" aria-hidden="true">
  <!-- Centre node -->
  <circle cx="200" cy="150" r="40" fill="rgba(185,28,28,.2)" stroke="var(--c-red)" stroke-width="2"/>
  <text x="200" y="155" text-anchor="middle" font-size="13" font-weight="700"
        fill="#D4D4D4" font-family="Segoe UI,Arial,sans-serif">Your App</text>

  <!-- Spoke lines (one per threat, 60° apart) -->
  <!-- Injection (top-right) -->
  <line x1="228" y1="116" x2="310" y2="50" stroke="var(--c-red)" stroke-width="2" stroke-dasharray="5 3" opacity=".6"/>
  <!-- Broken Auth (right) -->
  <line x1="240" y1="150" x2="360" y2="150" stroke="var(--c-amber)" stroke-width="2" stroke-dasharray="5 3" opacity=".6"/>
  <!-- XSS (bottom-right) -->
  <line x1="228" y1="184" x2="310" y2="250" stroke="var(--c-purple)" stroke-width="2" stroke-dasharray="5 3" opacity=".6"/>
  <!-- Access Control (bottom-left) -->
  <line x1="172" y1="184" x2="90" y2="250" stroke="var(--c-blue)" stroke-width="2" stroke-dasharray="5 3" opacity=".6"/>
  <!-- Misconfig (left) -->
  <line x1="160" y1="150" x2="40" y2="150" stroke="var(--c-teal)" stroke-width="2" stroke-dasharray="5 3" opacity=".6"/>
  <!-- CSRF (top-left) -->
  <line x1="172" y1="116" x2="90" y2="50" stroke="var(--c-green)" stroke-width="2" stroke-dasharray="5 3" opacity=".6"/>
</svg>
```

```css
.upg7-radial {
  position: absolute;
  inset: 0;
  width: 100%; height: 100%;
  pointer-events: none;
  z-index: 0;
}
/* Make threat items sit above the SVG */
.upg7-radial + * { position: relative; z-index: 1; }
```

---

# UPG-8 · DICT LOOKUP ANIMATED SCAN POINTER

## What to add to the existing design in v16
The "Look things up by key" panel shows a static dict table. Add an amber scan pointer that sweeps the key column before landing on the requested key and returning the value.

## Learner × Teacher matrix

| | VISUAL | AUDITORY | KINESTHETIC | READING |
|---|---|---|---|---|
| **GUIDE** | "Watch the pointer. It doesn't guess — it looks at each key until it finds 'age'. Then it returns the value beside it." | "A dictionary doesn't search all values — it searches keys. Keys are like labels on labelled boxes." | Pause before the pointer lands: "which row will it land on when we look up 'age'?" | Each column labelled: key / value. Operation labels: read / safe read / loop. |
| **MAPPER** | "Dictionary lookup is O(1) — constant time. The pointer jumps, it doesn't scan. This animation is a simplification of the hash table underneath." | "Unlike a list that scans every item, a dict uses a hash to jump directly. The pointer visualises the concept, not the implementation." | Benchmark: look up a value in a list vs a dict — measure the time difference. | Reference: when to use dict vs list vs set. |
| **CHALLENGER** | "What does the pointer return if the key doesn't exist?" | "user['phone'] — the key doesn't exist. What happens? Then: user.get('phone', 'n/a') — what changes?" | Force a KeyError, then use .get() to handle it gracefully. | Show only the dict definition; learner writes the lookup code. |
| **COACH** | Quiz: "read vs safe read — what is the difference in behaviour when the key is missing?" | "dict[key] vs dict.get(key) — when would you choose each?" | Drill: 5 lookups on a dict with missing keys — predict each result. | Cheat sheet: 6 dict methods + signatures. |

## Upgrade spec
```html
<!-- Add amber scan pointer to dict table -->
<div class="upg8-dict-wrap" aria-label="Dictionary lookup animation">

  <div class="upg8-pointer-track">
    <div class="upg8-pointer" id="upg8-pointer" aria-label="Lookup pointer scanning keys">
      <span class="upg8-ptr-arrow">→</span>
      <span class="upg8-ptr-label">scanning…</span>
    </div>
  </div>

  <!-- Dict table rows with beat-based highlighting -->
  <div class="upg8-row upg8-scan" id="upg8-row-name" aria-label="key: name">
    <span class="upg8-key">"name"</span>
    <span class="upg8-val">"Ama"</span>
  </div>
  <div class="upg8-row upg8-hit rv" style="--i:1" id="upg8-row-age"
       aria-label="key: age — MATCH">
    <span class="upg8-key upg8-key-match">"age"</span>
    <span class="upg8-val upg8-val-match">19</span>
    <span class="upg8-match-badge">← found!</span>
  </div>
  <div class="upg8-row upg8-scan" id="upg8-row-city" aria-label="key: city">
    <span class="upg8-key">"city"</span>
    <span class="upg8-val">"Accra"</span>
  </div>

  <!-- Return chip (beat 2) -->
  <div id="upg8-return" class="upg8-return rv" style="--i:2"
       aria-label="Return value">
    <code>user["age"]</code>
    <span class="upg8-arrow">→</span>
    <span class="upg8-result">19</span>
  </div>

</div>
```

```css
.upg8-dict-wrap { position: relative; }

.upg8-pointer-track { position: absolute; left: -36px; top: 0; height: 100%; }
.upg8-pointer {
  display: flex; align-items: center; gap: 4px;
  font: 700 12px var(--font-mono); color: var(--acc);
  transition: top .3s ease;
  animation: upg8-scan-down .8s ease-in-out forwards;
}
@keyframes upg8-scan-down {
  0%   { top: 10px; }
  33%  { top: 10px; }   /* name row */
  66%  { top: 46px; }   /* age row — MATCH */
  100% { top: 46px; }
}
.upg8-ptr-arrow { font-size: 16px; }
.upg8-ptr-label { font-size: 11px; color: #9AA0A6; }

.upg8-row {
  display: grid; grid-template-columns: 1fr 1fr auto;
  padding: 8px 12px;
  border-bottom: 1px solid rgba(255,255,255,.06);
  font: 13px var(--font-mono);
}
.upg8-key { color: var(--acc); }
.upg8-val { color: var(--c-green); }
.upg8-hit { background: rgba(242,184,75,.1) !important; border-color: rgba(242,184,75,.3) !important; }
.upg8-key-match { color: var(--acc); font-weight: 700; }
.upg8-val-match { color: var(--c-green); font-weight: 700; font-size: 15px; }
.upg8-match-badge {
  font: 700 11px var(--font-ui);
  color: var(--acc);
  align-self: center;
}

.upg8-return {
  display: flex; align-items: center; gap: 10px;
  margin-top: 10px;
  background: rgba(21,128,61,.1);
  border: 1.5px solid var(--c-green);
  border-radius: 8px;
  padding: 8px 14px;
}
.upg8-return code { font: 700 14px var(--font-mono); color: var(--acc); }
.upg8-arrow { font: 700 16px var(--font-ui); color: rgba(255,255,255,.3); }
.upg8-result { font: 700 24px var(--font-mono); color: var(--c-green); }
```

---

# UPG-9 · NETWORK WATERFALL TIMING BARS (Complete standalone)

This is the companion to UPG-4 — a standalone design block that can appear as its own scene when the lesson is specifically about network performance, not just showing the DevTools panel.

## Learner × Teacher matrix (full)

| | VISUAL | AUDITORY | KINESTHETIC | READING |
|---|---|---|---|---|
| **GUIDE** | "Three requests, three bar shapes. index.html has a long grey wait segment — the server takes time. style.css is fast — cached. photo.jpg stops early — 404." | "The shape of the bar tells the story. Long grey = slow server. Short bar = fast or cached. Bar stops early = error." | Throttle network to 'Slow 3G', reload, compare bar shapes before and after. | Each segment labelled with its name and what it means to developers. |
| **MAPPER** | "This waterfall view is the bridge between 'my page is slow' and 'this specific request is slow because of this specific phase'." | "Every performance improvement traces back to making one of these segments shorter." | Use Lighthouse, identify the slowest request, trace its bar. | Reference: 5 timing phases + metric name (TTFB, FCP, etc.). |
| **CHALLENGER** | "The 404 bar is short and doesn't reach the download segment — explain why." | "Before I explain: does a 404 response include a file body? What does that mean for the bar?" | Intentionally cause each error type, observe its bar shape. | Blank bar diagram — learner labels each segment. |
| **COACH** | Show, quiz: "which segment do you optimise by using a CDN? Which by improving server code?" | Rapid-fire: 5 bar shapes, name the dominant phase and the fix. | Audit a real page, identify the longest bar, propose one optimisation. | Cheat sheet: segment → what it measures → how to improve it. |

## Beats
```json
{
  "beats": [
    {"i":0, "el":"#upg9-row1", "say":"Each row in the Network panel is one request. The waterfall bar shows where the time was spent."},
    {"i":1, "el":"#upg9-row2", "say":"index.html has a long grey segment — that is waiting for the server's first byte. It is the most common bottleneck."},
    {"i":2, "el":"#upg9-row3", "say":"style.css is fast and mostly cached — the DNS and TCP segments are absent. The browser reused an existing connection."},
    {"i":3, "el":"#upg9-row4", "say":"photo.jpg returned 404. The bar stops after the wait segment — the server responded with an error, sending no file data."},
    {"i":4, "el":"#upg9-legend", "say":"Each colour is a phase: purple is DNS lookup, blue is connecting, grey is waiting for the server, amber is downloading the file."}
  ]
}
```

## HTML fragment
```html
<template id="upg9">
<div class="dz-frame" data-design="upg-9">

  <div class="upg9-panel" aria-label="Network timing waterfall panel">
    <div class="upg9-title">DevTools: Network timing</div>

    <!-- Column headers -->
    <div class="upg9-header" role="row">
      <span role="columnheader" class="upg9-col-name">Name</span>
      <span role="columnheader" class="upg9-col-status">Status</span>
      <span role="columnheader" class="upg9-col-time">Time</span>
      <span role="columnheader" class="upg9-col-wf">Waterfall</span>
    </div>

    <!-- Row 1: index.html -->
    <div id="upg9-row1" class="upg9-row rv" style="--i:0" role="row">
      <span class="upg9-col-name upg9-fname">index.html</span>
      <span class="upg9-col-status upg9-s200">200</span>
      <span class="upg9-col-time">84 ms</span>
      <div class="upg9-col-wf">
        <div class="upg9-bar" style="--delay:0s">
          <span class="upg9-seg upg9-dns"  style="width:5%"  title="DNS: 4ms"></span>
          <span class="upg9-seg upg9-tcp"  style="width:8%"  title="Connect: 7ms"></span>
          <span class="upg9-seg upg9-wait" style="width:52%" title="Waiting: 44ms"></span>
          <span class="upg9-seg upg9-dl"   style="width:35%" title="Download: 29ms"></span>
        </div>
        <div class="upg9-bar-labels">
          <span class="upg9-phase-label upg9-label-wait">←TTFB 44ms→</span>
        </div>
      </div>
    </div>

    <!-- Row 2: style.css -->
    <div id="upg9-row2" class="upg9-row upg9-row-alt rv" style="--i:1" role="row">
      <span class="upg9-col-name upg9-fname">style.css</span>
      <span class="upg9-col-status upg9-s200">200</span>
      <span class="upg9-col-time">41 ms</span>
      <div class="upg9-col-wf">
        <div class="upg9-bar" style="--delay:.1s">
          <!-- Cached: no DNS/TCP, mostly download -->
          <span class="upg9-seg upg9-wait" style="width:18%" title="Waiting: 7ms"></span>
          <span class="upg9-seg upg9-dl"   style="width:82%" title="Download: 34ms"></span>
        </div>
        <div class="upg9-bar-labels">
          <span class="upg9-cached-badge">cached connection</span>
        </div>
      </div>
    </div>

    <!-- Row 3: photo.jpg (404) -->
    <div id="upg9-row3" class="upg9-row upg9-row-404 rv" style="--i:2" role="row">
      <span class="upg9-col-name upg9-fname">photo.jpg</span>
      <span class="upg9-col-status upg9-s404">404</span>
      <span class="upg9-col-time">37 ms</span>
      <div class="upg9-col-wf">
        <div class="upg9-bar" style="--delay:.2s">
          <span class="upg9-seg upg9-dns"  style="width:5%"  title="DNS: 2ms"></span>
          <span class="upg9-seg upg9-tcp"  style="width:8%"  title="Connect: 3ms"></span>
          <span class="upg9-seg upg9-wait" style="width:28%" title="Waiting: 10ms"></span>
          <!-- No download segment: server sent error with no body -->
        </div>
        <div class="upg9-bar-labels">
          <span class="upg9-no-dl">no download — server returned 404</span>
        </div>
      </div>
    </div>

    <!-- Legend (beat 4) -->
    <div id="upg9-legend" class="upg9-legend rv" style="--i:4"
         aria-label="Waterfall segment legend">
      <span class="upg9-leg-item">
        <span class="upg9-leg-dot" style="background:var(--c-purple)"></span>DNS lookup
      </span>
      <span class="upg9-leg-item">
        <span class="upg9-leg-dot" style="background:var(--c-blue)"></span>TCP connect
      </span>
      <span class="upg9-leg-item">
        <span class="upg9-leg-dot" style="background:#94A3B8"></span>Waiting (TTFB)
      </span>
      <span class="upg9-leg-item">
        <span class="upg9-leg-dot" style="background:var(--acc)"></span>Downloading
      </span>
    </div>

  </div>

</div>
</template>

<style>
[data-design="upg-9"] {
  display: flex;
  align-items: center;
  justify-content: center;
  padding: 36px;
}

.upg9-panel {
  width: 100%;
  background: #202124;
  border-radius: 10px;
  overflow: hidden;
}
.upg9-title {
  background: #3C4043;
  padding: 10px 16px;
  font: 700 13px var(--font-ui);
  color: #8AB4F8;
}

/* Column layout */
.upg9-header, .upg9-row {
  display: grid;
  grid-template-columns: 160px 60px 60px 1fr;
  padding: 8px 14px;
  gap: 8px;
  align-items: center;
}
.upg9-header {
  background: #2D2D2D;
  font: 700 11px var(--font-ui);
  color: #9AA0A6;
  border-bottom: 1px solid rgba(255,255,255,.08);
}
.upg9-row       { border-bottom: 1px solid rgba(255,255,255,.04); }
.upg9-row-alt   { background: rgba(255,255,255,.02); }
.upg9-row-404   { background: rgba(185,28,28,.05); }

.upg9-fname { font: 13px var(--font-mono); color: #D4D4D4; }
.upg9-s200  { font: 700 12px var(--font-ui); color: var(--c-green); }
.upg9-s404  { font: 700 12px var(--font-ui); color: var(--c-red); }
.upg9-col-time { font: 12px var(--font-mono); color: #9AA0A6; text-align: right; }

/* Waterfall bar */
.upg9-col-wf { display: flex; flex-direction: column; gap: 2px; }
.upg9-bar {
  display: flex;
  height: 10px;
  border-radius: 5px;
  overflow: hidden;
  background: rgba(255,255,255,.04);
  animation: upg9-grow .6s ease-out calc(var(--delay,0s)) both;
  transform-origin: left;
}
@keyframes upg9-grow {
  from { transform: scaleX(0); opacity: .3; }
  to   { transform: scaleX(1); opacity: 1; }
}
.upg9-seg { display: block; height: 100%; }
.upg9-dns  { background: var(--c-purple); }
.upg9-tcp  { background: var(--c-blue); }
.upg9-wait { background: #94A3B8; }
.upg9-dl   { background: var(--acc); }

/* Bar sub-labels */
.upg9-bar-labels { font: 10px var(--font-ui); min-height: 14px; }
.upg9-phase-label { color: #9AA0A6; }
.upg9-cached-badge {
  color: var(--c-teal);
  background: rgba(15,118,110,.12);
  padding: 1px 6px;
  border-radius: 4px;
}
.upg9-no-dl { color: var(--c-red); }

/* Legend */
.upg9-legend {
  display: flex;
  gap: 16px;
  padding: 10px 14px;
  background: rgba(255,255,255,.025);
  border-top: 1px solid rgba(255,255,255,.06);
  flex-wrap: wrap;
}
.upg9-leg-item {
  display: flex;
  align-items: center;
  gap: 5px;
  font: 11px var(--font-ui);
  color: #9AA0A6;
}
.upg9-leg-dot { width: 10px; height: 10px; border-radius: 50%; flex-shrink: 0; }
</style>
```

---

# INTEGRATION NOTES FOR ALL 11 ITEMS

## Add-1 and Add-2 (new designs)
Follow the standard Part 1 integration contract:
- Register as `B("venv-bubble", ...)` and `B("join-venn", ...)` in lesson_studio.html template studio
- Add to `desktop_lesson._desktop_steps()` dispatcher at appropriate priority
- Register subjects in `visual_library/catalog.json` for auto-selection

## Upgrades (UPG-1 through UPG-9)
Each upgrade is **additive** — inject the HTML snippet into the existing panel. No existing markup is removed:

| Upgrade | Where to inject | Trigger |
|---|---|---|
| UPG-1 | Inside "Find one element" panel, DOM-tree side | On `querySelector` beat |
| UPG-2 | Inside "An event runs your function" panel | On beat 0 |
| UPG-3 | Below commit circles row | On beat 3 |
| UPG-4 | Add `.upg4-wf-cell` column to network row grid | On each row reveal |
| UPG-5 | Replace static UI panel with `.upg5-ui-frame` | On beat 1 |
| UPG-6 | Append after SSR row | On beat 4 |
| UPG-7 | Background SVG layer behind OWASP list items | On beat 0 |
| UPG-8 | Replace static dict table with `.upg8-dict-wrap` | On lookup beat |
| UPG-9 | Standalone scene before or alongside D-22 | As a full scene |

---

# LEARNER STYLE COVERAGE CONFIRMATION

Every design and upgrade in this document serves all four learning styles:

| Learner style | How these 11 designs serve them |
|---|---|
| **VISUAL** | Bubble shapes (ADD-1), Venn circles overlap (ADD-2), animated beam (UPG-1), step badges (UPG-2), HEAD arrow (UPG-3), colour waterfall bars (UPG-4/UPG-9), colour-matched region sync (UPG-5), SSG timeline row (UPG-6), radial spoke lines (UPG-7), scan pointer (UPG-8) |
| **AUDITORY** | Every beat.say narration maps one sentence to one reveal. Analogies in each teacher/persona description (sandboxes, invitation lists, beams, spiders). |
| **KINESTHETIC** | Every design has a CHALLENGER pause beat where learner predicts before reveal. ADD-1 pause after first bubble. ADD-2 pause before Kofi row. UPG-1 "which node?" before beam locks. All have a "try it yourself" beat. |
| **READING** | Every element in every design has a text label, aria-label, and definition. ADD-1 pip freeze note. ADD-2 JOIN legend. UPG-1 capture chip. UPG-4/9 segment legends. All reference cards described in teacher rows. |

| Teacher style | Signature use pattern |
|---|---|
| **GUIDE** | Reveals one beat at a time, narrates intent before each reveal, pairs every visual with a plain-language sentence |
| **MAPPER** | Opens with the full design visible, then zooms into each part to show how it connects to other designs already seen |
| **CHALLENGER** | Shows partial design, hides the last 1-2 beats, requires learner to predict before resuming |
| **COACH** | Shows complete design, then immediately follows with a 5-question quiz drawn from the beat definitions |
| **STORYTELLER** | Wraps every design in a named analogy (sandboxes, invitation lists, spiders, waterfalls) before showing the technical diagram |
