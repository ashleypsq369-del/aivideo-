# PART 9 — PROFESSIONAL ENGINEERING
## D-29, D-30, D-45–D-50, D-52: CI/CD, containers, Docker, observability, security, branching, architecture
*Lessons: L106–L130 | CL06 — Professional Software Engineering*

---

# D-45 · OWASP RADIAL THREAT MAP

## Learner × Teacher matrix

| | VISUAL | AUDITORY | KINESTHETIC | READING |
|---|---|---|---|---|
| **GUIDE** | Each spoke pops in with its threat type, then its shield mitigation. | "Security is not a checklist. It is a question: what does an attacker want, and how might they get it?" | "Pick one spoke. Research the control. Present it to the group." | Each spoke: threat type, attack vector, mitigation, OWASP ranking. |
| **MAPPER** | "Every design decision you make maps to one of these spokes. This is the full landscape." | "These are not independent topics — many mitigations protect against multiple threats." | Build a threat model for your project using this map. | Full OWASP Top 10 reference beside the diagram. |
| **CHALLENGER** | Show centre + empty spokes. "Name all 6 categories." | "Before I label the spokes — name 3 attack categories from memory." | Audit code: find one real instance of each threat type. | Show only threat names; learner writes the mitigation. |
| **COACH** | Show, quiz: "which spoke covers SQL injection? Which covers forged requests?" | Rapid-fire: 6 threats, 6 mitigations. | Build 3 mitigations into a real endpoint. | Reference: OWASP Top 10 cheat sheet. |
| **STORYTELLER** | "Imagine your app is a building. The spokes are the entry points. Each shield is a lock." | Full building analogy narrated. | — | Annotated building metaphor. |

## Slots + Beats + HTML
```json
{"id":"d-45","lessons":["L113","L074","L079"],"slots":{}}
```
```json
{"beats":[
  {"i":0,"el":"#d45-centre","say":"Every web application has a surface of things an attacker might target. This map shows the most common categories."},
  {"i":1,"el":"#d45-injection","say":"Injection — untrusted input interpreted as commands or queries. Mitigated by parameterised queries and input validation."},
  {"i":2,"el":"#d45-auth","say":"Broken authentication — weak or missing identity controls. Mitigated by hashing, rate-limiting, and secure session management."},
  {"i":3,"el":"#d45-xss","say":"Cross-site scripting — untrusted script executing in a user's browser. Mitigated by output encoding and Content Security Policy."},
  {"i":4,"el":"#d45-access","say":"Broken access control — authenticated users accessing things they should not. Mitigated by server-side checks on every request."},
  {"i":5,"el":"#d45-config","say":"Security misconfiguration — default credentials, debug mode in production, exposed stack traces. Mitigated by environment-specific configuration reviews."},
  {"i":6,"el":"#d45-csrf","say":"CSRF — a forged request sent in a user's authenticated session. Mitigated by CSRF tokens and SameSite cookies."}
]}
```

```html
<template id="d45">
<div class="dz-frame" data-design="d-45">

  <div class="d45-radial" aria-label="OWASP threat map" role="img">

    <!-- Centre -->
    <div id="d45-centre" class="d45-centre rv" style="--i:0">
      <div class="d45-centre-label">Your App</div>
    </div>

    <!-- Spokes (6, radially positioned via CSS custom properties) -->
    <div id="d45-injection" class="d45-spoke d45-s1 rv" style="--i:1" aria-label="Injection">
      <div class="d45-threat">💉 Injection</div>
      <div class="d45-mitigation">Parameterised queries</div>
    </div>

    <div id="d45-auth" class="d45-spoke d45-s2 rv" style="--i:2" aria-label="Broken authentication">
      <div class="d45-threat">🔑 Broken Auth</div>
      <div class="d45-mitigation">Hash + rate-limit</div>
    </div>

    <div id="d45-xss" class="d45-spoke d45-s3 rv" style="--i:3" aria-label="XSS">
      <div class="d45-threat">📤 XSS</div>
      <div class="d45-mitigation">Output encode + CSP</div>
    </div>

    <div id="d45-access" class="d45-spoke d45-s4 rv" style="--i:4" aria-label="Broken access control">
      <div class="d45-threat">🔓 Access Control</div>
      <div class="d45-mitigation">Server-side checks</div>
    </div>

    <div id="d45-config" class="d45-spoke d45-s5 rv" style="--i:5" aria-label="Misconfiguration">
      <div class="d45-threat">📊 Misconfig</div>
      <div class="d45-mitigation">Env config review</div>
    </div>

    <div id="d45-csrf" class="d45-spoke d45-s6 rv" style="--i:6" aria-label="CSRF">
      <div class="d45-threat">🔄 CSRF</div>
      <div class="d45-mitigation">Tokens + SameSite</div>
    </div>

  </div>

</div>
</template>

<style>
[data-design="d-45"] {
  display:flex; align-items:center; justify-content:center; padding:36px;
}
.d45-radial {
  position:relative;
  width:600px; height:500px;
}

.d45-centre {
  position:absolute;
  left:50%; top:50%; transform:translate(-50%,-50%);
  width:100px; height:100px; border-radius:50%;
  background:rgba(185,28,28,.2); border:3px solid var(--c-red);
  display:flex; align-items:center; justify-content:center;
}
.d45-centre-label { font:700 13px var(--font-ui); color:#D4D4D4; text-align:center; }

.d45-spoke {
  position:absolute;
  display:flex; flex-direction:column; align-items:center; gap:4px;
  background:rgba(255,255,255,.04);
  border:1.5px solid rgba(255,255,255,.18);
  border-radius:10px; padding:10px 14px;
  min-width:110px; text-align:center;
}
/* Radial positions (approximate, 6 spokes at 60° each) */
.d45-s1 { top:10px;  left:50%; transform:translateX(-50%); border-color:var(--c-red); }
.d45-s2 { top:60px;  right:20px; border-color:var(--c-amber); }
.d45-s3 { bottom:60px; right:20px; border-color:var(--c-purple); }
.d45-s4 { bottom:10px; left:50%; transform:translateX(-50%); border-color:var(--c-blue); }
.d45-s5 { bottom:60px; left:20px; border-color:var(--c-teal); }
.d45-s6 { top:60px;  left:20px; border-color:var(--c-green); }

.d45-threat    { font:700 12px var(--font-ui); color:var(--acc); }
.d45-mitigation{ font:11px var(--font-ui); color:#9AA0A6; }
</style>
```

---

# D-46 · CI/CD PIPELINE WITH FAILURE HALT

## Full spec

```json
{"id":"d-46","lessons":["L117","L118"],"slots":{"stage_1":{"type":"text","default":"Tests"},"stage_2":{"type":"text","default":"Lint"},"stage_3":{"type":"text","default":"Build"},"stage_4":{"type":"text","default":"Staging"},"stage_5":{"type":"text","default":"Prod 🚀"}}}
```
```json
{"beats":[
  {"i":0,"el":"#d46-stages","say":"A CI/CD pipeline runs every time code is pushed. Each stage must pass before the next begins."},
  {"i":1,"el":"#d46-commit","say":"A commit triggers the pipeline. The first stage — tests — runs automatically."},
  {"i":2,"el":"#d46-pass","say":"Each passing stage turns green and the pipeline advances."},
  {"i":3,"el":"#d46-fail","say":"If any stage fails — here, the tests — the pipeline halts. Downstream stages are blocked. The developer receives a notification."},
  {"i":4,"el":"#d46-prod","say":"Only when all stages pass does the pipeline reach production. This is the safety net that prevents broken code from shipping."}
]}
```

```html
<template id="d46">
<div class="dz-frame" data-design="d-46">

  <div id="d46-stages" class="d46-pipeline rv" style="--i:0"
       aria-label="CI/CD pipeline">

    <!-- Trigger -->
    <div id="d46-commit" class="d46-trigger rv" style="--i:1">
      <span class="d46-trigger-icon">⬆</span>
      <span>git push</span>
    </div>

    <div class="d46-arrow">→</div>

    <!-- Stage 1: Tests (fails) -->
    <div class="d46-stage d46-s-fail" role="listitem" aria-label="Tests — failed">
      <div class="d46-s-icon">✗</div>
      <div class="d46-s-name" data-slot="stage_1">Tests</div>
    </div>

    <!-- Failure indicator -->
    <div id="d46-fail" class="d46-halt rv" style="--i:3" aria-live="polite">
      <div class="d46-halt-line"></div>
      <div class="d46-halt-badge">⛔ Pipeline halts</div>
      <div class="d46-notify">📬 Developer notified</div>
    </div>

    <!-- Blocked stages -->
    <div class="d46-blocked">
      <div id="d46-pass" class="d46-stage d46-s-blocked rv" style="--i:2" aria-label="Lint — blocked">
        <div class="d46-s-icon">⬜</div><div class="d46-s-name" data-slot="stage_2">Lint</div>
      </div>
      <div class="d46-stage d46-s-blocked" aria-label="Build — blocked">
        <div class="d46-s-icon">⬜</div><div class="d46-s-name" data-slot="stage_3">Build</div>
      </div>
      <div class="d46-stage d46-s-blocked" aria-label="Staging — blocked">
        <div class="d46-s-icon">⬜</div><div class="d46-s-name" data-slot="stage_4">Staging</div>
      </div>
      <div id="d46-prod" class="d46-stage d46-s-blocked rv" style="--i:4" aria-label="Production — blocked">
        <div class="d46-s-icon">⬜</div><div class="d46-s-name" data-slot="stage_5">Prod 🚀</div>
      </div>
    </div>

  </div>

  <!-- Success path note -->
  <div class="d46-success-note">When all stages pass → 🚀 ships automatically</div>

</div>
</template>

<style>
[data-design="d-46"] {
  display:flex; flex-direction:column; align-items:center;
  gap:20px; padding:36px;
}

.d46-pipeline { display:flex; align-items:flex-start; gap:8px; flex-wrap:wrap; }
.d46-trigger {
  display:flex; flex-direction:column; align-items:center; gap:4px;
  padding:12px 16px; background:rgba(31,95,191,.1);
  border:1.5px solid var(--c-blue); border-radius:10px;
}
.d46-trigger-icon { font-size:22px; }
.d46-trigger > span:last-child { font:700 12px var(--font-mono); color:var(--c-blue); }

.d46-arrow { font:700 20px var(--font-ui); color:rgba(255,255,255,.3); margin-top:16px; }

.d46-stage {
  display:flex; flex-direction:column; align-items:center; gap:4px;
  padding:12px 16px; border-radius:10px; min-width:80px; text-align:center;
}
.d46-s-fail    { background:rgba(185,28,28,.15); border:2px solid var(--c-red); }
.d46-s-blocked { background:rgba(255,255,255,.03); border:1px dashed rgba(255,255,255,.18); opacity:.4; }

.d46-s-icon { font-size:22px; }
.d46-s-name { font:700 12px var(--font-ui); color:#D4D4D4; }

.d46-halt {
  display:flex; flex-direction:column; align-items:center; gap:6px;
  margin-top:8px;
}
.d46-halt-line { width:3px; height:20px; background:var(--c-red); }
.d46-halt-badge {
  background:rgba(185,28,28,.2); border:1.5px solid var(--c-red);
  border-radius:8px; padding:6px 14px;
  font:700 13px var(--font-ui); color:var(--c-red);
}
.d46-notify { font:12px var(--font-ui); color:#9AA0A6; }

.d46-blocked { display:flex; gap:8px; opacity:.4; margin-left:8px; }
.d46-success-note { font:12px var(--font-ui); color:var(--c-green); }
</style>
```

---

# D-47 · CONTAINER VS VM LAYERS

## Full spec + HTML

```json
{"id":"d-47","lessons":["L119"],"slots":{}}
```
```json
{"beats":[
  {"i":0,"el":"#d47-vm","say":"A virtual machine packages a full operating system — kernel, system libraries, the application. It is complete but heavy."},
  {"i":1,"el":"#d47-ctr","say":"A container shares the host OS kernel. It packages only the application and its dependencies — lighter, faster to start."},
  {"i":2,"el":"#d47-compare","say":"The difference: a VM takes minutes to start and costs gigabytes. A container starts in milliseconds and costs megabytes."}
]}
```

```html
<template id="d47">
<div class="dz-frame" data-design="d-47">

  <div class="d47-compare-row">

    <!-- VM stack -->
    <div id="d47-vm" class="d47-stack rv" style="--i:0"
         aria-label="Virtual machine layers">
      <div class="d47-stack-title">Virtual Machine</div>
      <div class="d47-layer d47-l-app">Application</div>
      <div class="d47-layer d47-l-dep">Dependencies</div>
      <div class="d47-layer d47-l-os">Guest OS ← heavy</div>
      <div class="d47-layer d47-l-hyp">Hypervisor</div>
      <div class="d47-layer d47-l-host">Host OS</div>
      <div class="d47-layer d47-l-hw">Hardware</div>
      <div class="d47-stack-badge d47-badge-red">Minutes · Gigabytes</div>
    </div>

    <!-- VS -->
    <div id="d47-compare" class="d47-vs rv" style="--i:2">VS</div>

    <!-- Container stack -->
    <div id="d47-ctr" class="d47-stack rv" style="--i:1"
         aria-label="Container layers">
      <div class="d47-stack-title">Container</div>
      <div class="d47-layer d47-l-app">Application</div>
      <div class="d47-layer d47-l-dep">Dependencies</div>
      <div class="d47-layer d47-l-runtime">Container Runtime</div>
      <div class="d47-layer d47-l-host">Shared Host OS ← lightweight</div>
      <div class="d47-layer d47-l-hw">Hardware</div>
      <div class="d47-stack-badge d47-badge-green">Milliseconds · Megabytes</div>
    </div>

  </div>

</div>
</template>

<style>
[data-design="d-47"] {
  display:flex; align-items:center; justify-content:center; padding:36px;
}
.d47-compare-row { display:flex; align-items:flex-end; gap:24px; }

.d47-stack { display:flex; flex-direction:column; gap:4px; min-width:200px; }
.d47-stack-title { font:700 14px var(--font-ui); color:var(--acc); margin-bottom:6px; text-align:center; }

.d47-layer {
  padding:10px 16px; border-radius:6px; text-align:center;
  font:13px var(--font-ui); color:#D4D4D4; border:1px solid rgba(255,255,255,.08);
  background:rgba(255,255,255,.04);
}
.d47-l-app     { background:rgba(31,95,191,.15); border-color:var(--c-blue); }
.d47-l-dep     { background:rgba(31,95,191,.08); }
.d47-l-os      { background:rgba(185,28,28,.15); border-color:var(--c-red); font-weight:700; }
.d47-l-hyp     { background:rgba(185,28,28,.08); }
.d47-l-runtime { background:rgba(21,128,61,.1); border-color:var(--c-green); }
.d47-l-host    { background:rgba(21,128,61,.06); }
.d47-l-hw      { background:rgba(255,255,255,.04); }

.d47-stack-badge {
  margin-top:8px; padding:5px 12px; border-radius:20px; text-align:center;
  font:700 12px var(--font-ui);
}
.d47-badge-red   { background:rgba(185,28,28,.15); color:var(--c-red); }
.d47-badge-green { background:rgba(21,128,61,.15); color:var(--c-green); }

.d47-vs { font:700 20px var(--font-ui); color:rgba(255,255,255,.3); padding:0 8px; margin-bottom:60px; }
</style>
```

---

# D-50 · FULL-STACK ARCHITECTURE TEMPLATE (Capstone)

## Full spec

**Purpose:** Editable architecture diagram the learner fills in for their capstone. All boxes and labels are slots.

```json
{"id":"d-50","lessons":["L101","L126","L127","L128","L129","L130"],"slots":{"frontend":{"type":"text","default":"React / Next.js"},"api":{"type":"text","default":"FastAPI (Python)"},"db":{"type":"text","default":"PostgreSQL"},"auth":{"type":"text","default":"JWT Auth"},"ext_api":{"type":"text","default":"External API"}}}
```
```json
{"beats":[
  {"i":0,"el":"#d50-diagram","say":"Every full-stack application has the same basic structure. Your capstone will follow this pattern — customised for your domain."},
  {"i":1,"el":"#d50-frontend","say":"The frontend lives in the browser. It handles UI, routing, and user interaction."},
  {"i":2,"el":"#d50-api","say":"The API layer receives requests, applies business logic, and communicates with the database and external services."},
  {"i":3,"el":"#d50-db","say":"The database persists your data between sessions and enforces relationships and constraints."},
  {"i":4,"el":"#d50-auth","say":"Authentication sits across both layers — the API validates tokens; the frontend stores and sends them."},
  {"i":5,"el":"#d50-ext","say":"Many applications integrate external APIs — payment, email, maps, AI. These are third-party services your API calls."}
]}
```

```html
<template id="d50">
<div class="dz-frame" data-design="d-50">

  <div id="d50-diagram" class="d50-arch rv" style="--i:0"
       aria-label="Full-stack architecture">

    <!-- Frontend -->
    <div id="d50-frontend" class="d50-node d50-n-fe rv" style="--i:1"
         aria-label="Frontend">
      <span class="d50-icon">🌐</span>
      <span class="d50-label" data-slot="frontend">React / Next.js</span>
      <span class="d50-sublabel">Browser</span>
    </div>

    <div class="d50-arrow d50-v">↕ HTTP · JSON</div>

    <!-- API -->
    <div id="d50-api" class="d50-node d50-n-api rv" style="--i:2"
         aria-label="API layer">
      <span class="d50-icon">🐍</span>
      <span class="d50-label" data-slot="api">FastAPI (Python)</span>
      <span class="d50-sublabel">Server · Business logic</span>
    </div>

    <!-- API connects to: DB, Auth, External -->
    <div class="d50-api-row">

      <div class="d50-arrow d50-h">↕ SQL</div>

      <!-- DB -->
      <div id="d50-db" class="d50-node d50-n-db rv" style="--i:3"
           aria-label="Database">
        <span class="d50-icon">🗄️</span>
        <span class="d50-label" data-slot="db">PostgreSQL</span>
        <span class="d50-sublabel">Persistent data</span>
      </div>

      <div class="d50-arrow d50-h">↔ JWT</div>

      <!-- Auth -->
      <div id="d50-auth" class="d50-node d50-n-auth rv" style="--i:4"
           aria-label="Auth">
        <span class="d50-icon">🔒</span>
        <span class="d50-label" data-slot="auth">JWT Auth</span>
        <span class="d50-sublabel">Identity · Sessions</span>
      </div>

      <div class="d50-arrow d50-h">↔ HTTPS</div>

      <!-- External API -->
      <div id="d50-ext" class="d50-node d50-n-ext rv" style="--i:5"
           aria-label="External API">
        <span class="d50-icon">🔌</span>
        <span class="d50-label" data-slot="ext_api">External API</span>
        <span class="d50-sublabel">3rd-party service</span>
      </div>

    </div>

  </div>

  <div class="d50-hint">Fill in your own service names — this is your capstone blueprint.</div>

</div>
</template>

<style>
[data-design="d-50"] {
  display:flex; flex-direction:column; align-items:center;
  gap:16px; padding:36px;
}
.d50-arch { display:flex; flex-direction:column; align-items:center; gap:8px; width:100%; }

.d50-node {
  display:flex; flex-direction:column; align-items:center; gap:4px;
  padding:14px 20px; border-radius:12px; min-width:160px; text-align:center;
}
.d50-n-fe   { background:rgba(31,95,191,.1); border:2px solid var(--c-blue); }
.d50-n-api  { background:rgba(21,128,61,.1); border:2px solid var(--c-green); }
.d50-n-db   { background:rgba(109,40,217,.1); border:2px solid var(--c-purple); }
.d50-n-auth { background:rgba(185,28,28,.1);  border:2px solid var(--c-red); }
.d50-n-ext  { background:rgba(15,118,110,.1); border:2px solid var(--c-teal); }

.d50-icon    { font-size:28px; }
.d50-label   { font:700 14px var(--font-ui); color:#D4D4D4; }
.d50-sublabel{ font:11px var(--font-ui); color:#9AA0A6; }

.d50-arrow { font:700 12px var(--font-ui); color:var(--acc); }
.d50-v { text-align:center; }
.d50-api-row { display:flex; align-items:center; gap:8px; flex-wrap:wrap; justify-content:center; }

.d50-hint { font:12px var(--font-ui); color:#9AA0A6; text-align:center; font-style:italic; }
</style>
```

---

# D-52 · GIT BRANCH + PR + MERGE GRAPH

## Full spec + HTML

```json
{"id":"d-52","lessons":["L112","L018"],"slots":{"branch_name":{"type":"text","default":"feature/login"},"commit_1":{"type":"text","default":"a1b2c"},"commit_2":{"type":"text","default":"d3e4f"},"pr_title":{"type":"text","default":"Add login endpoint"}}}
```
```json
{"beats":[
  {"i":0,"el":"#d52-main","say":"Main holds stable, deployable code. Every feature starts as a branch off main."},
  {"i":1,"el":"#d52-branch","say":"The feature branch diverges from main. Commits here do not affect main."},
  {"i":2,"el":"#d52-pr","say":"When the feature is ready, a pull request opens — teammates review the code and suggest changes."},
  {"i":3,"el":"#d52-merge","say":"After approval, the branch merges into main. Main now contains the feature. The branch can be deleted."}
]}
```

```html
<template id="d52">
<div class="dz-frame" data-design="d-52">

  <div class="d52-graph" aria-label="Git branch and merge graph">

    <!-- Main line -->
    <div id="d52-main" class="d52-row rv" style="--i:0">
      <span class="d52-branch-label">main</span>
      <div class="d52-commit d52-c-main">m1</div>
      <div class="d52-line d52-line-main"></div>
      <div class="d52-commit d52-c-main">m2</div>
      <!-- diverge point -->
      <div class="d52-line d52-line-main"></div>
      <!-- merge commit (beat 3) -->
      <div id="d52-merge" class="d52-commit d52-c-merge rv" style="--i:3">m3</div>
    </div>

    <!-- Branch line -->
    <div id="d52-branch" class="d52-row d52-row-feature rv" style="--i:1">
      <span class="d52-branch-label d52-bl-feature" data-slot="branch_name">feature/login</span>
      <!-- diverges after m2 -->
      <div class="d52-commit d52-c-feature" data-slot="commit_1">a1b2c</div>
      <div class="d52-line d52-line-feature"></div>
      <div class="d52-commit d52-c-feature" data-slot="commit_2">d3e4f</div>
      <!-- PR badge (beat 2) -->
      <div id="d52-pr" class="d52-pr rv" style="--i:2"
           aria-label="Pull request">
        <span class="d52-pr-icon">🔀</span>
        <span class="d52-pr-title" data-slot="pr_title">Add login endpoint</span>
        <span class="chip chip-amber" style="font-size:10px">PR open</span>
      </div>
    </div>

  </div>

  <div class="d52-legend">
    <div class="d52-legend-item"><span class="d52-c-main d52-c-sm">●</span> main — always deployable</div>
    <div class="d52-legend-item"><span class="d52-c-feature d52-c-sm">●</span> feature branch — work in progress</div>
    <div class="d52-legend-item"><span class="d52-c-merge d52-c-sm">●</span> merge commit — brings feature to main</div>
  </div>

</div>
</template>

<style>
[data-design="d-52"] {
  display:flex; flex-direction:column; align-items:flex-start;
  gap:20px; padding:36px;
}
.d52-graph { display:flex; flex-direction:column; gap:20px; width:100%; }
.d52-row   { display:flex; align-items:center; gap:8px; }
.d52-row-feature { margin-left:120px; }

.d52-branch-label { font:700 13px var(--font-mono); color:#9AA0A6; min-width:120px; }
.d52-bl-feature   { color:var(--c-amber); }

.d52-commit {
  width:40px; height:40px; border-radius:50%;
  display:flex; align-items:center; justify-content:center;
  font:700 11px var(--font-mono); color:#fff; flex-shrink:0;
}
.d52-c-main    { background:var(--c-green); }
.d52-c-feature { background:var(--c-amber); }
.d52-c-merge   { background:var(--c-purple); }
.d52-c-sm { font-size:18px; }

.d52-line { flex:1; height:3px; }
.d52-line-main    { background:var(--c-green); }
.d52-line-feature { background:var(--c-amber); }

.d52-pr {
  display:flex; align-items:center; gap:8px;
  background:rgba(242,184,75,.1); border:1.5px solid var(--c-amber);
  border-radius:10px; padding:6px 14px; margin-left:8px;
}
.d52-pr-icon  { font-size:16px; }
.d52-pr-title { font:700 12px var(--font-ui); color:var(--acc); }

.d52-legend { display:flex; flex-direction:column; gap:4px; }
.d52-legend-item { display:flex; align-items:center; gap:8px; font:12px var(--font-ui); color:#9AA0A6; }
</style>
```

---

## REMAINING DESIGNS (D-28, D-29, D-30, D-33–D-36, D-48, D-49) — compact specs

### D-28 · AUTH FLOW SEQUENCE (L071, L072, L073, L094)
Six-panel horizontal comic: ① Login form with masked password ② POST arrow to server with 🔒 bcrypt chip ③ JWT three-segment card (header blue/payload purple/sig green) ④ localStorage drawer receives token ⑤ Request with `Authorization: Bearer …` header chip ⑥ 200 ✓ or 401 → login redirect. Each panel is a `.d28-panel` with its own beat index; filled from slots `{url, username_placeholder, success_status}`.

### D-29 · DOCKER BUILD + RUN + PORT (L117–L120, L128)
Frame 1 (build log): dark terminal, `Step N/5` headers in amber, `Using cache` chips in green, `RUN npm ci` in white. Frame 2 (topology): host box containing container box with port bridge arrow `:8080 → :80`, browser hitting localhost:8080 ✓. Slots: `{dockerfile_lines, port_host, port_container}`.

### D-30 · MERGE CONFLICT RESOLUTION (L018, L112, L128)
Three frames: ① two commit chains converging, red ✗ collision spark ② file showing conflict markers — `<<<<<<< HEAD` (your version, blue box), `=======`, `>>>>>>> feature` (their version, green box) ③ resolved: one clean version, merged commit circle. Slots: `{your_version, their_version, resolved_version}`.

### D-33 · JOIN VENN + TABLE MERGE (L065)
Two overlapping circles (users, orders); INNER JOIN = overlap highlighted. Below: two mini tables merge into one wider result table — user columns tinted blue, order columns tinted purple. Slots: `{table_a, table_b, join_condition}`.

### D-34 · HASHING ONE-WAY MACHINE (L071)
`"MyPassword123"` → 🔧 bcrypt gear (spinning on animation) → hash string; reverse arrow hard-blocked with 🚫 barrier. Login verification path: re-hash → compare chip → ✓ match. Caption: "The database stores only the hash — never the plaintext." Slots: `{password_example, hash_preview}`.

### D-35 · RBAC PERMISSION MATRIX (L073)
3×4 grid: rows = Admin/Editor/Viewer, columns = Read/Write/Delete/Admin. ✓ green / ✗ red in each cell. Animation on beat 3: an Editor role tries delete — ✗ pops; tries read — ✓. Slots: `{roles, actions}` (arrays).

### D-36 · INDEX VS TABLE SCAN (L076)
Left panel: a pointer walking 1000 row-blocks sequentially (slow, red counter `1000 reads`). Right panel: sorted index tree, pointer jumps directly (`~10 reads`). Speed comparison chips. Animation: left pointer animates slowly, right jumps instantly. Slots: `{table_name, index_col}`.

### D-48 · DOCKER LAYER CACHE (L119)
5 stacked layers: `FROM → COPY package.json → RUN npm ci → COPY . . → RUN npm build`. On beat 3, layers 1–3 turn green `CACHED`, layers 4–5 rebuild amber. Caption: "Order layers least-often-changed first." Slots: `{layer_1..5}`.

### D-49 · OBSERVABILITY THREE SIGNALS (L111, L120)
Three horizontal panels stacked: ① Logs panel (red error line in dark terminal) ② Metrics panel (line chart with a spike at beat 3) ③ Traces panel (waterfall bars showing slow DB query). Alert arrow: spike in metrics → logs → trace highlights the offending query. Slots: `{log_message, metric_name, trace_name}`.
