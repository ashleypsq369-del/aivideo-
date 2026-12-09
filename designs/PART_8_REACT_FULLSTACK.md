# PART 8 — REACT & FULL-STACK
## D-27, D-37, D-38, D-43, D-44, D-63: React render, component tree, states, Next.js boundary, SSR, useEffect
*Lessons: L081–L105 | CL05 — Modern Full-Stack Development*

---

# D-27 · REACT PARTIAL RE-RENDER (STATE → ONLY CHANGED PART)

## Learner × Teacher matrix

| | VISUAL | AUDITORY | KINESTHETIC | READING |
|---|---|---|---|---|
| **GUIDE** | "Watch the whole tree flash amber — React re-renders the component. Now watch the DOM: only the counter number gets a green chip. Everything else gets a blue no-change ghost." | "React re-runs the component function. It compares the new output to the last. Only the differences go to the DOM." | Inspect in React DevTools — count flashes; observe the counter updates; name what didn't re-render. | Diff view: two trees side-by-side, changed node circled. |
| **MAPPER** | "This selective updating is the reason React exists. Without it, every click redraws the entire page." | "The virtual DOM is React's draft. It diffs the draft against the real page, then makes the minimum edits." | Add another piece of state — predict what else re-renders. | Reference: when does a component re-render? |
| **CHALLENGER** | "Name all the components that re-render if App's state changes." | "If I update state in a child component — does the parent re-render?" | Force an unnecessary re-render; observe it in React DevTools Profiler. | Show component tree; mark which nodes re-render on a parent state change. |
| **COACH** | Show, quiz: "which components re-render when counter changes?" | Rapid-fire: 5 scenarios — re-renders or not? | Build a memo() optimisation — confirm the reduction. | Reference: re-render rules — when React skips. |
| **STORYTELLER** | "React is an editor. When you change one paragraph, it doesn't retype the whole essay — it only changes the words that differ." | Full essay-editor analogy. | "Be the editor. I'll change one value — mark what changes." | Annotated essay metaphor. |

## Slots + Beats + HTML
```json
{"id":"d-27","lessons":["L082","L083","L084","L086","L097","L098"],"slots":{"counter_label":{"type":"text","default":"Completed"},"initial_count":{"type":"text","default":"0"},"updated_count":{"type":"text","default":"1"}}}
```
```json
{"beats":[
  {"i":0,"el":"#d27-app","say":"The App component renders a Header, a Counter card, and two ProjectCard components."},
  {"i":1,"el":"#d27-click","say":"Click the plus button — this triggers setCount, which updates state."},
  {"i":2,"el":"#d27-rerender","say":"React re-renders the Counter component. The whole component function runs again."},
  {"i":3,"el":"#d27-diff","say":"React diffs the new output against the previous. Only the number has changed — everything else is identical."},
  {"i":4,"el":"#d27-patch","say":"React patches only the changed DOM node. The Header and ProjectCards are untouched — no visual flash, no work."}
]}
```

```html
<template id="d27">
<div class="dz-frame" data-design="d-27">

  <!-- Mini app UI (left) -->
  <div id="d27-app" class="d27-app rv" style="--i:0"
       aria-label="React app UI">

    <!-- Header (never re-renders) -->
    <div class="d27-header d27-no-change">
      <span class="d27-no-change-badge rv" style="--i:4">no change</span>
      CodeLaunch
    </div>

    <!-- Counter card -->
    <div class="d27-counter-card" id="d27-counter-card">
      <span class="d27-counter-label" data-slot="counter_label">Completed</span>
      <div class="d27-counter-num" id="d27-num">
        <span class="d27-prev-num rv" style="--i:1" data-slot="initial_count">0</span>
        <span class="d27-new-num rv d27-update-chip" style="--i:3" data-slot="updated_count">1</span>
      </div>
      <button id="d27-click" class="d27-btn rv" style="--i:1"
              aria-label="Plus button">+</button>
    </div>

    <!-- Project cards (never re-render) -->
    <div class="d27-project-card d27-no-change">
      <span class="d27-no-change-badge rv" style="--i:4">no change</span>
      L001 — HTML
    </div>
    <div class="d27-project-card d27-no-change">
      <span class="d27-no-change-badge rv" style="--i:4">no change</span>
      L002 — CSS
    </div>

    <!-- Re-render flash (beat 2) -->
    <div id="d27-rerender" class="d27-rerender-flash rv" style="--i:2"
         aria-live="polite">⚡ Counter re-renders</div>

  </div>

  <!-- Diff view (beats 3-4) -->
  <div class="d27-diff-wrap">

    <div id="d27-diff" class="d27-diff rv" style="--i:3"
         aria-label="Virtual DOM diff">
      <div class="d27-diff-title">Virtual DOM diff</div>

      <div class="d27-diff-row">
        <div class="d27-diff-side d27-prev">
          <div class="d27-diff-label">Previous</div>
          <code>&lt;span&gt;<span data-slot="initial_count">0</span>&lt;/span&gt;</code>
        </div>
        <div class="d27-diff-side d27-next">
          <div class="d27-diff-label">New</div>
          <code class="d27-changed">&lt;span&gt;<span data-slot="updated_count">1</span>&lt;/span&gt;</code>
        </div>
      </div>

      <div id="d27-patch" class="d27-patch rv" style="--i:4">
        <span class="chip chip-green" style="font-size:11px">Patch: textContent = 1</span>
        <span class="d27-patch-note">1 DOM operation · 0 layout recalculations</span>
      </div>
    </div>

  </div>

</div>
</template>

<style>
[data-design="d-27"] {
  display:flex; align-items:flex-start; justify-content:center;
  gap:32px; padding:36px;
}

.d27-app {
  display:flex; flex-direction:column; gap:8px; min-width:220px;
}
.d27-header {
  background:#1E293B; border-radius:8px; padding:12px 16px;
  font:700 14px var(--font-ui); color:#D4D4D4;
  position:relative;
}

.d27-counter-card {
  background:rgba(109,40,217,.12); border:2px solid var(--c-purple);
  border-radius:10px; padding:14px;
  display:flex; flex-direction:column; align-items:center; gap:6px;
  animation: d27-flash-anim .4s ease 0s;
  animation-play-state: paused;
}
@keyframes d27-flash-anim { 0%,100%{background:rgba(109,40,217,.12)} 50%{background:rgba(242,184,75,.18)} }
.d27-counter-label { font:700 11px var(--font-ui); color:var(--acc); }
.d27-counter-num   { position:relative; min-height:40px; display:flex; align-items:center; }
.d27-prev-num { font:700 32px var(--font-mono); color:rgba(255,255,255,.3); text-decoration:line-through; }
.d27-new-num  { font:700 32px var(--font-mono); color:var(--c-green); }
.d27-update-chip {
  position:absolute; top:-12px; right:-12px;
  background:var(--c-green); color:#fff;
  border-radius:4px; padding:1px 6px; font:700 10px var(--font-ui);
}
.d27-btn {
  background:var(--c-purple); color:#fff; border:none; border-radius:8px;
  width:36px; height:36px; font:700 20px var(--font-ui);
}

.d27-project-card {
  background:rgba(31,95,191,.06); border:1px solid rgba(31,95,191,.3);
  border-radius:8px; padding:10px 14px;
  font:13px var(--font-ui); color:#D4D4D4; position:relative;
}
.d27-no-change { opacity:.5; }
.d27-no-change-badge {
  position:absolute; top:-8px; right:6px;
  background:rgba(31,95,191,.5); color:#8AB4F8;
  border-radius:4px; padding:1px 6px; font:700 9px var(--font-ui);
  white-space:nowrap;
}

.d27-rerender-flash {
  text-align:center; font:700 12px var(--font-ui);
  color:var(--c-amber); padding:4px;
}

/* Diff */
.d27-diff-wrap { flex:1; }
.d27-diff {
  background:rgba(255,255,255,.04); border:1px solid rgba(255,255,255,.12);
  border-radius:10px; padding:16px; display:flex; flex-direction:column; gap:12px;
}
.d27-diff-title { font:700 12px var(--font-ui); color:var(--acc); }
.d27-diff-row { display:flex; gap:12px; }
.d27-diff-side { flex:1; padding:10px; border-radius:8px; }
.d27-prev { background:rgba(185,28,28,.08); border:1px solid var(--c-red); }
.d27-next { background:rgba(21,128,61,.08); border:1px solid var(--c-green); }
.d27-diff-label { font:700 10px var(--font-ui); color:#9AA0A6; margin-bottom:4px; }
.d27-diff-side code { font:13px var(--font-mono); color:#D4D4D4; }
.d27-changed { color:var(--c-green); }

.d27-patch { display:flex; flex-direction:column; gap:4px; }
.d27-patch-note { font:11px var(--font-ui); color:#9AA0A6; }
</style>
```

---

# D-37 · COMPONENT TREE ↔ RENDERED UI

## Learner × Teacher matrix + Compact spec

| | VISUAL | AUDITORY | KINESTHETIC | READING |
|---|---|---|---|---|
| **GUIDE** | Colour-matched: tree node and its rendered region share the same accent. | "The tree on the left is the component hierarchy. The UI on the right is what it produces. Each component maps to a region." | "Name the component that renders the header." | Dotted sync-lines connect every node to its region. |
| **MAPPER** | "This mapping is what React DevTools shows. The tree IS the application's structure." | — | Add a new `<Footer />` to the tree. Where does it appear in the UI? | Reference: when to split one component into two. |
| **CHALLENGER** | Show UI only. "Draw the component tree." | — | Reorganise the tree: move ProjectCard into its own file. | Show tree; write the JSX. |

```json
{"id":"d-37","lessons":["L082","L083","L088"],"slots":{"app_name":{"type":"text","default":"App"},"child_1":{"type":"text","default":"Header"},"child_2":{"type":"text","default":"ProjectList"},"grandchild":{"type":"text","default":"ProjectCard"}}}
```
```json
{"beats":[
  {"i":0,"el":"#d37-tree","say":"Every React application is a tree of components. App is the root — it renders all other components."},
  {"i":1,"el":"#d37-ui","say":"The rendered UI on the right mirrors the tree on the left. Each node corresponds to a visible region."},
  {"i":2,"el":"#d37-links","say":"The colour-matching connects tree nodes to their rendered output. This mapping is what React DevTools displays."}
]}
```

```html
<template id="d37">
<div class="dz-frame" data-design="d-37">

  <!-- LEFT: Component tree -->
  <div id="d37-tree" class="d37-tree-panel rv" style="--i:0"
       aria-label="Component tree">
    <div class="d37-panel-title">Component tree</div>
    <div class="d37-tree">
      <div class="d37-node d37-node-app" data-slot="app_name">App</div>
      <div class="d37-children">
        <div class="d37-child-wrap">
          <div class="d37-vline"></div>
          <div class="d37-node d37-node-h1" data-slot="child_1">Header</div>
        </div>
        <div class="d37-child-wrap">
          <div class="d37-vline"></div>
          <div class="d37-node d37-node-pl" data-slot="child_2">ProjectList</div>
          <div class="d37-grandchildren">
            <div class="d37-gc-wrap">
              <div class="d37-vline d37-vline-sm"></div>
              <div class="d37-node d37-node-pc" data-slot="grandchild">ProjectCard</div>
            </div>
            <div class="d37-gc-wrap">
              <div class="d37-vline d37-vline-sm"></div>
              <div class="d37-node d37-node-pc" data-slot="grandchild">ProjectCard</div>
            </div>
          </div>
        </div>
      </div>
    </div>
  </div>

  <!-- SYNC LINES -->
  <div id="d37-links" class="d37-links rv" style="--i:2" aria-hidden="true">
    <svg viewBox="0 0 60 300" width="60" height="300">
      <path d="M2 60 Q30 70 58 60" stroke="#38BDF8" stroke-width="1.5" fill="none" stroke-dasharray="4 4" opacity=".6"/>
      <path d="M2 130 Q30 150 58 130" stroke="var(--c-amber)" stroke-width="1.5" fill="none" stroke-dasharray="4 4" opacity=".6"/>
      <path d="M2 200 Q30 220 58 200" stroke="var(--c-blue)" stroke-width="1.5" fill="none" stroke-dasharray="4 4" opacity=".6"/>
    </svg>
  </div>

  <!-- RIGHT: Rendered UI -->
  <div id="d37-ui" class="d37-ui rv" style="--i:1"
       aria-label="Rendered UI">
    <div class="d37-panel-title">Rendered UI</div>

    <div class="d37-rendered">
      <div class="d37-r-header">Header region (amber)</div>
      <div class="d37-r-list">
        <div class="d37-r-card">ProjectCard</div>
        <div class="d37-r-card">ProjectCard</div>
      </div>
    </div>
  </div>

</div>
</template>

<style>
[data-design="d-37"] {
  display:flex; align-items:flex-start; justify-content:center;
  gap:0; padding:36px;
}

.d37-tree-panel,.d37-ui { flex:1; padding:18px; }
.d37-panel-title { font:700 12px var(--font-ui); color:var(--acc); margin-bottom:12px; text-transform:uppercase; }

.d37-tree { display:flex; flex-direction:column; align-items:flex-start; gap:4px; }
.d37-node {
  padding:7px 14px; border-radius:8px; border:1.5px solid;
  font:700 13px var(--font-mono); color:#D4D4D4; white-space:nowrap;
}
.d37-node-app { border-color:rgba(255,255,255,.3); background:rgba(255,255,255,.04); }
.d37-node-h1  { border-color:var(--c-amber); background:rgba(242,184,75,.08); }
.d37-node-pl  { border-color:var(--c-blue);  background:rgba(31,95,191,.08); }
.d37-node-pc  { border-color:var(--c-green); background:rgba(21,128,61,.08); font-size:12px; }

.d37-children { margin-left:28px; border-left:2px solid rgba(255,255,255,.12);
                padding-left:10px; display:flex; flex-direction:column; gap:8px; }
.d37-child-wrap { display:flex; align-items:flex-start; gap:8px; flex-direction:column; }
.d37-grandchildren { margin-left:28px; border-left:2px solid rgba(255,255,255,.08);
                     padding-left:8px; display:flex; flex-direction:column; gap:4px; }
.d37-gc-wrap { display:flex; align-items:center; gap:6px; }
.d37-vline    { width:12px; height:2px; background:rgba(255,255,255,.12); flex-shrink:0; }
.d37-vline-sm { width:8px; }

.d37-links { flex:0 0 60px; margin-top:40px; }

/* Rendered UI */
.d37-rendered { display:flex; flex-direction:column; gap:8px; }
.d37-r-header {
  background:rgba(242,184,75,.12); border:1.5px solid var(--c-amber);
  border-radius:8px; padding:10px 14px;
  font:700 13px var(--font-ui); color:var(--acc);
}
.d37-r-list { display:flex; flex-direction:column; gap:6px; padding:8px;
              background:rgba(31,95,191,.06); border:1px solid rgba(31,95,191,.3); border-radius:8px; }
.d37-r-card { background:rgba(21,128,61,.1); border:1px solid var(--c-green);
              border-radius:6px; padding:8px 12px;
              font:13px var(--font-ui); color:#D4D4D4; }
</style>
```

---

# D-44 · NEXT.JS SERVER / CLIENT BOUNDARY

## Full spec

**Purpose:** Show server and client as two distinct worlds — what each can do, what the boundary means.

```json
{"id":"d-44","lessons":["L091","L092"],"slots":{"server_comp":{"type":"text","default":"DataTable"},"client_comp":{"type":"text","default":"SearchInput"}}}
```
```json
{"beats":[
  {"i":0,"el":"#d44-server","say":"Server components run on the server. They can access databases, read secrets, and fetch data — but they cannot use browser APIs, state, or event handlers."},
  {"i":1,"el":"#d44-client","say":"Client components run in the browser. They can use useState, useEffect, and event handlers — but they cannot access the database or server-only secrets."},
  {"i":2,"el":"#d44-gate","say":"The boundary is explicit. The 'use client' directive at the top of a file marks everything below it as a client component."},
  {"i":3,"el":"#d44-chips","say":"By default, every component is a server component. Only add 'use client' when you need browser-specific behaviour."}
]}
```

```html
<template id="d44">
<div class="dz-frame" data-design="d-44">

  <div class="d44-worlds">

    <!-- Server world -->
    <div id="d44-server" class="d44-world d44-server rv" style="--i:0"
         aria-label="Server world">
      <div class="d44-world-title">🖥️ Server</div>
      <ul class="d44-caps">
        <li class="d44-can">Database access</li>
        <li class="d44-can">Environment secrets</li>
        <li class="d44-can">fs, crypto, fetch</li>
        <li class="d44-cannot">useState ✗</li>
        <li class="d44-cannot">useEffect ✗</li>
        <li class="d44-cannot">onClick ✗</li>
      </ul>
      <div class="d44-comp-example" data-slot="server_comp">DataTable</div>
    </div>

    <!-- Gate -->
    <div id="d44-gate" class="d44-gate rv" style="--i:2"
         aria-label="use client boundary">
      <div class="d44-gate-line"></div>
      <div class="d44-gate-badge">
        <code>'use client'</code>
      </div>
      <div class="d44-gate-line"></div>
    </div>

    <!-- Client world -->
    <div id="d44-client" class="d44-world d44-client rv" style="--i:1"
         aria-label="Client world">
      <div class="d44-world-title">🌐 Client</div>
      <ul class="d44-caps">
        <li class="d44-can">useState ✓</li>
        <li class="d44-can">useEffect ✓</li>
        <li class="d44-can">onClick handlers ✓</li>
        <li class="d44-cannot">Database ✗</li>
        <li class="d44-cannot">Server secrets ✗</li>
      </ul>
      <div class="d44-comp-example" data-slot="client_comp">SearchInput</div>
    </div>

  </div>

  <!-- Hint (beat 3) -->
  <div id="d44-chips" class="d44-hint rv" style="--i:3">
    Default = server component · Add <code>'use client'</code> only when needed
  </div>

</div>
</template>

<style>
[data-design="d-44"] {
  display:flex; flex-direction:column; align-items:center;
  gap:20px; padding:36px;
}
.d44-worlds { display:flex; align-items:stretch; gap:0; width:100%; }

.d44-world {
  flex:1; border-radius:12px; padding:20px;
  display:flex; flex-direction:column; gap:10px;
}
.d44-server { background:rgba(31,95,191,.08); border:2px solid var(--c-blue); }
.d44-client { background:rgba(21,128,61,.08); border:2px solid var(--c-green); }
.d44-world-title { font:700 15px var(--font-ui); color:var(--acc); }

.d44-caps { list-style:none; padding:0; display:flex; flex-direction:column; gap:4px; }
.d44-can    { font:13px var(--font-ui); color:var(--c-green); }
.d44-can::before { content:"✓ "; }
.d44-cannot { font:13px var(--font-ui); color:var(--c-red); opacity:.7; }

.d44-comp-example {
  margin-top:auto; padding:8px 14px;
  background:rgba(255,255,255,.06); border-radius:8px;
  font:700 13px var(--font-mono); color:#D4D4D4; text-align:center;
}

.d44-gate {
  display:flex; flex-direction:column; align-items:center;
  justify-content:center; gap:4px; width:120px; flex-shrink:0;
}
.d44-gate-line { flex:1; width:3px; background:rgba(255,255,255,.18); }
.d44-gate-badge {
  background:rgba(255,255,255,.08); border:2px solid var(--acc);
  border-radius:8px; padding:6px 10px; writing-mode:vertical-rl;
  transform:rotate(180deg);
}
.d44-gate-badge code { font:700 12px var(--font-mono); color:var(--acc); }

.d44-hint {
  font:12px var(--font-ui); color:#9AA0A6; text-align:center;
}
.d44-hint code { font-family:var(--font-mono); color:var(--acc); }
</style>
```

---

# D-63 · useEffect LIFECYCLE TIMELINE

## Full spec

**Purpose:** Show when effects run, when cleanup runs, and why the dependency array matters.

```json
{"id":"d-63","lessons":["L086"],"slots":{"dep":{"type":"text","default":"[userId]"},"effect_code":{"type":"text","default":"loadProfile(userId)"},"cleanup_code":{"type":"text","default":"controller.abort()"}}}
```
```json
{"beats":[
  {"i":0,"el":"#d63-mount","say":"On mount, React runs the effect once after the first render."},
  {"i":1,"el":"#d63-effect-1","say":"The effect runs — here, it loads the user profile."},
  {"i":2,"el":"#d63-dep-change","say":"When the dependency changes, React first runs the cleanup from the previous effect."},
  {"i":3,"el":"#d63-cleanup","say":"Cleanup cancels the previous operation — here, aborting the in-flight request."},
  {"i":4,"el":"#d63-effect-2","say":"Then React runs the effect again with the new dependency value."},
  {"i":5,"el":"#d63-unmount","say":"On unmount, React runs cleanup one final time. This prevents memory leaks."}
]}
```

```html
<template id="d63">
<div class="dz-frame" data-design="d-63">

  <!-- Timeline row -->
  <div class="d63-timeline">

    <!-- Mount -->
    <div id="d63-mount" class="d63-event d63-ev-mount rv" style="--i:0"
         aria-label="Component mounts">
      <div class="d63-ev-dot"></div>
      <div class="d63-ev-label">Mount</div>
    </div>

    <div class="d63-line"></div>

    <!-- Render -->
    <div class="d63-event d63-ev-render">
      <div class="d63-ev-dot d63-dot-grey"></div>
      <div class="d63-ev-label d63-label-grey">render</div>
    </div>

    <div class="d63-line"></div>

    <!-- Effect 1 -->
    <div id="d63-effect-1" class="d63-event d63-ev-effect rv" style="--i:1">
      <div class="d63-ev-dot d63-dot-green"></div>
      <div class="d63-ev-label d63-label-green">effect runs</div>
      <code class="d63-ev-code" data-slot="effect_code">loadProfile(userId)</code>
    </div>

    <div class="d63-line"></div>

    <!-- Dep change -->
    <div id="d63-dep-change" class="d63-event d63-ev-dep rv" style="--i:2">
      <div class="d63-ev-dot d63-dot-amber"></div>
      <div class="d63-ev-label d63-label-amber">dep changes<br><span class="d63-dep" data-slot="dep">[userId]</span></div>
    </div>

    <div class="d63-line"></div>

    <!-- Cleanup -->
    <div id="d63-cleanup" class="d63-event d63-ev-cleanup rv" style="--i:3">
      <div class="d63-ev-dot d63-dot-red"></div>
      <div class="d63-ev-label d63-label-red">cleanup</div>
      <code class="d63-ev-code" data-slot="cleanup_code">controller.abort()</code>
    </div>

    <div class="d63-line"></div>

    <!-- Effect 2 -->
    <div id="d63-effect-2" class="d63-event d63-ev-effect rv" style="--i:4">
      <div class="d63-ev-dot d63-dot-green"></div>
      <div class="d63-ev-label d63-label-green">effect runs again</div>
      <code class="d63-ev-code">new userId</code>
    </div>

    <div class="d63-line"></div>

    <!-- Unmount -->
    <div id="d63-unmount" class="d63-event d63-ev-unmount rv" style="--i:5">
      <div class="d63-ev-dot d63-dot-red"></div>
      <div class="d63-ev-label d63-label-red">Unmount<br>cleanup final</div>
    </div>

  </div>

</div>
</template>

<style>
[data-design="d-63"] {
  display:flex; align-items:center; justify-content:center; padding:36px;
}
.d63-timeline {
  display:flex; align-items:flex-start; gap:0; width:100%;
  overflow-x:auto;
}
.d63-line { flex-shrink:0; width:40px; height:3px; background:rgba(255,255,255,.15); margin-top:30px; }
.d63-event {
  display:flex; flex-direction:column; align-items:center; gap:6px;
  min-width:100px; text-align:center;
}
.d63-ev-dot {
  width:18px; height:18px; border-radius:50%; flex-shrink:0;
  background:var(--acc);
}
.d63-dot-grey  { background:#9AA0A6; }
.d63-dot-green { background:var(--c-green); }
.d63-dot-amber { background:var(--c-amber); }
.d63-dot-red   { background:var(--c-red); }

.d63-ev-label { font:700 12px var(--font-ui); color:var(--acc); line-height:1.3; }
.d63-label-grey  { color:#9AA0A6; }
.d63-label-green { color:var(--c-green); }
.d63-label-amber { color:var(--c-amber); }
.d63-label-red   { color:var(--c-red); }

.d63-dep { font:700 11px var(--font-mono); color:var(--c-blue); }
.d63-ev-code {
  font:11px var(--font-mono); color:#9AA0A6;
  background:rgba(255,255,255,.06); border-radius:4px; padding:2px 6px;
}
</style>
```
