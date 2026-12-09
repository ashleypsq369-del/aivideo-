# PART 2 — WEB FOUNDATIONS I
## D-01 to D-06: HTTP, DNS, HTML skeleton, tag anatomy, folder+terminal, file paths
*Lessons: L001–L008 | CL01 Weeks 1–2*

---

# D-01 · HTTP REQUEST-RESPONSE STAGE

## Teaching purpose
Show the browser→network→server→render cycle as the first mental model of the curriculum. Every HTTP lesson reuses this design with different slot values.

## Learner × Teacher matrix

| | VISUAL | AUDITORY | KINESTHETIC | READING |
|---|---|---|---|---|
| **GUIDE** | Show all 4 beats slowly, one sentence each. "We type the address… we see the request… the server works… and here comes the response." | Narrate each beat before it fires. Pause 2s after each arrow. | Auto-pause after beat 2: "predict — what exactly comes back?" before resuming. | Add URL, method, status text labels before playing. |
| **MAPPER** | Play once complete, then show D-31 (render pipeline) as the same map deeper. | "Think of every network lesson — DNS, fetch, auth — as this same loop, different players." | Predict the status code before beat 3. | Label every component and protocol before the first arrow. |
| **CHALLENGER** | Show beats 1–2 only. Freeze. "What comes back?" Reveal only on answer. | "I'll describe beats 1 and 2. You tell me beat 3 and 4." | Long pause at beat 2 — learner writes prediction then watches. | Show labels *after* the animation so reading learners must decode first. |
| **COACH** | Play complete, then immediate quiz: "which packet was the request? What is the status code?" | Narrate, then verbal quiz: "say back to me — what does 200 mean?" | Quiz: "run the cycle yourself in DevTools (D-20) — match what you saw." | Show table: `request vs response` — 4-row comparison. |
| **STORYTELLER** | "A restaurant. You call ahead." — then each beat maps to customer/waiter/kitchen/delivery. | Full story narration: "you're the customer, the network is the waiter, the server is the kitchen…" | "Act it out: you are the browser, I am the server. Send me a request." | Annotated narrative script beside the diagram. |

## Slot definitions
```json
{
  "id": "d-01",
  "type": "STAGE",
  "lessons": ["L001","L034","L036","L054","L061","L020"],
  "slots": {
    "url":     {"type":"text", "default":"codelaunch.dev"},
    "method":  {"type":"text", "default":"GET"},
    "path":    {"type":"text", "default":"/index.html"},
    "status":  {"type":"text", "default":"200 OK · HTML"},
    "render_content": {"type":"text", "default":"Hello World"}
  }
}
```

## Beat definitions
```json
{
  "beats": [
    {"i":0, "el":"#d01-url",    "say":"Every time you type a web address and press Enter, your browser prepares a request.", "pause":false},
    {"i":1, "el":"#d01-req",    "say":"It sends that request across the internet — a GET, asking for a specific file.", "pause":false},
    {"i":2, "el":"#d01-server", "say":"The server receives the request, finds the file, and prepares a response.", "pause":false},
    {"i":3, "el":"#d01-res",    "say":"It sends the response back — status 200, with the HTML attached.", "pause":false},
    {"i":4, "el":"#d01-render", "say":"Your browser reads the HTML and renders the page you see.", "pause":false}
  ]
}
```

## HTML fragment
```html
<!-- D-01_HTTP_CYCLE.frag.html -->
<template id="d01">
<div class="dz-frame" data-design="d-01">

  <!-- BEAT 0: browser + typed URL -->
  <div id="d01-browser" class="d01-node rv" style="--i:0; left:60px; top:200px">
    <div class="bw" style="width:220px">
      <div class="bw-bar">
        <span class="bw-addr mono" id="d01-url">
          <span class="d01-cursor">|</span>
        </span>
      </div>
      <div class="bw-page d01-page-empty" id="d01-page">
        <span style="color:#9AA0A6;font-size:13px">Waiting…</span>
      </div>
    </div>
    <div class="d01-label">Your browser</div>
  </div>

  <!-- BEAT 1: request packet (animates browser→server) -->
  <div id="d01-req" class="d01-packet d01-packet-req rv" style="--i:1" aria-label="HTTP GET request">
    <div class="chip chip-amber">GET</div>
    <span class="d01-ptext mono" id="d01-method-path"></span>
  </div>

  <!-- Cloud (always visible after beat 0) -->
  <div class="d01-cloud rv" style="--i:0">
    <svg width="100" height="60" viewBox="0 0 100 60" aria-hidden="true">
      <ellipse cx="50" cy="38" rx="44" ry="20" fill="#1D3A5F"/>
      <ellipse cx="32" cy="32" rx="22" ry="18" fill="#1D3A5F"/>
      <ellipse cx="68" cy="30" rx="20" ry="16" fill="#1D3A5F"/>
    </svg>
    <span style="color:var(--acc);font-size:11px;font-weight:700">Internet</span>
  </div>

  <!-- BEAT 2: server -->
  <div id="d01-server" class="d01-node rv" style="--i:2; right:60px; top:200px">
    <div class="srv">
      <div class="srv-u"></div><div class="srv-u"></div><div class="srv-u"></div>
    </div>
    <div class="d01-label">Web server</div>
  </div>

  <!-- BEAT 3: response packet (animates server→browser) -->
  <div id="d01-res" class="d01-packet d01-packet-res rv" style="--i:3" aria-label="HTTP response">
    <div class="chip chip-green" id="d01-status">200 OK</div>
    <span class="d01-ptext mono">· HTML</span>
  </div>

  <!-- BEAT 4: rendered page -->
  <div id="d01-render" class="d01-render-flash rv" style="--i:4" aria-live="polite">
    <span class="d01-render-h1" id="d01-render-content">Hello World</span>
    <div class="chip chip-green" style="margin-top:8px;font-size:11px">Page displayed</div>
  </div>

  <!-- Beat-badge labels (visible immediately) -->
  <span class="bb d01-bb1" aria-hidden="true">1</span>
  <span class="bb d01-bb2 rv" style="--i:3" aria-hidden="true">2</span>

  <!-- Bottom label bar -->
  <div class="d01-footer">
    <span class="chip chip-amber">Request ↑</span>
    <span style="color:var(--acc);font-size:11px">travels the internet</span>
    <span class="chip chip-green">Response ↓</span>
  </div>

</div>
</template>

<style>
[data-design="d-01"] {
  position: relative;
  display: flex;
  align-items: center;
  justify-content: space-between;
  padding: 32px 48px;
}

/* Node containers */
.d01-node { position: absolute; display: flex; flex-direction: column;
            align-items: center; gap: 10px; }
.d01-label { font: 600 13px var(--font-ui); color: var(--acc);
             text-align: center; }

/* Cloud (centred) */
.d01-cloud { position: absolute; left: 50%; top: 220px;
             transform: translateX(-50%);
             display: flex; flex-direction: column; align-items: center; }

/* Packets — start hidden, fly when beat fires */
.d01-packet { position: absolute; display: flex; align-items: center;
              gap: 6px; padding: 6px 10px;
              background: rgba(255,255,255,.08);
              border-radius: 20px; border: 1px solid rgba(255,255,255,.18); }
.d01-packet-req {
  top: 150px;
  animation: d01-fly-req 2.4s cubic-bezier(.4,0,.2,1) forwards;
  animation-play-state: paused; /* engine unpauses on beat 1 */
}
.d01-packet-res {
  top: 320px;
  animation: d01-fly-res 2.4s cubic-bezier(.4,0,.2,1) forwards;
  animation-play-state: paused;
}
@keyframes d01-fly-req {
  from { left: 300px; opacity: 1; }
  to   { left: 850px; opacity: 0; }
}
@keyframes d01-fly-res {
  from { left: 850px; opacity: 1; }
  to   { left: 300px; opacity: 0; }
}
.d01-ptext { font: 12px var(--font-mono); color: #D4D4D4; }

/* URL typing cursor */
.d01-cursor { animation: d01-blink 1s step-end infinite; }
@keyframes d01-blink { 50% { opacity: 0; } }

/* Render flash */
.d01-render-flash { position: absolute; bottom: 60px; left: 50%;
                    transform: translateX(-50%);
                    background: rgba(255,255,255,.95); border-radius: 10px;
                    padding: 14px 28px; text-align: center;
                    animation: d01-appear .6s cubic-bezier(.2,.8,.3,1) forwards; }
.d01-render-h1 { display: block; font: 700 22px var(--font-ui);
                 color: #1B2430; }
@keyframes d01-appear { from { opacity:0; transform:translateX(-50%) scale(.85); }
                        to   { opacity:1; transform:translateX(-50%) scale(1); } }

/* Footer */
.d01-footer { position: absolute; bottom: 14px; left: 50%;
              transform: translateX(-50%);
              display: flex; align-items: center; gap: 12px; }

/* Beat badges */
.d01-bb1 { position: absolute; top: 160px; left: 500px; }
.d01-bb2 { position: absolute; top: 310px; left: 500px; }
</style>
```

---

# D-02 · DNS RESOLUTION SEQUENCE

## Teaching purpose
Make the invisible lookup visible. Four actors, four beats. The IP number is the punchline.

## Learner × Teacher matrix

| | VISUAL | AUDITORY | KINESTHETIC | READING |
|---|---|---|---|---|
| **GUIDE** | Each actor pops in with its label before the arrow fires. | "Step by step — the browser asks, the resolver checks, the server answers with the number." | Predict the IP number before beat 3. | Each card has: actor name + what it does in one sentence. |
| **MAPPER** | Connects to D-01: "this lookup happens *before* the request arrow in D-01 fires." | "DNS is the reason step 1 of D-01 can find the server at all." | Complete D-01, then D-02 "zoom in on the step before beat 1." | Label: "DNS resolves names to numbers so computers can find each other." |
| **CHALLENGER** | Show actors 1–3 only. "What number does actor 3 return?" | "I'll describe actors 1 and 2 — you describe what happens at actor 3." | Pause at beat 2: "guess the IP before it appears." | Show all labels *without* the IP; learner supplies it. |
| **COACH** | Full reveal then quiz: "how many steps? what does the resolver do?" | Quiz: "say the purpose of each actor from memory." | Drill: open a terminal, `nslookup codelaunch.dev`, match the output to this diagram. | Reference card: 4-row table, actor + role + example. |
| **STORYTELLER** | "You look up a friend's address in a directory…" | Full analogy narration: "the resolver is a helpful librarian who checks three shelves." | — | Annotated narrative steps beside each card. |

## Slots
```json
{
  "id": "d-02",
  "lessons": ["L020","L080"],
  "slots": {
    "domain": {"type":"text","default":"codelaunch.dev"},
    "ip":     {"type":"text","default":"104.21.0.1"}
  }
}
```

## Beats
```json
{"beats":[
  {"i":0,"el":"#d02-step1","say":"Your browser needs to find the server. It asks: what is the IP address for this domain?"},
  {"i":1,"el":"#d02-step2","say":"A DNS resolver receives the question and begins checking its records."},
  {"i":2,"el":"#d02-step3","say":"The authoritative DNS server answers with the IP address."},
  {"i":3,"el":"#d02-step4","say":"Now the browser knows where to connect — and uses HTTPS for security."}
]}
```

## HTML fragment
```html
<template id="d02">
<div class="dz-frame" data-design="d-02">

  <!-- Step cards (horizontal) -->
  <div class="d02-track">

    <div id="d02-step1" class="d02-card rv" style="--i:0">
      <div class="d02-icon">🌐</div>
      <div class="d02-title">Browser</div>
      <div class="d02-bubble">"What is <span data-slot="domain">codelaunch.dev</span>?"</div>
    </div>

    <svg class="d02-arrow rv" style="--i:0" viewBox="0 0 60 24" aria-hidden="true">
      <path d="M4 12H52M44 4l12 8-12 8" stroke="var(--c-amber)" stroke-width="3" fill="none"/>
    </svg>

    <div id="d02-step2" class="d02-card rv" style="--i:1">
      <div class="d02-icon">🔍</div>
      <div class="d02-title">DNS Resolver</div>
      <div class="d02-body">Checks cached records, then asks upstream</div>
    </div>

    <svg class="d02-arrow rv" style="--i:1" viewBox="0 0 60 24" aria-hidden="true">
      <path d="M4 12H52M44 4l12 8-12 8" stroke="var(--c-amber)" stroke-width="3" fill="none"/>
    </svg>

    <div id="d02-step3" class="d02-card rv" style="--i:2">
      <div class="d02-icon">📋</div>
      <div class="d02-title">DNS Server</div>
      <div class="d02-bubble d02-ip">
        <span data-slot="ip">104.21.0.1</span>
      </div>
    </div>

    <svg class="d02-arrow d02-arrow-back rv" style="--i:2" viewBox="0 0 60 24" aria-hidden="true">
      <path d="M56 12H8M16 4L4 12l12 8" stroke="var(--c-green)" stroke-width="3" fill="none"/>
    </svg>

    <div id="d02-step4" class="d02-card d02-card-final rv" style="--i:3">
      <div class="d02-icon">🔒</div>
      <div class="d02-title">Browser connects</div>
      <div class="d02-body">HTTPS to <span data-slot="ip">104.21.0.1</span></div>
      <span class="chip chip-green" style="margin-top:8px">Secure</span>
    </div>

  </div>

  <!-- Beat badge numbers -->
  <div class="d02-beats">
    <span class="bb rv" style="--i:0">1</span>
    <span class="bb rv" style="--i:1">2</span>
    <span class="bb rv" style="--i:2">3</span>
    <span class="bb rv" style="--i:3">4</span>
  </div>

  <div class="d02-caption">DNS: the internet's phone book — names to numbers</div>
</div>
</template>

<style>
[data-design="d-02"] {
  display: flex;
  flex-direction: column;
  align-items: center;
  justify-content: center;
  gap: 24px;
  padding: 40px;
}
.d02-track { display: flex; align-items: center; gap: 10px; }
.d02-arrow { width: 60px; height: 24px; flex-shrink: 0; }
.d02-card {
  width: 190px; min-height: 120px;
  background: rgba(255,255,255,.07);
  border: 2px solid var(--c-blue);
  border-radius: 12px;
  padding: 16px 12px;
  display: flex; flex-direction: column; align-items: center; gap: 6px;
  text-align: center;
}
.d02-card-final { border-color: var(--c-green); }
.d02-icon  { font-size: 32px; }
.d02-title { font: 700 14px var(--font-ui); color: var(--acc); }
.d02-body  { font: 13px var(--font-ui); color: #D4D4D4; }
.d02-bubble { background: var(--ed-bg); border-radius: 8px;
              padding: 4px 10px; font: 600 12px var(--font-mono);
              color: var(--acc); }
.d02-ip { color: var(--c-green) !important; font-size: 15px !important; }
.d02-beats { display: flex; gap: 160px; margin-top: -12px; }
.d02-caption { font: 600 13px var(--font-ui); color: var(--acc);
               text-align: center; }
</style>
```

---

# D-03 · HTML NESTED BOX SKELETON

## Teaching purpose
The first structural mental model of HTML. Head is invisible, body is visible. Nested boxes make the containment relationship physical.

## Learner × Teacher matrix

| | VISUAL | AUDITORY | KINESTHETIC | READING |
|---|---|---|---|---|
| **GUIDE** | Reveal outer→inner, one box per beat. "First the outer html container… now the head section… now the body section." | Each reveal narrated: "inside html there are exactly two sections — head and body." | Pause before each chip: "predict — does `<title>` go in the head or body?" | Every box and chip has a 4-word description label. |
| **MAPPER** | "This box diagram is the map you'll carry through every HTML lesson." | Maps head/body to a book: "the head is the cover and copyright page — information about it. The body is the story." | Build it: "open VS Code, type html → Enter, watch the boxes fill." | Full written annotations alongside boxes. |
| **CHALLENGER** | Show outer html box only. "Draw the inside from memory before I reveal." | "Before I show you — what are the two sections inside html, and which is visible?" | Pause after head box: "name three things that go in the head, without looking." | Show boxes without labels — learner writes in what each zone contains. |
| **COACH** | Show, then immediate quiz: "point to where `<title>` lives. Point to where the user sees content." | Quiz three times: "head or body — `<img>`? `<meta>`? `<h1>`?" | Drill with real code: type the skeleton, verify in browser — tab title appears (head), h1 appears (body). | Checklist: 5 elements, learner sorts into head/body column. |
| **STORYTELLER** | "Think of a house. The foundation plans are hidden in the walls (head). The rooms you live in (body) are what guests see." | Full house analogy narration before the boxes appear. | "Build the house — foundation first (head), then the rooms (body)." | Annotated house-to-HTML mapping table. |

## Slots
```json
{
  "id":"d-03",
  "lessons":["L002","L006","L009"],
  "slots":{
    "title_text":{"type":"text","default":"My Portfolio"},
    "body_elements":{"type":"lines","default":["<h1> heading","<p> paragraph","<img> image"]}
  }
}
```

## Beats
```json
{"beats":[
  {"i":0,"el":"#d03-html","say":"Every HTML document starts with one root element that wraps everything — the html element."},
  {"i":1,"el":"#d03-head","say":"Inside html, the head section holds information about the page — the browser reads it, but users never see it."},
  {"i":2,"el":"#d03-title-chip","say":"The title tag goes inside head — it sets the text in the browser tab."},
  {"i":3,"el":"#d03-body","say":"The body section holds everything users actually see on screen."},
  {"i":4,"el":"#d03-body-chips","say":"Headings, paragraphs, images — all visible content goes inside body."},
  {"i":5,"el":"#d03-labels","say":"Remember: head equals invisible metadata. Body equals everything visible."}
]}
```

## HTML fragment
```html
<template id="d03">
<div class="dz-frame" data-design="d-03">

  <!-- html outer box -->
  <div id="d03-html" class="d03-box d03-html rv" style="--i:0"
       role="region" aria-label="html element">
    <span class="d03-tag">&lt;html&gt;</span>
    <span class="d03-tag d03-close">&lt;/html&gt;</span>

    <!-- head section -->
    <div id="d03-head" class="d03-box d03-head rv" style="--i:1"
         role="region" aria-label="head element">
      <span class="d03-tag">&lt;head&gt;</span>
      <span class="d03-tag d03-close">&lt;/head&gt;</span>

      <div id="d03-title-chip" class="d03-chips rv" style="--i:2">
        <span class="d03-chip"><code>&lt;title&gt;</code><span>Browser tab text</span></span>
        <span class="d03-chip"><code>&lt;meta&gt;</code><span>Charset, viewport</span></span>
        <span class="d03-chip"><code>&lt;link&gt;</code><span>External CSS</span></span>
      </div>
    </div>

    <!-- body section -->
    <div id="d03-body" class="d03-box d03-body rv" style="--i:3"
         role="region" aria-label="body element">
      <span class="d03-tag">&lt;body&gt;</span>
      <span class="d03-tag d03-close">&lt;/body&gt;</span>

      <div id="d03-body-chips" class="d03-chips rv" style="--i:4">
        <span class="d03-chip"><code>&lt;h1&gt;</code><span>Main heading</span></span>
        <span class="d03-chip"><code>&lt;p&gt;</code><span>Paragraph</span></span>
        <span class="d03-chip"><code>&lt;img&gt;</code><span>Image</span></span>
      </div>
    </div>

  </div>

  <!-- side annotations (beat 5) -->
  <div id="d03-labels" class="d03-annotations rv" style="--i:5"
       aria-label="Annotations">
    <div class="d03-ann d03-ann-head">
      <span>head</span>
      <span class="d03-ann-desc">invisible — metadata only</span>
    </div>
    <div class="d03-ann d03-ann-body">
      <span>body</span>
      <span class="d03-ann-desc">everything users see</span>
    </div>
  </div>

</div>
</template>

<style>
[data-design="d-03"] {
  display: flex;
  align-items: center;
  justify-content: center;
  gap: 40px;
  padding: 32px;
}

.d03-box {
  position: relative;
  border-radius: 10px;
  padding: 28px 20px 16px;
}
.d03-html {
  border: 3px solid var(--c-purple);
  background: rgba(109,40,217,.07);
  width: 700px; min-height: 480px;
}
.d03-head {
  border: 2px solid var(--c-blue);
  background: rgba(31,95,191,.1);
  margin-bottom: 14px;
  min-height: 150px;
}
.d03-body {
  border: 2px solid var(--c-green);
  background: rgba(21,128,61,.1);
  min-height: 180px;
}

.d03-tag {
  position: absolute;
  top: 6px; left: 12px;
  font: 600 13px var(--font-mono);
  color: var(--syn-kw);
}
.d03-close { right:12px; left:auto; top:auto; bottom:6px; }

.d03-chips {
  display: flex;
  flex-wrap: wrap;
  gap: 8px;
  padding: 8px 4px;
}
.d03-chip {
  display: flex;
  align-items: center;
  gap: 6px;
  background: rgba(255,255,255,.08);
  border-radius: 8px;
  padding: 5px 10px;
}
.d03-chip code {
  font: 600 12px var(--font-mono);
  color: var(--syn-kw);
}
.d03-chip span {
  font: 12px var(--font-ui);
  color: #D4D4D4;
}

/* Annotations sidebar */
.d03-annotations {
  display: flex;
  flex-direction: column;
  gap: 80px;
}
.d03-ann {
  display: flex; flex-direction: column; align-items: flex-start; gap: 4px;
  padding: 10px 14px; border-radius: 8px; width: 180px;
}
.d03-ann-head { background: rgba(31,95,191,.15); border-left: 4px solid var(--c-blue); }
.d03-ann-body { background: rgba(21,128,61,.15); border-left: 4px solid var(--c-green); }
.d03-ann > span:first-child {
  font: 700 14px var(--font-ui); color: var(--acc);
}
.d03-ann-desc {
  font: 12px var(--font-ui); color: #D4D4D4;
}
</style>
```

---

# D-04 · TAG ANATOMY DISSECTION

## Teaching purpose
Before writing any HTML, learners must be able to read it. Every part of a tag has a name. This design makes those names visible and permanent.

## Learner × Teacher matrix

| | VISUAL | AUDITORY | KINESTHETIC | READING |
|---|---|---|---|---|
| **GUIDE** | Each labelled zone highlights one at a time. "This is the opening tag… this is the content… this is the closing tag." | Spell out each part: "less-than… h-one… greater-than… then Hello World… then less-than… forward-slash… h-one… greater-than." | Type-along: learner writes the tag in their editor as each part is named. | Every zone has a 2-line definition. The anatomy table is on-screen. |
| **MAPPER** | Shows both rows simultaneously to map self-closing vs pair. | "There are two patterns — a tag pair that wraps content, and a self-closing tag that stands alone." | "Find both patterns in your index.html — one of each." | Shows a third row: attribute anatomy separated from tag anatomy. |
| **CHALLENGER** | Show code rows without labels. "Name the four parts before I reveal." | "Opening tag, content, closing tag — what are those parts technically called in the HTML spec?" | "Write a tag I've never shown you — `<p>` — using only what you know from this diagram." | Show labels with blanks for the values: "fill in what goes in each zone." |
| **COACH** | Show, quiz: "which character signals a closing tag? What is that character called?" | Rapid-fire 10 items: "tag or attribute? self-closing or pair?" | Drill: 5 tags to write correctly from memory in 3 minutes. | Reference card learner keeps: 2-row anatomy with definitions. |
| **STORYTELLER** | "Every tag is an instruction to the browser wrapped in angle brackets — like a postal label: open, deliver content, close." | "Opening bracket is 'start doing this', content is 'apply it here', closing bracket with slash is 'stop'." | — | Written analogy beside the diagram. |

## Slots
```json
{
  "id":"d-04",
  "lessons":["L002","L007"],
  "slots":{
    "tag_name":  {"type":"text","default":"h1"},
    "content":   {"type":"text","default":"Hello World"},
    "attr_name": {"type":"text","default":"src"},
    "attr_value":{"type":"text","default":"photo.jpg"}
  }
}
```

## Beats
```json
{"beats":[
  {"i":0,"el":"#d04-row1","say":"A tag pair has three parts: an opening tag, the content in between, and a closing tag."},
  {"i":1,"el":"#d04-labels-row1","say":"The opening tag starts with a less-than sign, the tag name, and a greater-than sign. The closing tag adds a forward slash before the name."},
  {"i":2,"el":"#d04-row2","say":"Some elements are self-closing — they have no content, so they need no closing tag. They end with a space and a forward slash."},
  {"i":3,"el":"#d04-labels-row2","say":"Attributes live inside the opening tag and add extra information — a name, an equals sign, and a value in quotes."},
  {"i":4,"el":"#d04-warning","say":"The forward slash in the closing tag is the most common character to forget. Missing it means the browser never knows where the element ends."}
]}
```

## HTML fragment
```html
<template id="d04">
<div class="dz-frame" data-design="d-04">

  <!-- ROW 1: tag pair -->
  <div id="d04-row1" class="d04-code-row rv" style="--i:0"
       aria-label="Tag pair example">
    <div class="d04-code-line">
      <span class="d04-zone d04-open" id="d04-open">&lt;<span data-slot="tag_name">h1</span>&gt;</span>
      <span class="d04-zone d04-content" id="d04-cont">
        <span data-slot="content">Hello World</span>
      </span>
      <span class="d04-zone d04-close" id="d04-close">&lt;/<span data-slot="tag_name">h1</span>&gt;</span>
    </div>

    <div id="d04-labels-row1" class="d04-labels rv" style="--i:1"
         aria-label="Labels for tag pair">
      <div class="d04-label-col">
        <div class="d04-arrow-down"></div>
        <span class="d04-label-box d04-lb-blue">opening tag</span>
        <span class="d04-label-def">starts the element</span>
      </div>
      <div class="d04-label-col">
        <div class="d04-arrow-down"></div>
        <span class="d04-label-box d04-lb-white">content</span>
        <span class="d04-label-def">what the user sees or hears</span>
      </div>
      <div class="d04-label-col">
        <div class="d04-arrow-down"></div>
        <span class="d04-label-box d04-lb-blue">closing tag <span class="d04-slash">/</span></span>
        <span class="d04-label-def">ends the element</span>
      </div>
    </div>
  </div>

  <hr class="d04-divider"/>

  <!-- ROW 2: self-closing with attribute -->
  <div id="d04-row2" class="d04-code-row rv" style="--i:2"
       aria-label="Self-closing tag with attributes">
    <div class="d04-code-line">
      <span class="d04-zone d04-open">&lt;img</span>
      <span class="d04-zone d04-attr">
        <span class="d04-aname" data-slot="attr_name">src</span>=&quot;<span class="d04-aval" data-slot="attr_value">photo.jpg</span>&quot;
      </span>
      <span class="d04-zone d04-attr">
        <span class="d04-aname">alt</span>=&quot;<span class="d04-aval">Me</span>&quot;
      </span>
      <span class="d04-zone d04-selfclose">&nbsp;/&gt;</span>
    </div>

    <div id="d04-labels-row2" class="d04-labels rv" style="--i:3">
      <div class="d04-label-col">
        <div class="d04-arrow-down"></div>
        <span class="d04-label-box d04-lb-blue">tag name</span>
      </div>
      <div class="d04-label-col d04-label-col-attr">
        <div class="d04-arrow-down"></div>
        <span class="d04-label-box d04-lb-amber">attribute name</span>
      </div>
      <div class="d04-label-col d04-label-col-val">
        <div class="d04-arrow-down"></div>
        <span class="d04-label-box d04-lb-green">attribute value</span>
      </div>
      <div class="d04-label-col">
        <div class="d04-arrow-down"></div>
        <span class="d04-label-box d04-lb-amber">self-close</span>
        <span class="d04-label-def">no content, no closing tag</span>
      </div>
    </div>
  </div>

  <!-- BEAT 4: warning callout -->
  <div id="d04-warning" class="d04-warning rv" style="--i:4" role="alert">
    <span class="d04-warn-icon">⚠</span>
    <span>Forgetting <code>/</code> in the closing tag is the most common HTML mistake.</span>
  </div>

</div>
</template>

<style>
[data-design="d-04"] {
  display: flex;
  flex-direction: column;
  gap: 24px;
  padding: 36px 48px;
  justify-content: center;
}

.d04-code-row { display: flex; flex-direction: column; gap: 10px; }

.d04-code-line {
  display: flex;
  align-items: baseline;
  gap: 2px;
  font: 700 32px var(--font-mono);
  flex-wrap: wrap;
}

.d04-zone { padding: 4px 2px; border-radius: 4px; }
.d04-open  { color: var(--syn-kw);  background: rgba(86,156,214,.12); padding: 4px 6px; border-radius: 6px; }
.d04-close { color: var(--syn-kw);  background: rgba(86,156,214,.12); padding: 4px 6px; border-radius: 6px; }
.d04-content { color: #D4D4D4; padding: 0 6px; }
.d04-attr  { color: var(--syn-str); }
.d04-aname { color: var(--c-amber); }
.d04-aval  { color: var(--syn-str); }
.d04-selfclose { color: var(--syn-kw); font-weight: 900; }
.d04-slash { color: var(--c-red); font-weight: 900; font-size: 1.1em; }

/* Label row */
.d04-labels {
  display: flex;
  gap: 60px;
  margin-left: 10px;
}
.d04-label-col {
  display: flex;
  flex-direction: column;
  align-items: center;
  gap: 4px;
}
.d04-arrow-down {
  width: 2px; height: 20px;
  background: rgba(255,255,255,.3);
}
.d04-label-box {
  padding: 3px 10px;
  border-radius: 20px;
  font: 700 12px var(--font-ui);
  white-space: nowrap;
}
.d04-lb-blue  { background: rgba(31,95,191,.4); color: #D4D4D4; border: 1px solid var(--c-blue); }
.d04-lb-amber { background: rgba(180,83,9,.4);  color: #D4D4D4; border: 1px solid var(--c-amber); }
.d04-lb-green { background: rgba(21,128,61,.4); color: #D4D4D4; border: 1px solid var(--c-green); }
.d04-lb-white { background: rgba(255,255,255,.1); color: #D4D4D4; border: 1px solid rgba(255,255,255,.3); }
.d04-label-def {
  font: 11px var(--font-ui);
  color: #9AA0A6;
  text-align: center;
  max-width: 120px;
}

.d04-divider {
  border: none;
  border-top: 1px solid rgba(255,255,255,.12);
  margin: 4px 0;
}

/* Warning */
.d04-warning {
  display: flex;
  align-items: center;
  gap: 12px;
  background: rgba(185,28,28,.15);
  border: 1px solid var(--c-red);
  border-radius: 10px;
  padding: 12px 18px;
  font: 13px var(--font-ui);
  color: #FCA5A5;
}
.d04-warn-icon { font-size: 20px; }
.d04-warning code {
  background: rgba(185,28,28,.3);
  padding: 1px 6px;
  border-radius: 4px;
  font-family: var(--font-mono);
  font-weight: 700;
}
</style>
```

---

# D-05 · FOLDER TREE + TERMINAL PAIR

## Teaching purpose
The terminal and the folder tree show the same files in two different ways. pwd and ls are proved correct by the matching tree.

## Learner × Teacher matrix

| | VISUAL | AUDITORY | KINESTHETIC | READING |
|---|---|---|---|---|
| **GUIDE** | Tree appears first, then each terminal command types. Link-lines draw after ls output. | "We'll build from left to right — first the shape of the project, then confirm it with the terminal." | Pause after ls appears. "Now you type pwd and ls in YOUR terminal and compare." | Each link-line and each command is labelled with its meaning. |
| **MAPPER** | "This pair is the same information twice — the tree is a visual map; pwd and ls are text proof." | "The terminal doesn't add new information — it confirms what you can already see in the tree." | Do it: open a terminal, navigate to their project, type the two commands. | Table: `command → what it shows → where in tree`. |
| **CHALLENGER** | Show tree only. "Without running anything, name the commands that would produce this output." | "If pwd returns `/Users/alex/project`, and ls returns three files — draw the tree." | Show terminal output only. "Reconstruct the tree from this output." | Show tree; learner writes the expected pwd and ls output. |
| **COACH** | Show, quiz: "what command lists files? What command shows current location?" | Rapid drill: `pwd`, `ls`, `cd`, `mkdir` — purpose from memory. | Timed drill: navigate to 3 different folders in 2 minutes using only the terminal. | Reference card: 5 terminal commands, purpose, example. |
| **STORYTELLER** | "The file explorer in VS Code and the terminal are two windows into the same room." | Analogy: "pwd is 'where am I?' ls is 'what can I see from here?'" | — | Written analogy alongside. |

## Slots
```json
{
  "id":"d-05",
  "lessons":["L001","L003","L008","L041","L056"],
  "slots":{
    "root_folder": {"type":"text","default":"codelaunch-site"},
    "files":       {"type":"lines","default":["index.html","style.css","script.js"]},
    "pwd_path":    {"type":"text","default":"/Users/alex/codelaunch-site"}
  }
}
```

## Beats
```json
{"beats":[
  {"i":0,"el":"#d05-tree","say":"Here is the project folder. It contains three files — the HTML, the CSS, and the JavaScript."},
  {"i":1,"el":"#d05-pwd","say":"In the terminal, pwd prints working directory — it confirms you are inside the right folder."},
  {"i":2,"el":"#d05-ls","say":"ls lists every file at this location. It matches exactly what you see in the tree."},
  {"i":3,"el":"#d05-links","say":"Each file in the terminal output corresponds to exactly one file in the folder. Same files, different view."}
]}
```

## HTML fragment
```html
<template id="d05">
<div class="dz-frame" data-design="d-05">

  <!-- LEFT: folder tree -->
  <div id="d05-tree" class="d05-panel rv" style="--i:0"
       aria-label="Folder tree">
    <div class="d05-panel-title">📁 Folder structure</div>

    <div class="d05-tree">
      <div class="d05-folder">
        <span class="d05-folder-icon">📁</span>
        <span class="d05-folder-name" data-slot="root_folder">codelaunch-site</span>
        <span class="chip chip-amber" style="font-size:10px">root</span>
      </div>
      <div class="d05-files" id="d05-filelist">
        <!-- filled by slots.files -->
        <div class="d05-file d05-file-0">
          <span>📄</span><span class="d05-fname" data-slot="file_0">index.html</span>
        </div>
        <div class="d05-file d05-file-1">
          <span>📄</span><span class="d05-fname" data-slot="file_1">style.css</span>
        </div>
        <div class="d05-file d05-file-2">
          <span>📄</span><span class="d05-fname" data-slot="file_2">script.js</span>
        </div>
      </div>
    </div>
  </div>

  <!-- LINK LINES (beat 3, drawn in SVG overlay) -->
  <svg id="d05-links" class="d05-links rv" style="--i:3"
       viewBox="0 0 120 300" aria-hidden="true">
    <line class="d05-link" x1="10" y1="80"  x2="110" y2="80"  stroke="var(--acc)"/>
    <line class="d05-link" x1="10" y1="140" x2="110" y2="140" stroke="var(--acc)"/>
    <line class="d05-link" x1="10" y1="200" x2="110" y2="200" stroke="var(--acc)"/>
  </svg>

  <!-- RIGHT: terminal -->
  <div class="d05-panel" aria-label="Terminal output">
    <div class="d05-panel-title">⬛ Terminal</div>
    <div class="term d05-term">

      <div id="d05-pwd" class="rv" style="--i:1">
        <div class="t-line">$ <span class="t-typed">pwd</span></div>
        <div class="t-out" data-slot="pwd_path">/Users/alex/codelaunch-site</div>
      </div>

      <div id="d05-ls" class="rv" style="--i:2">
        <div class="t-line" style="margin-top:8px">$ <span class="t-typed">ls</span></div>
        <div class="d05-ls-files">
          <span class="d05-ls-name d05-ls-0" data-slot="file_0">index.html</span>
          <span class="d05-ls-name d05-ls-1" data-slot="file_1">style.css</span>
          <span class="d05-ls-name d05-ls-2" data-slot="file_2">script.js</span>
        </div>
      </div>

    </div>
  </div>

</div>
</template>

<style>
[data-design="d-05"] {
  display: flex;
  align-items: center;
  justify-content: center;
  gap: 0;
  padding: 40px;
}
.d05-panel {
  flex: 1;
  background: rgba(255,255,255,.04);
  border: 1px solid rgba(255,255,255,.12);
  border-radius: 12px;
  padding: 20px;
  min-height: 320px;
}
.d05-panel-title {
  font: 700 13px var(--font-ui);
  color: var(--acc);
  margin-bottom: 14px;
  text-transform: uppercase;
  letter-spacing: .06em;
}

/* Tree */
.d05-folder { display:flex; align-items:center; gap:8px; margin-bottom:8px; }
.d05-folder-icon { font-size:22px; }
.d05-folder-name { font:700 15px var(--font-mono); color:#D4D4D4; }
.d05-files { margin-left:28px; display:flex; flex-direction:column; gap:6px; }
.d05-file  { display:flex; align-items:center; gap:8px; }
.d05-fname { font:14px var(--font-mono); color:var(--syn-kw); }

/* Link lines */
.d05-links { width:120px; flex-shrink:0; }
.d05-link  { stroke-dasharray:4 4; stroke-width:1.5; opacity:.5; }

/* Terminal overrides */
.d05-term { flex:1; }
.d05-ls-files { display:flex; flex-direction:column; gap:4px; padding-left:16px; }
.d05-ls-name  { font:14px var(--font-mono); color:var(--c-green); }
</style>
```

---

# D-06 · RELATIVE FILE PATH TRACE

## Teaching purpose
Relative paths are the #1 source of broken images and links for beginners. Making the path visible as a traced route through the tree removes the mystery.

## Learner × Teacher matrix

| | VISUAL | AUDITORY | KINESTHETIC | READING |
|---|---|---|---|---|
| **GUIDE** | "You are standing at about.html. The path I'm about to show you is a set of directions from that file." | "Two-dot-slash means 'go up one folder'. Then we name the folder. Then the file." | Pause after the up-arrow: "point in the tree where you are now after `../`." | Full path label appears last, explained character by character. |
| **MAPPER** | "Every href, every src, every import — all relative paths follow this same trace logic." | "Relative is relative to *you*. Absolute is relative to the root of the drive." | Write three paths: from index to photo, from about to style.css, from contact to logo. | Reference table: `relative path pattern → what it means`. |
| **CHALLENGER** | Show tree only. "Write the path from about.html to photo.jpg without the trace." | "Before I trace — say the path aloud from memory." | Write 5 broken paths, fix each in the terminal: check the result. | Blank path chip: fill in `____/____/photo.jpg`. |
| **COACH** | Show, quiz: "how many `../` to go up 2 folders?" | Rapid drill: "current file: index.html, target: images/logo.png — say the path." | Timed drill: 5 paths in 2 minutes from memory. | Reference: 3-row table of common relative path patterns. |
| **STORYTELLER** | "Every path is a set of walking directions. `../` means go upstairs. Then turn into the right room." | Full directions analogy narrated before the trace fires. | "Walk the path yourself: cd up, then cd into images, then ls." | Annotated directions beside the trace. |

## Slots
```json
{
  "id":"d-06",
  "lessons":["L003","L008","L049"],
  "slots":{
    "root": {"type":"text","default":"site"},
    "current_folder":{"type":"text","default":"pages"},
    "current_file":  {"type":"text","default":"about.html"},
    "target_folder": {"type":"text","default":"images"},
    "target_file":   {"type":"text","default":"photo.jpg"},
    "attribute":     {"type":"text","default":"src"},
    "final_path":    {"type":"text","default":"../images/photo.jpg"}
  }
}
```

## Beats
```json
{"beats":[
  {"i":0,"el":"#d06-tree","say":"You are currently inside this file. It needs to link to a file in a different folder."},
  {"i":1,"el":"#d06-current","say":"You are standing here — in the pages folder, inside about.html."},
  {"i":2,"el":"#d06-up","say":"Two dots slash means: go up one level to the parent folder."},
  {"i":3,"el":"#d06-down","say":"Then go down into the images folder."},
  {"i":4,"el":"#d06-target","say":"And land on the target file."},
  {"i":5,"el":"#d06-path","say":"The complete path is two-dots-slash-images-slash-photo.jpg — the directions from where you are to where you need to go."}
]}
```

## HTML fragment
```html
<template id="d06">
<div class="dz-frame" data-design="d-06">

  <!-- Folder tree (left panel) -->
  <div id="d06-tree" class="d06-tree-panel rv" style="--i:0"
       aria-label="Folder tree">
    <div class="d06-panel-title">Project folder structure</div>

    <!-- Root -->
    <div class="d06-row d06-root">
      <span>📁</span>
      <span class="d06-name" data-slot="root">site</span>
      <span class="chip chip-amber" style="font-size:10px">root /</span>
    </div>

    <!-- Current folder branch -->
    <div class="d06-branch">
      <div class="d06-row">
        <span>📁</span>
        <span class="d06-name" data-slot="current_folder">pages</span>
      </div>
      <div class="d06-row d06-indent">
        <span>📄</span>
        <span class="d06-name" data-slot="current_file">about.html</span>
        <span id="d06-current" class="chip chip-amber rv" style="--i:1;font-size:10px">YOU ARE HERE</span>
      </div>
    </div>

    <!-- Target folder branch -->
    <div class="d06-branch">
      <div class="d06-row">
        <span>📁</span>
        <span class="d06-name" data-slot="target_folder">images</span>
      </div>
      <div class="d06-row d06-indent">
        <span>🖼</span>
        <span class="d06-name" data-slot="target_file">photo.jpg</span>
        <span id="d06-target" class="chip chip-green rv" style="--i:4;font-size:10px">TARGET</span>
      </div>
    </div>
  </div>

  <!-- Animated trace (SVG overlay) -->
  <svg class="d06-trace" viewBox="0 0 200 400" aria-label="Path trace animation">
    <!-- Up arrow (beat 2) -->
    <path id="d06-up" class="d06-tpath rv" style="--i:2"
          d="M100 300 L100 160"
          stroke="var(--c-amber)" stroke-width="4" fill="none"
          stroke-dasharray="8 4" marker-end="url(#d06-arrow-up)"/>
    <text x="108" y="240" font-size="14" fill="var(--c-amber)" font-weight="700">../</text>

    <!-- Down arrow (beat 3) -->
    <path id="d06-down" class="d06-tpath rv" style="--i:3"
          d="M100 160 L100 280"
          stroke="var(--c-green)" stroke-width="4" fill="none"
          stroke-dasharray="8 4" marker-end="url(#d06-arrow-down)"/>
    <text x="108" y="230" font-size="14" fill="var(--c-green)" font-weight="700" data-slot="target_folder">images/</text>

    <defs>
      <marker id="d06-arrow-up" viewBox="0 0 10 10" refX="5" refY="5" markerWidth="6" markerHeight="6" orient="auto">
        <path d="M0 10L5 0L10 10z" fill="var(--c-amber)"/>
      </marker>
      <marker id="d06-arrow-down" viewBox="0 0 10 10" refX="5" refY="5" markerWidth="6" markerHeight="6" orient="270deg">
        <path d="M0 0L5 10L10 0z" fill="var(--c-green)"/>
      </marker>
    </defs>
  </svg>

  <!-- Path assembly (beat 5) -->
  <div id="d06-path" class="d06-path-panel rv" style="--i:5"
       aria-label="Assembled path">
    <div class="d06-path-label">Complete relative path:</div>
    <div class="d06-path-code">
      <span data-slot="attribute">src</span>=&quot;<span class="d06-path-val" data-slot="final_path">../images/photo.jpg</span>&quot;
    </div>
    <div class="d06-path-breakdown">
      <span class="chip chip-amber" style="font-size:11px">../</span>
      <span class="d06-sep">up one folder</span>
      <span class="chip chip-blue" style="font-size:11px" data-slot="target_folder">images/</span>
      <span class="d06-sep">into this folder</span>
      <span class="chip chip-green" style="font-size:11px" data-slot="target_file">photo.jpg</span>
      <span class="d06-sep">the file</span>
    </div>
  </div>

</div>
</template>

<style>
[data-design="d-06"] {
  display: flex;
  align-items: center;
  justify-content: center;
  gap: 24px;
  padding: 36px;
}
.d06-tree-panel {
  background: rgba(255,255,255,.04);
  border: 1px solid rgba(255,255,255,.1);
  border-radius: 12px;
  padding: 20px;
  width: 300px;
  min-height: 280px;
}
.d06-panel-title {
  font: 700 12px var(--font-ui);
  color: var(--acc);
  text-transform: uppercase;
  letter-spacing: .06em;
  margin-bottom: 14px;
}
.d06-row { display: flex; align-items: center; gap: 8px; padding: 4px 0; }
.d06-indent { margin-left: 24px; }
.d06-root { margin-bottom: 10px; }
.d06-branch { margin-left: 16px; border-left: 2px solid rgba(255,255,255,.12);
              padding-left: 10px; margin-bottom: 8px; }
.d06-name { font: 14px var(--font-mono); color: #D4D4D4; }

.d06-trace { width: 160px; }
.d06-tpath { stroke-dashoffset: 300;
             animation: d06-draw .9s ease-out forwards;
             animation-play-state: paused; }
@keyframes d06-draw { to { stroke-dashoffset: 0; } }

.d06-path-panel {
  background: rgba(31,95,191,.1);
  border: 2px solid var(--c-blue);
  border-radius: 12px;
  padding: 20px;
  width: 300px;
}
.d06-path-label {
  font: 700 12px var(--font-ui);
  color: var(--acc);
  margin-bottom: 10px;
}
.d06-path-code {
  font: 700 18px var(--font-mono);
  color: var(--syn-str);
  margin-bottom: 12px;
}
.d06-path-code span:first-child { color: var(--c-amber); }
.d06-path-val { color: var(--c-green); }
.d06-path-breakdown {
  display: flex;
  flex-wrap: wrap;
  align-items: center;
  gap: 6px;
}
.d06-sep { font: 11px var(--font-ui); color: #9AA0A6; }
</style>
```
