# PART 3 — CSS
## D-07 to D-09: Box model, Flexbox axes, Grid tracks
*Lessons: L004, L011–L015 | CL01 Weeks 3–4*

---

# D-07 · BOX MODEL RINGS + BOX-SIZING COMPARE

## Teaching purpose
Every CSS layout bug comes from not understanding the box model. The two-panel design — standard versus border-box — answers the single most confusing CSS question: "why is my element wider than I set?"

## Learner × Teacher matrix

| | VISUAL | AUDITORY | KINESTHETIC | READING |
|---|---|---|---|---|
| **GUIDE** | Reveal rings inner→outer. "First the content — this is what you set with width and height. Then padding adds space inside the border. Then border is the visible line. Then margin pushes everything else away." | "Four layers, each one outside the last — content, padding, border, margin." | Add 2rem padding and watch the ring grow. Then switch to border-box and add it again — the ring stays the same outer size. | Every ring labelled with property name + 1-line definition. |
| **MAPPER** | Shows the total-width formula: `content + padding + border = total (content-box)`. Then border-box shows the formula inverting. | "Before border-box existed, every CSS developer had to do arithmetic. Border-box eliminates that." | Inspect an element in DevTools (D-20) — the DevTools overlay uses these exact colours. | Show the full shorthand: `*, *::before, *::after { box-sizing: border-box; }` annotated. |
| **CHALLENGER** | Show left panel only. "What is the total rendered width?" (answer: needs arithmetic). Then reveal right panel. | "If I set `width: 300px` and `padding: 20px` — what is the total on-screen width with content-box?" | Add padding in DevTools, observe the size change, then toggle box-sizing. | Show the two formulas before the diagram. |
| **COACH** | Show, quiz 5 scenarios: "width:200px, padding:10px, border:2px — total width content-box?" | Rapid drill: "content-box or border-box — which is the default? Which should you always use?" | Quiz with DevTools: set width + padding, predict total, verify. | Checklist: 5 rules every CSS developer follows on day one. |
| **STORYTELLER** | "Imagine a gift box. The toy inside is the content. The packing material is padding. The cardboard is the border. The gap on the shelf is margin." | Full gift-box analogy narrated before rings appear. | "Pack a box yourself — which part can you resize without changing the box footprint?" | Annotated gift-box diagram beside the rings. |

## Slots
```json
{
  "id":"d-07","lessons":["L011"],
  "slots":{
    "content_w":{"type":"text","default":"width: 20rem"},
    "padding":  {"type":"text","default":"padding: 1.5rem"},
    "border":   {"type":"text","default":"border: 1px solid #ccc"},
    "margin":   {"type":"text","default":"margin: 1rem"}
  }
}
```

## Beats
```json
{"beats":[
  {"i":0,"el":"#d07-content","say":"The content area is the innermost rectangle — the width and height you set directly."},
  {"i":1,"el":"#d07-padding","say":"Padding adds transparent space between the content and the border. It is part of the element's visible background."},
  {"i":2,"el":"#d07-border","say":"The border is the visible line around padding and content. It adds to the total size."},
  {"i":3,"el":"#d07-margin","say":"Margin is transparent space outside the border. It separates this element from its neighbours."},
  {"i":4,"el":"#d07-cb-formula","say":"With the default content-box, total width equals content plus padding plus border. That arithmetic surprises many beginners."},
  {"i":5,"el":"#d07-bb-panel","say":"With border-box, the stated width includes padding and border. The box never grows beyond what you set. This is why we apply it to every element at the top of a stylesheet."}
]}
```

## HTML fragment
```html
<template id="d07">
<div class="dz-frame" data-design="d-07">

  <!-- LEFT: concentric rings -->
  <div class="d07-panel">
    <div class="d07-panel-title">Default: content-box</div>
    <div class="d07-rings">

      <div id="d07-margin" class="d07-ring d07-margin rv" style="--i:3"
           role="region" aria-label="margin">
        <span class="d07-ring-label d07-rl-top">margin</span>
        <span class="d07-ring-def">pushes neighbours away</span>

        <div id="d07-border" class="d07-ring d07-border rv" style="--i:2">
          <span class="d07-ring-label d07-rl-top">border</span>
          <span class="d07-ring-def">visible line</span>

          <div id="d07-padding" class="d07-ring d07-padding rv" style="--i:1">
            <span class="d07-ring-label d07-rl-top">padding</span>
            <span class="d07-ring-def">inner space</span>

            <div id="d07-content" class="d07-ring d07-content rv" style="--i:0">
              <span class="d07-content-label">content</span>
              <span class="d07-content-sub">width × height</span>
            </div>

          </div>
        </div>
      </div>

    </div>

    <!-- Formula -->
    <div id="d07-cb-formula" class="d07-formula rv" style="--i:4">
      <code>total = content + padding + border</code>
    </div>
  </div>

  <!-- DIVIDER -->
  <div class="d07-vs">VS</div>

  <!-- RIGHT: border-box -->
  <div id="d07-bb-panel" class="d07-panel rv" style="--i:5">
    <div class="d07-panel-title d07-pt-green">border-box ✓</div>
    <div class="d07-rings d07-rings-bb">

      <div class="d07-ring d07-margin">
        <span class="d07-ring-label d07-rl-top">margin</span>
        <div class="d07-ring d07-border">
          <div class="d07-ring d07-padding-bb">
            <span class="d07-ring-label d07-rl-top" style="color:var(--c-amber)">↵ padding inside</span>
            <div class="d07-ring d07-content-bb">
              <span class="d07-content-label">content</span>
            </div>
          </div>
          <span class="d07-ring-label d07-rl-bot" style="color:var(--c-blue)">↑ border inside</span>
        </div>
      </div>

    </div>

    <div class="d07-formula d07-formula-green">
      <code>width stays <span data-slot="content_w">20rem</span></code>
    </div>
    <div class="d07-hint">
      <code>*, *::before, *::after { box-sizing: border-box; }</code>
    </div>
  </div>

</div>
</template>

<style>
[data-design="d-07"] {
  display: flex;
  align-items: center;
  justify-content: center;
  gap: 20px;
  padding: 32px;
}
.d07-panel { display: flex; flex-direction: column; align-items: center; gap: 14px; flex:1; }
.d07-panel-title {
  font: 700 13px var(--font-ui);
  color: var(--acc);
  text-transform: uppercase;
  letter-spacing: .06em;
}
.d07-pt-green { color: var(--c-green) !important; }

/* Rings */
.d07-rings { display: flex; justify-content: center; }
.d07-ring {
  display: flex; flex-direction: column;
  align-items: center; justify-content: center;
  position: relative;
  border-radius: 10px;
  padding: 18px;
}
.d07-margin  { background: rgba(148,163,184,.08); border: 2px dashed #94A3B8; min-width:290px; min-height:260px; }
.d07-border  { background: rgba(31,95,191,.1);    border: 4px solid var(--c-blue); min-width:220px; min-height:200px; }
.d07-padding { background: rgba(21,128,61,.1);    border: 3px solid var(--c-green); min-width:160px; min-height:146px; }
.d07-content { background: rgba(56,189,248,.12);  border: 2px solid #38BDF8; min-width:100px; min-height:80px; }
.d07-padding-bb { background:rgba(180,83,9,.12); border:3px solid var(--c-amber); min-width:160px; min-height:146px; }
.d07-content-bb { background:rgba(56,189,248,.12); border:2px solid #38BDF8; min-width:80px; min-height:60px; }

.d07-ring-label {
  position: absolute;
  font: 700 11px var(--font-ui);
  letter-spacing: .04em;
}
.d07-rl-top { top: 5px; left: 50%; transform: translateX(-50%); color: var(--acc); }
.d07-rl-bot { bottom: 5px; left: 50%; transform: translateX(-50%); }
.d07-ring-def {
  position: absolute;
  bottom: 5px; left: 50%; transform: translateX(-50%);
  font: 10px var(--font-ui);
  color: #9AA0A6;
  white-space: nowrap;
}
.d07-content-label { font: 700 13px var(--font-ui); color: #38BDF8; }
.d07-content-sub   { font: 11px var(--font-ui); color: #9AA0A6; }

.d07-formula {
  background: rgba(255,255,255,.06);
  border-radius: 8px;
  padding: 8px 16px;
}
.d07-formula code { font: 13px var(--font-mono); color: var(--c-amber); }
.d07-formula-green code { color: var(--c-green); }

.d07-hint code {
  font: 11px var(--font-mono);
  color: #9AA0A6;
}
.d07-vs {
  font: 700 18px var(--font-ui);
  color: rgba(255,255,255,.3);
  padding: 0 8px;
}
</style>
```

---

# D-08 · FLEXBOX AXES + JUSTIFY-CONTENT STATES

## Teaching purpose
The main/cross axis model is the conceptual key to Flexbox. Without it, `justify-content` and `align-items` are just magic strings. With it, they become predictable.

## Learner × Teacher matrix

| | VISUAL | AUDITORY | KINESTHETIC | READING |
|---|---|---|---|---|
| **GUIDE** | Axes drawn first with named arrows. "This horizontal arrow is the main axis — the direction items flow. This vertical arrow is the cross axis — perpendicular." | "Main axis = direction items stack. Cross axis = the other direction." | Change `flex-direction: column` and watch the axis arrows rotate. | Axes labelled with definitions; justify/align labelled with which axis each controls. |
| **MAPPER** | "The axis model is shared by Grid — same concepts, two dimensions." | "Every Flexbox problem starts by asking: which axis am I working on right now?" | Build a nav bar: predict which justify value centres the links. | Reference table: `justify-content` values + axis + effect. |
| **CHALLENGER** | Show 3 boxes, no axes. "Tell me what CSS property positions them centre." | "Without looking at the diagram — what controls spacing on the main axis?" | Predict the layout before each justify value is applied. | Show only property names; learner draws what the layout would look like. |
| **COACH** | Show, quiz: "what property controls spacing on the main axis?" 5 scenarios. | Rapid drill: `justify-content: space-between` — where do the boxes go? 5 values in 60 seconds. | Build: 5 layouts from spec in 5 minutes. | Reference card: 5 justify values + 3 align values, described in one line each. |
| **STORYTELLER** | "Flexbox is like a conveyor belt. The belt direction is the main axis. Justify-content spaces things along the belt." | Full conveyor-belt analogy narrated. | "You are the factory manager — arrange these boxes on the belt." | Conveyor metaphor annotated alongside the diagram. |

## Slots
```json
{
  "id":"d-08","lessons":["L013"],
  "slots":{
    "direction":{"type":"text","default":"row"},
    "jc_values":{"type":"lines","default":["flex-start","center","space-between"]}
  }
}
```

## Beats
```json
{"beats":[
  {"i":0,"el":"#d08-container","say":"A flex container holds flex items. By default, items arrange in a row."},
  {"i":1,"el":"#d08-main-axis","say":"The main axis runs in the direction items flow — left to right for flex-direction row."},
  {"i":2,"el":"#d08-cross-axis","say":"The cross axis runs perpendicular to the main axis. For a row container, that is top to bottom."},
  {"i":3,"el":"#d08-labels","say":"justify-content controls spacing along the main axis. align-items controls positioning on the cross axis."},
  {"i":4,"el":"#d08-states","say":"Here are the most common justify-content values: flex-start, center, and space-between."}
]}
```

## HTML fragment
```html
<template id="d08">
<div class="dz-frame" data-design="d-08">

  <!-- TOP: axis model -->
  <div class="d08-top">

    <div id="d08-container" class="d08-flex-box rv" style="--i:0"
         aria-label="Flex container with 3 items">
      <div class="d08-item">1</div>
      <div class="d08-item">2</div>
      <div class="d08-item">3</div>

      <!-- Main axis arrow -->
      <div id="d08-main-axis" class="d08-axis d08-main rv" style="--i:1"
           aria-label="Main axis left to right">
        <span class="d08-axis-label">main axis</span>
        <svg viewBox="0 0 200 20" width="200" height="20" aria-hidden="true">
          <line x1="4" y1="10" x2="196" y2="10" stroke="var(--c-amber)" stroke-width="3"/>
          <polygon points="196,5 206,10 196,15" fill="var(--c-amber)"/>
        </svg>
        <span class="d08-axis-prop">justify-content →</span>
      </div>

      <!-- Cross axis arrow -->
      <div id="d08-cross-axis" class="d08-axis d08-cross rv" style="--i:2"
           aria-label="Cross axis top to bottom">
        <svg viewBox="0 0 20 120" width="20" height="120" aria-hidden="true">
          <line x1="10" y1="4" x2="10" y2="116" stroke="var(--c-blue)" stroke-width="3"/>
          <polygon points="5,116 10,126 15,116" fill="var(--c-blue)"/>
        </svg>
        <span class="d08-cross-label">cross axis</span>
      </div>
    </div>

    <!-- Labels -->
    <div id="d08-labels" class="d08-labels rv" style="--i:3">
      <span class="d08-label-box" style="border-color:var(--c-amber)">
        <strong>justify-content</strong> — main axis spacing
      </span>
      <span class="d08-label-box" style="border-color:var(--c-blue)">
        <strong>align-items</strong> — cross axis position
      </span>
    </div>

  </div>

  <!-- BOTTOM: 3 justify-content states -->
  <div id="d08-states" class="d08-states rv" style="--i:4"
       aria-label="justify-content examples">

    <div class="d08-state" aria-label="flex-start">
      <div class="d08-state-box d08-jc-start">
        <div class="d08-si">1</div><div class="d08-si">2</div><div class="d08-si">3</div>
      </div>
      <code class="d08-state-label">flex-start</code>
    </div>

    <div class="d08-state" aria-label="center">
      <div class="d08-state-box d08-jc-center">
        <div class="d08-si">1</div><div class="d08-si">2</div><div class="d08-si">3</div>
      </div>
      <code class="d08-state-label">center</code>
    </div>

    <div class="d08-state" aria-label="space-between">
      <div class="d08-state-box d08-jc-between">
        <div class="d08-si">1</div><div class="d08-si">2</div><div class="d08-si">3</div>
      </div>
      <code class="d08-state-label">space-between</code>
    </div>

    <div class="d08-state" aria-label="space-around">
      <div class="d08-state-box d08-jc-around">
        <div class="d08-si">1</div><div class="d08-si">2</div><div class="d08-si">3</div>
      </div>
      <code class="d08-state-label">space-around</code>
    </div>

    <div class="d08-state" aria-label="flex-end">
      <div class="d08-state-box d08-jc-end">
        <div class="d08-si">1</div><div class="d08-si">2</div><div class="d08-si">3</div>
      </div>
      <code class="d08-state-label">flex-end</code>
    </div>

  </div>

</div>
</template>

<style>
[data-design="d-08"] {
  display: flex;
  flex-direction: column;
  align-items: center;
  gap: 28px;
  padding: 36px;
}
.d08-top { display: flex; flex-direction: column; align-items: center; gap: 16px; width: 100%; }

.d08-flex-box {
  position: relative;
  display: flex;
  align-items: center;
  gap: 16px;
  background: rgba(255,255,255,.04);
  border: 2px solid rgba(255,255,255,.18);
  border-radius: 10px;
  padding: 24px 32px;
  width: 640px;
}
.d08-item {
  width: 70px; height: 70px;
  background: var(--c-blue);
  border-radius: 8px;
  display: flex; align-items: center; justify-content: center;
  font: 700 22px var(--font-ui);
  color: #fff;
}

/* Axis overlays */
.d08-axis { position: absolute; }
.d08-main {
  bottom: -48px; left: 20px;
  display: flex; align-items: center; gap: 8px;
}
.d08-cross {
  top: 10px; right: -60px;
  display: flex; flex-direction: column; align-items: center; gap: 4px;
}
.d08-axis-label {
  font: 700 12px var(--font-ui);
  color: var(--c-amber);
  white-space: nowrap;
}
.d08-axis-prop {
  font: 11px var(--font-mono);
  color: rgba(242,184,75,.7);
  white-space: nowrap;
}
.d08-cross-label {
  font: 700 12px var(--font-ui);
  color: var(--c-blue);
  writing-mode: vertical-rl;
}

/* Labels */
.d08-labels { display: flex; gap: 20px; }
.d08-label-box {
  padding: 7px 14px;
  border: 1.5px solid;
  border-radius: 8px;
  font: 13px var(--font-ui);
  color: #D4D4D4;
  background: rgba(255,255,255,.05);
}

/* States */
.d08-states { display: flex; gap: 14px; align-items: flex-end; }
.d08-state  { display: flex; flex-direction: column; align-items: center; gap: 6px; }
.d08-state-box {
  display: flex;
  background: rgba(255,255,255,.04);
  border: 1px solid rgba(255,255,255,.14);
  border-radius: 8px;
  width: 170px; height: 60px;
  overflow: hidden;
}
.d08-si {
  width: 32px; height: 32px; margin: auto 0;
  background: var(--c-blue); border-radius: 5px;
  display: flex; align-items: center; justify-content: center;
  font: 700 14px var(--font-ui); color: #fff; flex-shrink: 0;
}
.d08-jc-start   { justify-content: flex-start; gap: 6px; padding: 0 6px; }
.d08-jc-center  { justify-content: center;     gap: 6px; }
.d08-jc-between { justify-content: space-between; padding: 0 6px; }
.d08-jc-around  { justify-content: space-around; }
.d08-jc-end     { justify-content: flex-end;   gap: 6px; padding: 0 6px; }
.d08-state-label { font: 600 12px var(--font-mono); color: var(--acc); }
</style>
```

---

# D-09 · GRID TRACKS + COLUMN/ROW LINES + SPAN

## Teaching purpose
CSS Grid uses a line-based coordinate system. Without seeing the numbered lines, `grid-column: 1 / span 2` is incomprehensible. With them, it becomes spatial coordinates.

## Learner × Teacher matrix

| | VISUAL | AUDITORY | KINESTHETIC | READING |
|---|---|---|---|---|
| **GUIDE** | Draw grid lines first (numbered). Then drop items in. "Line 1 starts on the left. Line 4 is the right edge. Item A starts at line 1 and spans 2 columns." | "Think of the lines as a ruler — you place items by saying 'start at mark 2, end at mark 4'." | Move item A to start at column 2 — which lines does it now touch? | Line numbers labelled; track sizes shown; code chip annotated. |
| **MAPPER** | "Grid is Flexbox in two dimensions — the same axis concept, now rows AND columns." | "If Flexbox is a conveyor belt, Grid is a table with named coordinates." | Build a page layout: header full-width, two columns below, footer full-width. Use only line numbers. | Reference: grid-column and grid-row shorthand values. |
| **CHALLENGER** | Show empty grid with line numbers. "Place a header spanning all 3 columns." | "Without looking — if columns are 1fr 2fr 1fr, which column is widest?" | Place items using ONLY the grid-column and grid-row CSS — no visual aid. | Show code, ask learner to draw the layout. |
| **COACH** | Show, quiz: "what line numbers define item A's position?" | 5-question drill: "line 2 to line 4 — how many columns?" | Timed layout challenge: match a target layout in 3 minutes using only CSS Grid. | Checklist: 5 grid properties + their purpose. |
| **STORYTELLER** | "Grid is a city map. The column lines are streets running North-South. Row lines are East-West. Item A's address is 1st-to-3rd street, 1st-to-2nd avenue." | Full city-map analogy narrated. | "Drive to item A's address using only the grid coordinates." | Annotated city-map metaphor beside diagram. |

## Slots
```json
{
  "id":"d-09","lessons":["L014"],
  "slots":{
    "cols":    {"type":"text","default":"1fr 2fr 1fr"},
    "item_a_code":{"type":"text","default":"grid-column: 1 / span 2"},
    "item_b_code":{"type":"text","default":"grid-row: 1 / 3"}
  }
}
```

## Beats
```json
{"beats":[
  {"i":0,"el":"#d09-grid","say":"A CSS Grid container divides space into columns and rows — called tracks."},
  {"i":1,"el":"#d09-col-lines","say":"Column lines are numbered from 1 on the left to one more than the number of columns. These are the coordinates you use to place items."},
  {"i":2,"el":"#d09-row-lines","say":"Row lines run across — numbered from 1 at the top. Every item has a column-start, column-end, row-start, and row-end."},
  {"i":3,"el":"#d09-item-a","say":"Item A starts at column line 1 and spans two columns — it ends at line 3. The CSS is: grid-column 1 slash span 2."},
  {"i":4,"el":"#d09-item-b","say":"Item B spans two rows — from row line 1 to row line 3. This is how headers and sidebars work."},
  {"i":5,"el":"#d09-code","say":"The code maps directly to the line numbers. Span 2 means cross 2 tracks, ending 2 lines past the start."}
]}
```

## HTML fragment
```html
<template id="d09">
<div class="dz-frame" data-design="d-09">

  <div class="d09-wrap">

    <!-- Main grid diagram -->
    <div id="d09-grid" class="d09-grid rv" style="--i:0"
         role="grid" aria-label="CSS Grid with 3 columns and 2 rows">

      <!-- Column line numbers (beat 1) -->
      <div id="d09-col-lines" class="d09-col-nums rv" style="--i:1" aria-label="Column line numbers">
        <span class="d09-line-num">1</span>
        <span class="d09-line-num">2</span>
        <span class="d09-line-num">3</span>
        <span class="d09-line-num">4</span>
      </div>

      <!-- Row line numbers (beat 2) -->
      <div id="d09-row-lines" class="d09-row-nums rv" style="--i:2" aria-label="Row line numbers">
        <span class="d09-rline-num">1</span>
        <span class="d09-rline-num">2</span>
        <span class="d09-rline-num">3</span>
      </div>

      <!-- Track size labels -->
      <div class="d09-track-labels">
        <span class="d09-track-lbl">1fr</span>
        <span class="d09-track-lbl d09-wide">2fr</span>
        <span class="d09-track-lbl">1fr</span>
      </div>

      <!-- Grid cells -->
      <div class="d09-cells">
        <!-- Item A: col 1/span2, row 1 (blue) -->
        <div id="d09-item-a" class="d09-item d09-item-a rv" style="--i:3"
             role="gridcell" aria-label="Item A spans 2 columns">
          <span class="d09-item-label">A</span>
          <span class="d09-item-span">col 1 → 3</span>
        </div>

        <!-- Item B: col 3, row 1/span2 (green) -->
        <div id="d09-item-b" class="d09-item d09-item-b rv" style="--i:4"
             role="gridcell" aria-label="Item B spans 2 rows">
          <span class="d09-item-label">B</span>
          <span class="d09-item-span">row 1 → 3</span>
        </div>

        <!-- Remaining cells -->
        <div class="d09-cell d09-cell-empty" role="gridcell" aria-label="Empty cell">C</div>
        <div class="d09-cell d09-cell-empty" role="gridcell" aria-label="Empty cell">D</div>
      </div>

    </div>

    <!-- Code chips (beat 5) -->
    <div id="d09-code" class="d09-code-panel rv" style="--i:5">
      <div class="d09-code-row">
        <span class="d09-item-dot d09-dot-a"></span>
        <code class="d09-code-line" data-slot="item_a_code">grid-column: 1 / span 2;</code>
      </div>
      <div class="d09-code-row">
        <span class="d09-item-dot d09-dot-b"></span>
        <code class="d09-code-line" data-slot="item_b_code">grid-row: 1 / 3;</code>
      </div>
      <div class="d09-hint">
        Track sizes: <code data-slot="cols">1fr 2fr 1fr</code>
      </div>
    </div>

  </div>

</div>
</template>

<style>
[data-design="d-09"] {
  display: flex;
  align-items: center;
  justify-content: center;
  padding: 40px;
}
.d09-wrap { display: flex; flex-direction: column; align-items: center; gap: 24px; }

.d09-grid {
  position: relative;
  width: 640px;
}

/* Column numbers */
.d09-col-nums {
  display: flex;
  justify-content: space-between;
  padding: 0 1px;
  margin-bottom: 4px;
}
.d09-line-num {
  font: 700 13px var(--font-mono);
  color: var(--c-amber);
  background: rgba(242,184,75,.12);
  width: 22px; text-align: center;
  border-radius: 4px;
}

/* Track size labels */
.d09-track-labels {
  display: grid;
  grid-template-columns: 1fr 2fr 1fr;
  gap: 4px;
  margin-bottom: 4px;
}
.d09-track-lbl {
  text-align: center;
  font: 700 11px var(--font-mono);
  color: #9AA0A6;
}
.d09-wide { color: var(--acc); }

/* Grid cells area */
.d09-cells {
  display: grid;
  grid-template-columns: 1fr 2fr 1fr;
  grid-template-rows: 100px 100px;
  gap: 6px;
  background: rgba(255,255,255,.04);
  border: 2px solid rgba(255,255,255,.12);
  border-radius: 8px;
  padding: 6px;
  position: relative;
}

/* Row numbers (absolute on the left) */
.d09-row-nums {
  position: absolute;
  left: -28px;
  top: 60px;
  display: flex;
  flex-direction: column;
  justify-content: space-between;
  height: 206px;
}
.d09-rline-num {
  font: 700 13px var(--font-mono);
  color: var(--c-blue);
  background: rgba(31,95,191,.15);
  width: 22px; text-align: center;
  border-radius: 4px;
}

/* Items */
.d09-item {
  display: flex; flex-direction: column;
  align-items: center; justify-content: center;
  border-radius: 8px;
  gap: 4px;
}
.d09-item-a {
  grid-column: 1 / span 2;
  background: rgba(31,95,191,.25);
  border: 2px solid var(--c-blue);
}
.d09-item-b {
  grid-column: 3;
  grid-row: 1 / 3;
  background: rgba(21,128,61,.25);
  border: 2px solid var(--c-green);
}
.d09-item-label { font: 700 20px var(--font-ui); color: #fff; }
.d09-item-span  { font: 11px var(--font-mono); color: #9AA0A6; }

.d09-cell { display:flex; align-items:center; justify-content:center;
            border: 1px dashed rgba(255,255,255,.18); border-radius:6px;
            font: 700 16px var(--font-ui); color: rgba(255,255,255,.25); }

/* Code panel */
.d09-code-panel {
  background: rgba(255,255,255,.04);
  border-radius: 10px;
  padding: 14px 20px;
  display: flex; flex-direction: column; gap: 8px;
}
.d09-code-row { display: flex; align-items: center; gap: 10px; }
.d09-item-dot { width:14px; height:14px; border-radius:50%; flex-shrink:0; }
.d09-dot-a { background: var(--c-blue); }
.d09-dot-b { background: var(--c-green); }
.d09-code-line { font: 14px var(--font-mono); color: var(--acc); }
.d09-hint { font: 12px var(--font-ui); color: #9AA0A6; }
.d09-hint code { font-family: var(--font-mono); color: var(--acc); }
</style>
```
