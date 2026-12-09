# PART 4 — DOM, EVENTS & GIT
## D-10 to D-14, D-19: DOM tree, querySelector, events, Git zones/chain, split live render
*Lessons: L016–L019 + all CL01 coding lessons*

---

# D-10 · DOM TREE ↔ HTML SOURCE SYNC

## Teaching purpose
The DOM is the most abstract CL01 concept. Making it physical — a tree you can read alongside the source that produced it — turns abstraction into something learners can point at.

## Learner × Teacher matrix

| | VISUAL | AUDITORY | KINESTHETIC | READING |
|---|---|---|---|---|
| **GUIDE** | Reveal tree node-by-node, left panel staying in view. "Here is the source. Here is the same thing as a node — a box in the tree. The arrow connects them." | "The browser reads your HTML line by line and builds this tree in memory. JavaScript reads and changes the tree — not the original file." | Type additional HTML into the left panel, watch a new node appear in the tree (kinesthetic beat). | Every node box and source tag labelled with its type (Element, TextNode, etc.). |
| **MAPPER** | "This tree is what DevTools Elements panel shows (D-20). The source is what VS Code shows. Same document, three views." | "HTML, DOM, DevTools — three windows on one house." | Open DevTools, select the h1 node, verify it matches beat 4. | Full diagram with 6 node types labelled. |
| **CHALLENGER** | Show tree only. "Write the HTML that produced this tree." | "I'll describe the tree. You draw it, then write the HTML." | "Delete the `<p>` from your HTML. What happens to the tree?" | Show HTML only. "Draw the DOM tree from this source." |
| **COACH** | Show, quiz: "how many child nodes does body have?" | Rapid drill: "is `<title>` in the DOM tree the user sees? Can JavaScript change it?" | Build a 5-node DOM from scratch, verify in DevTools. | Reference: DOM node types and when you encounter each. |
| **STORYTELLER** | "HTML is a recipe. The DOM is the actual meal the browser cooked from it." | "You write instructions. The browser executes them and builds a living structure." | — | Annotated recipe-to-meal metaphor. |

## Slots
```json
{
  "id":"d-10","lessons":["L016","L031","L032"],
  "slots":{
    "html_lines":{"type":"lines","default":["<!DOCTYPE html>","<html>","  <body>","    <h1>Hello</h1>","    <p id=\"status\">Loading…</p>","    <button>Click me</button>","  </body>","</html>"]},
    "mutation_id":{"type":"text","default":"status"},
    "mutation_value":{"type":"text","default":"Loaded ✓"}
  }
}
```

## Beats
```json
{"beats":[
  {"i":0,"el":"#d10-source","say":"Here is a simple HTML file. The browser parses it line by line."},
  {"i":1,"el":"#d10-tree","say":"The result is the DOM — a tree of nodes. Each HTML element becomes one node connected to its parent."},
  {"i":2,"el":"#d10-links","say":"Every node in the tree corresponds to exactly one tag in the source. The sync lines show those pairs."},
  {"i":3,"el":"#d10-p-node","say":"This paragraph node has an id attribute — status. That is how JavaScript will find it."},
  {"i":4,"el":"#d10-mutation","say":"JavaScript changes the tree at runtime. Here, the text content of the status node updates — without reloading the page."}
]}
```

## HTML fragment
```html
<template id="d10">
<div class="dz-frame" data-design="d-10">

  <!-- LEFT: source code -->
  <div id="d10-source" class="d10-panel rv" style="--i:0"
       aria-label="HTML source code">
    <div class="d10-panel-title">📄 HTML source</div>
    <div class="d10-code">
      <div class="d10-line"><span class="syn-cm">&lt;!DOCTYPE html&gt;</span></div>
      <div class="d10-line" id="d10-src-html"><span class="syn-kw">&lt;html&gt;</span></div>
      <div class="d10-line d10-indent"><span class="syn-kw">&lt;body&gt;</span></div>
      <div class="d10-line d10-indent2" id="d10-src-h1"><span class="syn-kw">&lt;h1&gt;</span><span class="syn-str">Hello</span><span class="syn-kw">&lt;/h1&gt;</span></div>
      <div class="d10-line d10-indent2" id="d10-src-p"><span class="syn-kw">&lt;p id=</span><span class="syn-str">"status"</span><span class="syn-kw">&gt;</span><span class="d10-p-text">Loading…</span><span class="syn-kw">&lt;/p&gt;</span></div>
      <div class="d10-line d10-indent2" id="d10-src-btn"><span class="syn-kw">&lt;button&gt;</span><span class="syn-str">Click me</span><span class="syn-kw">&lt;/button&gt;</span></div>
      <div class="d10-line d10-indent"><span class="syn-kw">&lt;/body&gt;</span></div>
      <div class="d10-line"><span class="syn-kw">&lt;/html&gt;</span></div>
    </div>
  </div>

  <!-- SYNC LINES SVG (beat 2) -->
  <svg id="d10-links" class="d10-links rv" style="--i:2"
       viewBox="0 0 60 300" aria-hidden="true">
    <path class="d10-link" d="M2 60 Q30 70 58 80"/>
    <path class="d10-link" d="M2 110 Q30 120 58 130"/>
    <path class="d10-link d10-link-p" d="M2 145 Q30 155 58 165"/>
    <path class="d10-link" d="M2 180 Q30 190 58 200"/>
  </svg>

  <!-- RIGHT: DOM tree -->
  <div id="d10-tree" class="d10-panel rv" style="--i:1"
       aria-label="DOM node tree">
    <div class="d10-panel-title">🌳 DOM tree (in memory)</div>
    <div class="d10-tree-diagram">
      <!-- document root -->
      <div class="d10-node d10-root">document</div>
      <div class="d10-connector"></div>
      <div class="d10-node d10-html-node">html</div>
      <!-- body branch -->
      <div class="d10-branch">
        <div class="d10-node d10-body-node">body</div>
        <div class="d10-children">
          <div class="d10-child-wrap">
            <div class="d10-vline"></div>
            <div class="d10-node d10-h1-node">h1</div>
          </div>
          <div class="d10-child-wrap">
            <div class="d10-vline"></div>
            <div class="d10-node d10-p-node" id="d10-p-node">
              p#status
              <!-- mutation badge (beat 4) -->
              <span id="d10-mutation" class="d10-mutation rv" style="--i:4"
                    aria-label="textContent updated">
                .textContent = "Loaded ✓"
              </span>
            </div>
          </div>
          <div class="d10-child-wrap">
            <div class="d10-vline"></div>
            <div class="d10-node d10-btn-node">button</div>
          </div>
        </div>
      </div>
    </div>
  </div>

</div>
</template>

<style>
[data-design="d-10"] {
  display: flex;
  align-items: flex-start;
  justify-content: center;
  gap: 0;
  padding: 36px;
}
.d10-panel {
  flex: 1;
  background: rgba(255,255,255,.04);
  border: 1px solid rgba(255,255,255,.1);
  border-radius: 12px;
  padding: 18px;
  min-height: 340px;
}
.d10-panel-title {
  font: 700 12px var(--font-ui);
  color: var(--acc);
  margin-bottom: 12px;
  text-transform: uppercase;
}

/* Source code */
.d10-code { font: 13px var(--font-mono); display: flex; flex-direction: column; gap: 2px; }
.d10-line { padding: 2px 0; }
.d10-indent  { padding-left: 18px; }
.d10-indent2 { padding-left: 36px; }
.syn-kw  { color: var(--syn-kw); }
.syn-str { color: var(--syn-str); }
.syn-cm  { color: var(--syn-cm); }

/* Mutation highlight on source */
#d10-src-p.d10-mutated { background: rgba(242,184,75,.15);
                          border-radius: 4px; padding: 2px; }

/* Sync lines */
.d10-links { width: 60px; flex-shrink: 0; margin-top: 60px; }
.d10-link  { stroke: var(--acc); stroke-width: 1.5; fill: none;
             stroke-dasharray: 4 4; opacity: .6; }
.d10-link-p { stroke: var(--c-amber); opacity: 1; }

/* Tree */
.d10-tree-diagram { display: flex; flex-direction: column; align-items: center; gap: 2px; }
.d10-connector   { width: 2px; height: 16px; background: rgba(255,255,255,.2); }
.d10-node {
  padding: 6px 14px;
  border-radius: 8px;
  font: 700 13px var(--font-mono);
  color: #D4D4D4;
  border: 1.5px solid;
  position: relative;
}
.d10-root      { border-color: rgba(255,255,255,.2); background: rgba(255,255,255,.04); }
.d10-html-node { border-color: var(--c-purple); background: rgba(109,40,217,.08); }
.d10-body-node { border-color: var(--c-blue);   background: rgba(31,95,191,.08); }
.d10-h1-node   { border-color: var(--c-green);  background: rgba(21,128,61,.08); }
.d10-p-node    { border-color: var(--c-amber);  background: rgba(242,184,75,.08); }
.d10-btn-node  { border-color: var(--c-teal);   background: rgba(15,118,110,.08); }

.d10-branch { display: flex; flex-direction: column; align-items: center; gap: 2px; }
.d10-children { display: flex; flex-direction: column; gap: 4px;
                border-left: 2px solid rgba(255,255,255,.12); padding-left: 14px; margin-left: 14px; }
.d10-child-wrap { display: flex; align-items: center; gap: 8px; }
.d10-vline { width: 12px; height: 2px; background: rgba(255,255,255,.12); }

/* Mutation badge */
.d10-mutation {
  position: absolute;
  left: 100%; top: 50%; transform: translateY(-50%);
  margin-left: 10px;
  background: rgba(242,184,75,.18);
  border: 1.5px solid var(--c-amber);
  border-radius: 20px;
  padding: 3px 10px;
  font: 600 11px var(--font-mono);
  color: var(--acc);
  white-space: nowrap;
}
</style>
```

---

# D-13 · GIT THREE ZONES WITH COMMANDS AND FILE TRANSIT

## Teaching purpose
Most Git confusion comes from not knowing which zone a file is in. Making the zones physical — with a file block that moves — removes the abstraction.

## Learner × Teacher matrix

| | VISUAL | AUDITORY | KINESTHETIC | READING |
|---|---|---|---|---|
| **GUIDE** | "Three zones. Files start in the working tree — your edits. Git add moves selected changes to staging. Git commit records staging as a permanent snapshot." | "Edit, then add, then commit — three steps, three zones." | Make a real edit, run `git add`, run `git commit`, watch the file block move in the diagram. | Every arrow labelled with the command; every zone labelled with its purpose; status output chip updates after each move. |
| **MAPPER** | "Every Git workflow — no matter how complex — reduces to these three zones. Branches are just parallel copies of the repository zone." | "git add is not git commit. Many beginners skip the staging zone — here you can see why it exists." | Do it backwards: `git reset HEAD file` moves the block back to the working tree. | Reference: command → zone movement table. |
| **CHALLENGER** | Show zones without commands on arrows. "Name the commands." | "Without the diagram — describe what happens between `git add` and `git commit`." | Make 3 file edits, add only 2, commit — verify in `git log` and `git status`. | Show git status output; identify which zone each listed file is in. |
| **COACH** | Show, quiz 5 scenarios: "you edited index.html but haven't added it — which zone?" | Rapid drill: 5 scenarios, zone identification from memory. | Timed drill: initialise repo, make 3 commits with meaningful messages in 5 minutes. | Cheat sheet: 7 git commands and their zone effects. |
| **STORYTELLER** | "Think of a building site. Working tree is construction in progress. Staging is the inspection list. The repository is the official blueprint archive." | Full construction analogy narrated. | "You are the site inspector — only add files you've checked to staging." | Construction metaphor annotated. |

## Slots
```json
{
  "id":"d-13","lessons":["L018","L112"],
  "slots":{
    "file_1":{"type":"text","default":"index.html"},
    "file_2":{"type":"text","default":"style.css"},
    "commit_msg":{"type":"text","default":"Build initial portfolio structure"}
  }
}
```

## Beats
```json
{"beats":[
  {"i":0,"el":"#d13-zones","say":"Git tracks files through three zones. You start in the working tree — your files as they exist on disk."},
  {"i":1,"el":"#d13-add","say":"git add moves selected changes to the staging area. Only staged changes go into the next commit."},
  {"i":2,"el":"#d13-commit","say":"git commit takes a snapshot of the staging area and saves it permanently in the repository."},
  {"i":3,"el":"#d13-status","say":"git status shows you which zone each changed file is in — always check it before committing."},
  {"i":4,"el":"#d13-return","say":"If you stage a file by mistake, git reset brings it back to the working tree. The commit is never changed."}
]}
```

## HTML fragment
```html
<template id="d13">
<div class="dz-frame" data-design="d-13">

  <!-- Three zones -->
  <div id="d13-zones" class="d13-zones rv" style="--i:0">

    <!-- Zone 1: Working Tree -->
    <div class="d13-zone d13-wt">
      <div class="d13-zone-title">Working Tree</div>
      <div class="d13-zone-icon">📁</div>
      <div class="d13-zone-desc">Your files on disk — edited, unsaved to Git</div>
      <div class="d13-file-block" id="d13-file-wt">
        <span>📄</span><span data-slot="file_1">index.html</span>
      </div>
    </div>

    <!-- Arrow 1: git add -->
    <div class="d13-arrow-group" id="d13-add">
      <div class="d13-cmd rv" style="--i:1">
        <code>git add</code>
        <div class="d13-arrow">→</div>
      </div>
      <div class="d13-cmd-back rv" style="--i:4">
        <div class="d13-arrow" style="color:var(--c-red)">←</div>
        <code style="color:var(--c-red)">git reset</code>
      </div>
    </div>

    <!-- Zone 2: Staging -->
    <div class="d13-zone d13-staging">
      <div class="d13-zone-title">Staging Area</div>
      <div class="d13-zone-icon">📦</div>
      <div class="d13-zone-desc">Changes selected for the next commit</div>
      <div class="d13-file-block d13-staged rv" style="--i:1" id="d13-file-stage">
        <span>📄</span><span data-slot="file_1">index.html</span>
        <span class="chip chip-amber" style="font-size:10px">staged</span>
      </div>
    </div>

    <!-- Arrow 2: git commit -->
    <div class="d13-arrow-group" id="d13-commit">
      <div class="d13-cmd rv" style="--i:2">
        <code>git commit</code>
        <div class="d13-arrow">→</div>
      </div>
    </div>

    <!-- Zone 3: Repository -->
    <div class="d13-zone d13-repo">
      <div class="d13-zone-title">Repository (.git)</div>
      <div class="d13-zone-icon">🗄️</div>
      <div class="d13-zone-desc">Permanent snapshots — your history</div>
      <div class="d13-commit-chip rv" style="--i:2" id="d13-commit-chip">
        <span class="mono" style="font-size:11px">a1b2c3</span>
        <span style="font-size:11px" data-slot="commit_msg">Build initial portfolio</span>
      </div>
    </div>

  </div>

  <!-- git status output (beat 3) -->
  <div id="d13-status" class="d13-status rv" style="--i:3">
    <div class="d13-status-title">$ git status</div>
    <div class="d13-status-line d13-s-green">Changes to be committed (staged):</div>
    <div class="d13-status-line d13-s-green d13-indent">modified: <span data-slot="file_1">index.html</span></div>
    <div class="d13-status-line d13-s-red">Changes not staged:</div>
    <div class="d13-status-line d13-s-red d13-indent">modified: <span data-slot="file_2">style.css</span></div>
  </div>

  <!-- Return arrows label (beat 4) -->
  <div id="d13-return" class="d13-hint rv" style="--i:4">
    <code>git reset</code> moves a staged file back to the working tree. The commit history is never changed.
  </div>

</div>
</template>

<style>
[data-design="d-13"] {
  display: flex;
  flex-direction: column;
  align-items: center;
  gap: 20px;
  padding: 36px;
}

.d13-zones {
  display: flex;
  align-items: center;
  gap: 0;
  width: 100%;
}

.d13-zone {
  flex: 1;
  background: rgba(255,255,255,.04);
  border-radius: 12px;
  padding: 18px;
  display: flex; flex-direction: column; align-items: center; gap: 8px;
  min-height: 170px;
  text-align: center;
}
.d13-wt      { border: 1.5px solid var(--c-blue); }
.d13-staging { border: 1.5px solid var(--c-amber); }
.d13-repo    { border: 1.5px solid var(--c-green); }

.d13-zone-title { font: 700 13px var(--font-ui); color: var(--acc); }
.d13-zone-icon  { font-size: 28px; }
.d13-zone-desc  { font: 11px var(--font-ui); color: #9AA0A6; }

.d13-file-block {
  display: flex; align-items: center; gap: 6px;
  background: rgba(255,255,255,.08);
  border-radius: 8px;
  padding: 5px 10px;
  font: 13px var(--font-mono); color: #D4D4D4;
  margin-top: 4px;
}

.d13-commit-chip {
  display: flex; flex-direction: column; align-items: center; gap: 2px;
  background: rgba(21,128,61,.15);
  border: 1.5px solid var(--c-green);
  border-radius: 8px;
  padding: 6px 12px;
  margin-top: 4px;
}

/* Arrow groups between zones */
.d13-arrow-group {
  display: flex; flex-direction: column; align-items: center; gap: 6px;
  width: 80px; flex-shrink: 0;
}
.d13-cmd { display: flex; flex-direction: column; align-items: center; gap: 2px; }
.d13-cmd code { font: 11px var(--font-mono); color: var(--c-green); }
.d13-cmd-back code { font: 11px var(--font-mono); }
.d13-arrow { font: 700 22px var(--font-ui); color: var(--c-green); }

/* Status output */
.d13-status {
  background: rgba(0,0,0,.35);
  border-radius: 8px;
  padding: 12px 18px;
  width: 100%;
}
.d13-status-title { font: 700 13px var(--font-mono); color: var(--acc); margin-bottom: 6px; }
.d13-status-line  { font: 12px var(--font-mono); }
.d13-s-green { color: var(--c-green); }
.d13-s-red   { color: var(--c-red); }
.d13-indent  { padding-left: 20px; }

.d13-hint {
  font: 12px var(--font-ui); color: #9AA0A6;
  text-align: center;
  max-width: 700px;
}
.d13-hint code { font-family: var(--font-mono); color: var(--acc); }
</style>
```

---

# D-19 · SPLIT LIVE CODE → LIVE RENDER (THE FLAGSHIP)

## Teaching purpose
The core magic of web development made visible. As code is typed, the rendered result updates. Save flashes the browser. This design unblocks every CL01 coding lesson.

## Learner × Teacher matrix

| | VISUAL | AUDITORY | KINESTHETIC | READING |
|---|---|---|---|---|
| **GUIDE** | "Watch the right side. Every time we complete a tag, the browser responds." (slow beat pace, one line = one sentence) | "I'll narrate every line before it types." | Pause after beat 3: "open YOUR VS Code, type this same line — pause video, type, resume to compare." | Each line pauses for 2 seconds before the next — reading learners absorb at the editor's speed. |
| **MAPPER** | "This is the edit–save–test loop every developer repeats hundreds of times per day." | "HTML, browser, HTML, browser — this loop is what web development feels like." | Build along on every beat. Mandatory code-along. | Full annotation: each line + its effect + why it matters. |
| **CHALLENGER** | Show empty editor and browser. "Type the five lines from memory — no looking at the notes." | "Before I type — describe what each line will produce in the browser." | 5-line challenge: build the structure from memory, then compare to the reference. | Show browser side only. "Write the HTML that produced this." |
| **COACH** | Each line = quiz. "What does this line do? Why do we need this one? What breaks if we remove it?" | Quiz after each line: "what does `<!DOCTYPE html>` tell the browser?" | Timed: recreate the full skeleton from scratch in 90 seconds. | Reference card: 8-line skeleton, every line annotated. |
| **STORYTELLER** | "It is like writing a letter and reading it aloud at the same time." | "You write an instruction — the browser executes it immediately. That is the feedback loop that makes learning fast." | — | Annotated letter-writing metaphor. |

## Slots
```json
{
  "id":"d-19","lessons":["L002","L003","L004","L005","L006","L007","L008","L009","L011","L012","L013","L014","L015","L016","L017"],
  "slots":{
    "filename":    {"type":"text","default":"index.html"},
    "code_lines":  {"type":"lines","default":["<!DOCTYPE html>","<html>","  <head>","    <title>My Page</title>","  </head>","  <body>","    <h1>Hello World!</h1>","  </body>","</html>"]},
    "render_title":{"type":"text","default":"My Page"},
    "render_h1":   {"type":"text","default":"Hello World!"}
  }
}
```

## Beats
```json
{"beats":[
  {"i":0,"el":"#d19-editor","say":"Open VS Code and create a new file. The editor is blank — ready for your first HTML."},
  {"i":1,"el":"#d19-line-1","say":"The DOCTYPE declaration tells the browser this is an HTML5 document. Every HTML file starts with this exact line."},
  {"i":2,"el":"#d19-line-2","say":"The html element wraps everything — it is the root of the document."},
  {"i":3,"el":"#d19-head-block","say":"The head section holds metadata — the title that appears in the browser tab."},
  {"i":4,"el":"#d19-title-effect","say":"Watch the browser tab — it already shows the title text, even though no visible content exists yet."},
  {"i":5,"el":"#d19-body-block","say":"The body section is where visible content goes."},
  {"i":6,"el":"#d19-h1-line","say":"The h1 heading appears in the browser immediately."},
  {"i":7,"el":"#d19-save-flash","say":"Save the file. The browser flashes and refreshes. Everything visible comes from the body section."}
]}
```

## HTML fragment
```html
<template id="d19">
<div class="dz-frame" data-design="d-19">

  <!-- LEFT: VS Code editor panel (45%) -->
  <div id="d19-editor" class="d19-editor-panel rv" style="--i:0"
       aria-label="VS Code editor">

    <!-- Title bar -->
    <div class="d19-title-bar">
      <span class="d19-traffic-lights">
        <span class="d19-tl d19-tl-r"></span>
        <span class="d19-tl d19-tl-y"></span>
        <span class="d19-tl d19-tl-g"></span>
      </span>
      <span class="d19-filename" data-slot="filename">index.html</span>
      <span class="d19-dirty" id="d19-dirty">●</span>
    </div>

    <!-- Menu bar -->
    <div class="d19-menu-bar">
      <span>File</span><span>Edit</span><span>View</span><span>Terminal</span>
    </div>

    <!-- Code area -->
    <div class="d19-code-area" id="d19-code" aria-label="Code content">
      <div class="d19-gutter">
        <span>1</span><span>2</span><span>3</span>
        <span>4</span><span>5</span><span>6</span>
        <span>7</span><span>8</span><span>9</span>
      </div>
      <div class="d19-lines">
        <div class="d19-cl rv" style="--i:1" id="d19-line-1"><span class="syn-cm">&lt;!DOCTYPE html&gt;</span></div>
        <div class="d19-cl rv" style="--i:2" id="d19-line-2"><span class="syn-kw">&lt;html&gt;</span></div>
        <div id="d19-head-block">
          <div class="d19-cl d19-ind rv" style="--i:3"><span class="syn-kw">&lt;head&gt;</span></div>
          <div class="d19-cl d19-ind2 rv" style="--i:3">
            <span class="syn-kw">&lt;title&gt;</span><span class="syn-str" data-slot="render_title">My Page</span><span class="syn-kw">&lt;/title&gt;</span>
          </div>
          <div class="d19-cl d19-ind rv" style="--i:3"><span class="syn-kw">&lt;/head&gt;</span></div>
        </div>
        <div id="d19-body-block">
          <div class="d19-cl d19-ind rv" style="--i:5"><span class="syn-kw">&lt;body&gt;</span></div>
          <div class="d19-cl d19-ind2 rv" id="d19-h1-line" style="--i:6">
            <span class="syn-kw">&lt;h1&gt;</span><span class="syn-str" data-slot="render_h1">Hello World!</span><span class="syn-kw">&lt;/h1&gt;</span>
          </div>
          <div class="d19-cl d19-ind rv" style="--i:6"><span class="syn-kw">&lt;/body&gt;</span></div>
        </div>
        <div class="d19-cl rv" style="--i:6"><span class="syn-kw">&lt;/html&gt;</span></div>
      </div>
    </div>

    <!-- Status bar -->
    <div class="d19-status-bar">
      <span>Ln 9, Col 7</span>
      <span>UTF-8</span>
      <span class="syn-kw">HTML</span>
    </div>

  </div>

  <!-- SYNC PULSE (beats 1-7, one pulse per line) -->
  <div class="d19-sync-line" id="d19-sync" aria-hidden="true">
    <div class="d19-pulse"></div>
  </div>

  <!-- RIGHT: Browser window (55%) -->
  <div class="d19-browser-panel" aria-label="Browser preview">
    <div class="d19-browser-chrome">
      <div class="d19-traffic-lights">
        <span class="d19-tl d19-tl-r"></span>
        <span class="d19-tl d19-tl-y"></span>
        <span class="d19-tl d19-tl-g"></span>
      </div>
      <div class="d19-addr">
        <span class="d19-lock">🔒</span>
        file:///Users/alex/codelaunch-site/<span data-slot="filename">index.html</span>
      </div>
    </div>

    <!-- Tab title (beat 3-4) -->
    <div class="d19-tab-strip rv" style="--i:3" id="d19-tab">
      <div class="d19-tab">
        <span data-slot="render_title">My Page</span>
        <span class="d19-tab-x">✕</span>
      </div>
    </div>
    <div id="d19-title-effect" class="d19-title-effect-label rv" style="--i:4" aria-label="Tab title annotation">
      <span class="chip chip-amber" style="font-size:11px">Tab title set by &lt;title&gt;</span>
    </div>

    <!-- Page content -->
    <div class="d19-page">
      <div id="d19-save-flash" class="d19-reload-flash rv" style="--i:7"
           aria-label="Page saves and reloads">
        <div class="chip chip-amber" style="margin-bottom:8px;font-size:11px">💾 Saved → browser refreshes</div>
      </div>
      <h1 class="d19-rendered-h1 rv" style="--i:6" id="d19-rendered-h1"
          data-slot="render_h1">Hello World!</h1>
      <p class="d19-hint-text rv" style="--i:7">Visible content comes from the body.</p>
    </div>
  </div>

</div>
</template>

<style>
[data-design="d-19"] {
  display: flex;
  align-items: stretch;
  gap: 0;
  padding: 24px;
  height: 640px;
}

/* Editor */
.d19-editor-panel {
  flex: 0 0 45%;
  background: var(--ed-bg);
  border-radius: 10px 0 0 10px;
  overflow: hidden;
  display: flex; flex-direction: column;
}
.d19-title-bar {
  height: 36px;
  background: var(--ed-bar);
  display: flex; align-items: center; gap: 8px; padding: 0 12px;
}
.d19-traffic-lights { display:flex; gap:5px; }
.d19-tl { width:12px; height:12px; border-radius:50%; }
.d19-tl-r{background:#FF5F57;} .d19-tl-y{background:#FFBD2E;} .d19-tl-g{background:#28C840;}
.d19-filename { font: 13px var(--font-mono); color: #D4D4D4; flex:1; text-align:center; }
.d19-dirty { font: 700 14px var(--font-ui); color: var(--c-amber); }

.d19-menu-bar {
  height: 28px;
  background: #2D2D2D;
  display: flex; align-items: center; gap: 20px; padding: 0 14px;
  font: 13px var(--font-ui); color: #CCCCCC;
}

.d19-code-area {
  flex: 1;
  display: flex;
  overflow: hidden;
  font: 15px var(--font-mono);
}
.d19-gutter {
  width: 42px; padding: 12px 8px;
  background: var(--ed-bg);
  display: flex; flex-direction: column; gap: 2px;
  font: 13px var(--font-mono); color: var(--syn-cm);
  text-align: right;
  line-height: 24px;
  flex-shrink: 0;
}
.d19-lines {
  flex: 1; padding: 12px 10px;
  display: flex; flex-direction: column; gap: 2px;
}
.d19-cl  { line-height: 24px; }
.d19-ind { padding-left: 18px; }
.d19-ind2{ padding-left: 36px; }

.d19-status-bar {
  height: 28px;
  background: var(--ed-tab);
  display: flex; align-items: center; gap: 20px; padding: 0 12px;
  font: 11px var(--font-mono); color: #fff;
}

/* Sync pulse line */
.d19-sync-line {
  width: 3px; background: rgba(255,255,255,.08);
  flex-shrink: 0;
  display: flex; align-items: center; justify-content: center;
}
.d19-pulse {
  width: 14px; height: 14px; border-radius: 50%;
  background: var(--acc);
  animation: d19-pulse 2s ease-in-out infinite;
  opacity: 0;
}
@keyframes d19-pulse {
  0%,100%{opacity:0;transform:scale(.8)}
  50%{opacity:1;transform:scale(1.2)}
}

/* Browser */
.d19-browser-panel {
  flex: 0 0 55%;
  background: #fff;
  border-radius: 0 10px 10px 0;
  display: flex; flex-direction: column;
  overflow: hidden;
}
.d19-browser-chrome {
  height: 46px;
  background: #E8EAED;
  display: flex; align-items: center; gap: 10px; padding: 0 12px;
}
.d19-addr {
  flex: 1;
  background: #fff; border-radius: 20px;
  height: 28px;
  display: flex; align-items: center; padding: 0 12px;
  font: 12px var(--font-mono); color: #5f6368; gap: 6px;
}
.d19-lock { font-size: 12px; }

.d19-tab-strip {
  height: 36px; background: #DADCE0;
  display: flex; align-items: flex-end; padding: 0 8px;
}
.d19-tab {
  display: flex; align-items: center; gap: 8px;
  background: #fff;
  border-radius: 8px 8px 0 0;
  padding: 6px 14px;
  font: 13px var(--font-ui); color: #202124;
}
.d19-tab-x { color: #9AA0A6; font-size: 11px; }

.d19-title-effect-label {
  padding: 4px 10px;
  background: rgba(242,184,75,.12);
}

.d19-page {
  flex: 1;
  padding: 20px 24px;
  display: flex; flex-direction: column; gap: 8px;
  overflow: hidden;
}
.d19-rendered-h1 {
  font: 700 32px 'Times New Roman', serif;
  color: #1B2430;
  margin: 0;
}
.d19-hint-text { font: 13px var(--font-ui); color: #9AA0A6; }

.d19-reload-flash {
  animation: d19-flash .4s ease;
}
@keyframes d19-flash {
  0%,100%{background:transparent}
  50%{background:rgba(242,184,75,.18)}
}
</style>
```
