# PART 6 — PYTHON
## D-24, D-39–D-42, D-51, D-55, D-56: OOP, notebook, slice, try/except, scope, list/tuple, indentation
*Lessons: L041–L060 | CL03 — Python Programming & Automation*

---

# D-24 · CLASS BLUEPRINT → INSTANCES

## Learner × Teacher matrix

| | VISUAL | AUDITORY | KINESTHETIC | READING |
|---|---|---|---|---|
| **GUIDE** | Blueprint pops in first with `class Course:` label. "This is the blueprint — a definition. It doesn't exist yet." Two houses build from it one at a time. | "A class is a recipe. Each instance is a meal cooked from that recipe — same recipe, different portions." | Create three instances in the Python REPL, verify they're independent. | Blueprint: every field and method labelled. Instances: same labels, different values. |
| **MAPPER** | "Every object in Python — strings, lists, functions — is an instance of a class." | "The class defines what can exist. The instance is what actually exists." | Modify one instance's attribute; verify the other is unchanged. | Reference: `__init__`, `self`, instance attribute, class attribute. |
| **CHALLENGER** | Show two instances. "What is the blueprint?" | "Before I show the blueprint — what do these two objects have in common, and how do they differ?" | "Write the class definition from the two instances I describe." | Show instances only; learner writes the class. |
| **COACH** | Show, quiz: "how many instances can you create from one class? What is `self`?" | 5-scenario quiz: "attribute or method?" | Build a `Student` class, create 3 students, call `.enroll()` on one. | Reference: instance methods vs class methods vs static methods. |
| **STORYTELLER** | "A class is an architectural drawing. An instance is the actual house. You can build as many houses as you want from the same drawing." | Full architect analogy narrated. | "Be the architect — design a class for a vehicle." | Annotated architect/house metaphor. |

## Slots
```json
{
  "id":"d-24","lessons":["L052","L082","L107"],
  "slots":{
    "class_name":    {"type":"text","default":"Course"},
    "field_1":       {"type":"text","default":"title: str"},
    "field_2":       {"type":"text","default":"completed: bool = False"},
    "method":        {"type":"text","default":"complete()"},
    "inst_1_title":  {"type":"text","default":"HTML Basics"},
    "inst_1_done":   {"type":"text","default":"✗"},
    "inst_2_title":  {"type":"text","default":"CSS Layout"},
    "inst_2_done":   {"type":"text","default":"✓"}
  }
}
```

## Beats
```json
{"beats":[
  {"i":0,"el":"#d24-blueprint","say":"A class is a blueprint — it defines the structure and behaviour every object of this type will have."},
  {"i":1,"el":"#d24-fields","say":"The __init__ method sets the initial attributes. Every instance gets its own copy of these values."},
  {"i":2,"el":"#d24-method","say":"Methods are functions defined on the class. They operate on each instance through the self parameter."},
  {"i":3,"el":"#d24-inst1","say":"Calling Course with arguments creates the first instance — a specific course object with its own data."},
  {"i":4,"el":"#d24-inst2","say":"Calling Course again creates a second, completely independent instance. Same blueprint, different data."},
  {"i":5,"el":"#d24-self-note","say":"self is the instance the method is currently working on. When you call course.complete(), self is that specific course object."}
]}
```

## HTML fragment
```html
<template id="d24">
<div class="dz-frame" data-design="d-24">

  <!-- BLUEPRINT (beats 0-2) -->
  <div id="d24-blueprint" class="d24-blueprint rv" style="--i:0"
       aria-label="Class blueprint">
    <div class="d24-bp-title">📐 Blueprint</div>
    <div class="d24-bp-code">
      <div class="d24-cl"><span class="syn-kw">class </span><span class="d24-classname" data-slot="class_name">Course</span>:</div>
      <div class="d24-cl d24-ind"><span class="syn-cm">"""A single course."""</span></div>
      <div id="d24-fields" class="rv" style="--i:1">
        <div class="d24-cl d24-ind"><span class="syn-kw">def </span><span class="syn-num">__init__</span>(self, title: str):</div>
        <div class="d24-cl d24-ind2">self.<span class="d24-attr" data-slot="field_1">title</span> = title</div>
        <div class="d24-cl d24-ind2">self.<span class="d24-attr" data-slot="field_2">completed</span> = False</div>
      </div>
      <div id="d24-method" class="rv" style="--i:2">
        <div class="d24-cl d24-ind"><span class="syn-kw">def </span><span class="syn-num" data-slot="method">complete</span>(self):</div>
        <div class="d24-cl d24-ind2">self.completed = <span class="syn-kw">True</span></div>
      </div>
    </div>
  </div>

  <!-- Build arrows -->
  <div class="d24-arrows rv" style="--i:3" aria-hidden="true">
    <div class="d24-arrow-line"></div>
    <div class="d24-arrow-label"><code>Course()</code></div>
    <div class="d24-arrow-fork">
      <div class="d24-fork-arm d24-fork-top">↗</div>
      <div class="d24-fork-arm d24-fork-bot">↘</div>
    </div>
  </div>

  <!-- INSTANCES -->
  <div class="d24-instances">

    <div id="d24-inst1" class="d24-instance rv" style="--i:3"
         aria-label="First instance">
      <div class="d24-inst-title">Instance 1</div>
      <div class="d24-inst-attr">
        <span class="d24-attr-name">title</span>
        <span class="d24-attr-val syn-str">"<span data-slot="inst_1_title">HTML Basics</span>"</span>
      </div>
      <div class="d24-inst-attr">
        <span class="d24-attr-name">completed</span>
        <span class="d24-attr-val d24-false" data-slot="inst_1_done">✗ False</span>
      </div>
    </div>

    <div id="d24-inst2" class="d24-instance rv" style="--i:4"
         aria-label="Second instance">
      <div class="d24-inst-title">Instance 2</div>
      <div class="d24-inst-attr">
        <span class="d24-attr-name">title</span>
        <span class="d24-attr-val syn-str">"<span data-slot="inst_2_title">CSS Layout</span>"</span>
      </div>
      <div class="d24-inst-attr">
        <span class="d24-attr-name">completed</span>
        <span class="d24-attr-val d24-true" data-slot="inst_2_done">✓ True</span>
      </div>
    </div>

  </div>

  <!-- self note (beat 5) -->
  <div id="d24-self-note" class="d24-self-note rv" style="--i:5">
    <code>self</code> = the instance the method is currently running on
  </div>

</div>
</template>

<style>
[data-design="d-24"] {
  display:flex; align-items:center; justify-content:center;
  gap:24px; flex-wrap:wrap; padding:36px;
  flex-direction:column;
}
/* Layout row */
[data-design="d-24"] { flex-direction:row; align-items:flex-start; }

.d24-blueprint {
  background:rgba(109,40,217,.08); border:2px solid var(--c-purple);
  border-radius:14px; padding:18px; min-width:300px;
}
.d24-bp-title { font:700 12px var(--font-ui); color:var(--acc); margin-bottom:10px; }
.d24-bp-code  { font:14px var(--font-mono); display:flex; flex-direction:column; gap:1px; }
.d24-cl       { line-height:24px; color:#D4D4D4; }
.d24-ind      { padding-left:18px; }
.d24-ind2     { padding-left:36px; }
.d24-classname{ color:var(--c-green); font-weight:700; }
.d24-attr     { color:var(--c-amber); }

.d24-arrows {
  display:flex; flex-direction:column; align-items:center; gap:4px;
  padding:0 8px;
}
.d24-arrow-line  { width:2px; height:30px; background:rgba(255,255,255,.18); }
.d24-arrow-label code { font:12px var(--font-mono); color:var(--acc); }
.d24-arrow-fork  { display:flex; gap:24px; font:700 20px var(--font-ui); color:rgba(255,255,255,.4); }

.d24-instances { display:flex; flex-direction:column; gap:14px; }
.d24-instance {
  background:rgba(21,128,61,.08); border:1.5px solid var(--c-green);
  border-radius:10px; padding:14px 18px; min-width:200px;
}
.d24-inst-title { font:700 12px var(--font-ui); color:var(--acc); margin-bottom:6px; }
.d24-inst-attr  { display:flex; gap:8px; align-items:baseline; }
.d24-attr-name  { font:700 12px var(--font-mono); color:var(--c-blue); }
.d24-attr-val   { font:13px var(--font-mono); color:#D4D4D4; }
.d24-true       { color:var(--c-green); }
.d24-false      { color:var(--c-red); }

.d24-self-note {
  font:13px var(--font-ui); color:#9AA0A6;
  text-align:center; width:100%;
}
.d24-self-note code { font-family:var(--font-mono); color:var(--acc); }
</style>
```

---

# D-39 · PYTHON NOTEBOOK CELL → OUTPUT

## Learner × Teacher matrix

| | VISUAL | AUDITORY | KINESTHETIC | READING |
|---|---|---|---|---|
| **GUIDE** | "Watch the cell on the left. After we run it, the output appears below." Each output type appears in sequence. | "In Python you write, then run, then read the output. This is your feedback loop." | Mandatory run-along: type every cell, see every output. | Every cell labelled with its type (expression, print, DataFrame). |
| **MAPPER** | "The REPL and a notebook are the same loop — read-evaluate-print — just presented differently." | "pip install, venv, REPL, script — four environments, same Python." | Switch between REPL and a .py file; note what changes. | Reference: when to use each Python environment. |
| **CHALLENGER** | Show output only. "Write the Python that produced this output." | "Before I run — predict what `print(2 + 3 * 4)` outputs." | Live debugging: I'll give you code with a bug — run it, read the error, fix it. | Show code, ask learner to predict output *type* and *value*. |
| **COACH** | Show, quiz: "which function produces output? What does `type(42)` return?" | 5-cell prediction drill. | Timed: write 5 expressions, predict each output, verify. | Reference: Python built-ins used in this lesson. |
| **STORYTELLER** | "The REPL is like a conversation. You say something, Python replies." | Full conversation metaphor. | "Have a 5-line conversation with Python." | Annotated conversation transcript. |

## Slots + Beats + HTML
```json
{
  "id":"d-39","lessons":["L041","L042","L043","L044","L045","L046","L047","L048","L049","L050","L051","L052","L053","L054","L055","L056","L057","L058","L059","L060"],
  "slots":{
    "code_1":{"type":"text","default":"print('Hello, CodeLaunch!')"},
    "out_1": {"type":"text","default":"Hello, CodeLaunch!"},
    "code_2":{"type":"text","default":"2 + 3 * 4"},
    "out_2": {"type":"text","default":"14"},
    "code_3":{"type":"text","default":"type([1,2,3])"},
    "out_3": {"type":"text","default":"<class 'list'>"},
    "venv_prompt":{"type":"text","default":"(.venv)"}
  }
}
```
```json
{"beats":[
  {"i":0,"el":"#d39-venv","say":"The (.venv) prefix in the terminal prompt confirms the virtual environment is active. Packages you install go here, not into the system Python."},
  {"i":1,"el":"#d39-cell1","say":"Each notebook cell is an independent unit. You type code and run it. The output appears directly below."},
  {"i":2,"el":"#d39-cell2","say":"An expression without print() shows its value as the cell output — no print needed."},
  {"i":3,"el":"#d39-cell3","say":"Python's type() function reveals what kind of object you're looking at. This is how you investigate unfamiliar data."}
]}
```

```html
<template id="d39">
<div class="dz-frame" data-design="d-39">

  <!-- Terminal venv prompt (beat 0) -->
  <div id="d39-venv" class="d39-venv rv" style="--i:0"
       aria-label="Virtual environment prompt">
    <div class="d39-term-line">
      <span class="d39-venv-badge" data-slot="venv_prompt">(.venv)</span>
      <span class="d39-prompt">$ </span>
      <span class="syn-str">python</span>
    </div>
    <div class="d39-hint">The (.venv) prefix confirms: packages install into this project only.</div>
  </div>

  <!-- Cells -->
  <div class="d39-notebook">

    <!-- Cell 1 (beat 1) -->
    <div id="d39-cell1" class="d39-cell rv" style="--i:1"
         aria-label="Python cell 1">
      <div class="d39-cell-header">
        <span class="d39-in-num">In [1]:</span>
      </div>
      <div class="d39-code-area">
        <code data-slot="code_1">print('Hello, CodeLaunch!')</code>
      </div>
      <div class="d39-output">
        <span class="d39-out-label">Out:</span>
        <span class="d39-out-text" data-slot="out_1">Hello, CodeLaunch!</span>
      </div>
    </div>

    <!-- Cell 2 (beat 2) -->
    <div id="d39-cell2" class="d39-cell rv" style="--i:2"
         aria-label="Python cell 2 — expression">
      <div class="d39-cell-header">
        <span class="d39-in-num">In [2]:</span>
        <span class="d39-hint">Expression — no print needed</span>
      </div>
      <div class="d39-code-area">
        <code data-slot="code_2">2 + 3 * 4</code>
      </div>
      <div class="d39-output d39-output-val">
        <span class="d39-out-label">Out [2]:</span>
        <span class="d39-out-num syn-num" data-slot="out_2">14</span>
      </div>
    </div>

    <!-- Cell 3 (beat 3) -->
    <div id="d39-cell3" class="d39-cell rv" style="--i:3"
         aria-label="Python cell 3 — type()">
      <div class="d39-cell-header">
        <span class="d39-in-num">In [3]:</span>
        <span class="d39-hint">type() — investigate objects</span>
      </div>
      <div class="d39-code-area">
        <code data-slot="code_3">type([1,2,3])</code>
      </div>
      <div class="d39-output">
        <span class="d39-out-label">Out [3]:</span>
        <span class="d39-out-text d39-type-out" data-slot="out_3">&lt;class 'list'&gt;</span>
      </div>
    </div>

  </div>

</div>
</template>

<style>
[data-design="d-39"] {
  display:flex; flex-direction:column; gap:16px; padding:32px;
}
.d39-venv {
  background:rgba(0,0,0,.35); border-radius:8px; padding:12px 16px;
}
.d39-term-line { display:flex; align-items:center; gap:8px; font:14px var(--font-mono); }
.d39-venv-badge {
  background:rgba(21,128,61,.25); color:var(--c-green);
  border:1px solid var(--c-green); border-radius:4px;
  padding:1px 6px; font:700 13px var(--font-mono);
}
.d39-prompt { color:var(--acc); }
.d39-hint   { font:11px var(--font-ui); color:#9AA0A6; margin-top:4px; }

.d39-notebook { display:flex; flex-direction:column; gap:12px; }
.d39-cell {
  background:rgba(255,255,255,.04);
  border:1px solid rgba(255,255,255,.12);
  border-radius:8px; overflow:hidden;
}
.d39-cell-header {
  background:rgba(255,255,255,.03);
  display:flex; align-items:center; gap:10px;
  padding:6px 12px;
  border-bottom:1px solid rgba(255,255,255,.08);
}
.d39-in-num { font:700 13px var(--font-mono); color:var(--c-blue); }
.d39-code-area { padding:10px 14px; font:14px var(--font-mono); color:#D4D4D4; }
.d39-output {
  background:rgba(21,128,61,.05);
  border-top:1px solid rgba(255,255,255,.06);
  padding:8px 14px;
  display:flex; align-items:center; gap:10px;
  font:14px var(--font-mono);
}
.d39-output-val { background:rgba(31,95,191,.05); }
.d39-out-label  { font:700 12px var(--font-mono); color:#9AA0A6; }
.d39-out-text   { color:var(--c-green); }
.d39-out-num    { color:var(--syn-num, #B5CEA8); }
.d39-type-out   { color:var(--c-purple); }
</style>
```

---

# D-40 · STRING SLICE RULER

## Learner × Teacher matrix

| | VISUAL | AUDITORY | KINESTHETIC | READING |
|---|---|---|---|---|
| **GUIDE** | "Above the string is a ruler. Each character sits at an index. The window slides to show which characters `[2:7]` selects." | "Two-colon-seven means: start at position 2, stop before position 7. Count the characters it selects." | "Move the window yourself — what does `[0:4]` give you?" | Every index shown above and below; both positive and negative rulers. |
| **MAPPER** | "Slicing is the same concept in lists — `my_list[1:3]` gives you two elements starting at index 1." | "Positive indices count from the left. Negative indices count from the right. They're the same positions, two ways of naming them." | "Find the last 3 characters using a negative index." | Reference table: slice patterns and what each returns. |
| **CHALLENGER** | "Write the slice that gives you 'Launch'." | "Before I show the window — which indices bound the word 'Launch'?" | Provide 5 target substrings; write the slice for each. | Show result only; learner writes the slice. |
| **COACH** | Show, quiz: 5 slices. | Rapid-fire: 5 slice expressions, predict the result. | Timed: 5 slices in 90 seconds. | Reference: slice syntax `[start:stop:step]`. |
| **STORYTELLER** | "String slicing is like highlighting text in a document — you pick the first character and the last character, and everything in between is selected." | Full highlight analogy. | "Highlight 'Code' using only the ruler." | Annotated highlight metaphor. |

## Slots + Beats + HTML
```json
{
  "id":"d-40","lessons":["L048"],
  "slots":{
    "text":        {"type":"text","default":"CodeLaunch"},
    "slice_start": {"type":"text","default":"2"},
    "slice_end":   {"type":"text","default":"7"},
    "slice_result":{"type":"text","default":"deLau"}
  }
}
```
```json
{"beats":[
  {"i":0,"el":"#d40-string","say":"Every character in a Python string has an index. Counting starts at zero from the left."},
  {"i":1,"el":"#d40-ruler-neg","say":"Negative indices count from the right: minus-one is the last character, minus-two is second-to-last."},
  {"i":2,"el":"#d40-window","say":"A slice selects a range. Square bracket two colon seven means: start at index 2, stop before index 7."},
  {"i":3,"el":"#d40-result","say":"The result is the five characters between those positions."}
]}
```

```html
<template id="d40">
<div class="dz-frame" data-design="d-40">

  <div class="d40-wrap">

    <!-- Positive ruler (beat 0) -->
    <div id="d40-string" class="d40-ruler-row rv" style="--i:0"
         aria-label="Positive index ruler">
      <div class="d40-ruler d40-ruler-pos" id="d40-pos-ruler">
        <!-- Injected by engine from slots.text: one span per char -->
        <span class="d40-idx">0</span><span class="d40-idx">1</span>
        <span class="d40-idx d40-idx-sel">2</span><span class="d40-idx d40-idx-sel">3</span>
        <span class="d40-idx d40-idx-sel">4</span><span class="d40-idx d40-idx-sel">5</span>
        <span class="d40-idx d40-idx-sel">6</span><span class="d40-idx">7</span>
        <span class="d40-idx">8</span><span class="d40-idx">9</span>
      </div>
      <!-- String characters -->
      <div class="d40-chars" id="d40-chars">
        <span class="d40-ch">C</span><span class="d40-ch">o</span>
        <span class="d40-ch d40-ch-sel">d</span><span class="d40-ch d40-ch-sel">e</span>
        <span class="d40-ch d40-ch-sel">L</span><span class="d40-ch d40-ch-sel">a</span>
        <span class="d40-ch d40-ch-sel">u</span><span class="d40-ch">n</span>
        <span class="d40-ch">c</span><span class="d40-ch">h</span>
      </div>
    </div>

    <!-- Negative ruler (beat 1) -->
    <div id="d40-ruler-neg" class="d40-ruler-row rv" style="--i:1"
         aria-label="Negative index ruler">
      <div class="d40-ruler d40-ruler-neg">
        <span class="d40-idx d40-idx-neg">-10</span>
        <span class="d40-idx d40-idx-neg">-9</span>
        <span class="d40-idx d40-idx-neg">-8</span>
        <span class="d40-idx d40-idx-neg">-7</span>
        <span class="d40-idx d40-idx-neg">-6</span>
        <span class="d40-idx d40-idx-neg">-5</span>
        <span class="d40-idx d40-idx-neg">-4</span>
        <span class="d40-idx d40-idx-neg">-3</span>
        <span class="d40-idx d40-idx-neg">-2</span>
        <span class="d40-idx d40-idx-neg">-1</span>
      </div>
    </div>

    <!-- Slice window (beat 2) -->
    <div id="d40-window" class="d40-window-row rv" style="--i:2"
         aria-label="Slice window">
      <div class="d40-window-bracket">
        <div class="d40-window-line"></div>
        <span class="d40-window-label">[<span data-slot="slice_start">2</span>:<span data-slot="slice_end">7</span>]</span>
      </div>
    </div>

    <!-- Result (beat 3) -->
    <div id="d40-result" class="d40-result rv" style="--i:3"
         aria-label="Slice result">
      <code>"<span data-slot="text">CodeLaunch</span>"[<span data-slot="slice_start">2</span>:<span data-slot="slice_end">7</span>]</code>
      <span class="d40-eq">→</span>
      <span class="d40-res-val">"<span data-slot="slice_result">deLau</span>"</span>
    </div>

  </div>

</div>
</template>

<style>
[data-design="d-40"] {
  display:flex; align-items:center; justify-content:center; padding:36px;
}
.d40-wrap { display:flex; flex-direction:column; gap:8px; align-items:center; }

.d40-ruler-row { display:flex; flex-direction:column; align-items:flex-start; }
.d40-ruler {
  display:flex; gap:0;
}
.d40-idx {
  width:48px; text-align:center;
  font:700 13px var(--font-mono); color:#9AA0A6;
  padding:3px 0;
}
.d40-idx-sel { color:var(--c-amber); background:rgba(242,184,75,.12); border-radius:4px; }
.d40-idx-neg { color:var(--c-purple); font-size:11px; }

.d40-chars { display:flex; gap:0; }
.d40-ch {
  width:48px; text-align:center;
  font:700 32px var(--font-mono); color:#D4D4D4;
  padding:4px 0;
  border: 2px solid transparent;
  border-radius:4px;
}
.d40-ch-sel {
  color:var(--acc); background:rgba(242,184,75,.1);
  border-color:var(--c-amber);
}

.d40-window-row { width:100%; }
.d40-window-bracket {
  display:flex; flex-direction:column; align-items:center;
  margin-left:calc(48px * 2); /* align to index 2 */
  width:calc(48px * 5); /* span 5 chars */
}
.d40-window-line {
  width:100%; height:2px; background:var(--c-amber);
  position:relative;
}
.d40-window-label { font:700 16px var(--font-mono); color:var(--c-amber); margin-top:3px; }

.d40-result {
  display:flex; align-items:center; gap:14px; margin-top:16px;
  background:rgba(242,184,75,.08); border:1.5px solid var(--c-amber);
  border-radius:10px; padding:12px 24px;
}
.d40-result code { font:700 16px var(--font-mono); color:#D4D4D4; }
.d40-eq  { font:700 20px var(--font-ui); color:rgba(255,255,255,.4); }
.d40-res-val { font:700 24px var(--font-mono); color:var(--c-green); }
</style>
```

---

# D-41 · TRY / EXCEPT / FINALLY DUAL PATH

## Learner × Teacher matrix + Slots + Beats + HTML

| | VISUAL | AUDITORY | KINESTHETIC | READING |
|---|---|---|---|---|
| **GUIDE** | "Green arrow follows the code that works. Red arrow jumps to except if anything raises. Yellow finally runs regardless — always." | "Three clauses: try, except, finally. Try runs the risky code. Except handles failure. Finally cleans up." | "Force a ZeroDivisionError — watch which path runs." | Every path labelled; finally block highlighted with 'ALWAYS' badge. |
| **CHALLENGER** | "What happens if line 2 raises but line 3 would not?" | "Before I show it: if `open()` raises FileNotFoundError, which lines run?" | "Make line 2 safe and line 3 raise. Which path now?" | Show code only; trace the paths in writing. |
| **COACH** | Quiz: "which block handles a network error? What runs when no error occurs?" | Rapid-fire: 5 scenarios, which path? | Build 3 try/except blocks for 3 different error types. | Reference: Python exception hierarchy. |

```json
{"id":"d-41","lessons":["L051","L035"],"slots":{"risky_code":{"type":"text","default":"result = 10 / number"},"except_type":{"type":"text","default":"ZeroDivisionError"},"except_action":{"type":"text","default":"print('Cannot divide by zero')"},"finally_action":{"type":"text","default":"print('Done')"}}}
```
```json
{"beats":[
  {"i":0,"el":"#d41-try","say":"The try block runs the risky code. If no exception is raised, the success path continues to completion."},
  {"i":1,"el":"#d41-path-ok","say":"Success path — green. All try lines ran without error. Finally runs at the end."},
  {"i":2,"el":"#d41-except","say":"If any line in try raises an exception, Python immediately jumps to except. The remaining try lines do not run."},
  {"i":3,"el":"#d41-path-err","say":"Error path — red. The except block handles the failure."},
  {"i":4,"el":"#d41-finally","say":"Finally always runs — after the success path and after the error path. Use it for cleanup: close files, release connections."}
]}
```

```html
<template id="d41">
<div class="dz-frame" data-design="d-41">

  <div class="d41-flow">

    <!-- TRY block (beat 0) -->
    <div id="d41-try" class="d41-block d41-try rv" style="--i:0">
      <div class="d41-block-kw">try:</div>
      <div class="d41-block-code">
        <div class="d41-cl"><span class="d41-linenum">1</span><code>file = open('data.csv')</code></div>
        <div class="d41-cl"><span class="d41-linenum">2</span><code data-slot="risky_code">result = 10 / number</code></div>
        <div class="d41-cl"><span class="d41-linenum">3</span><code>process(result)</code></div>
      </div>
    </div>

    <!-- Fork -->
    <div class="d41-fork">

      <!-- Success path (beat 1) -->
      <div id="d41-path-ok" class="d41-path rv" style="--i:1" aria-label="Success path">
        <div class="d41-path-arrow d41-ok-arrow">↓ no error</div>
        <div class="d41-path-label d41-pl-green">continues…</div>
      </div>

      <!-- Error path (beat 2-3) -->
      <div class="d41-path">
        <div class="d41-path-arrow d41-err-arrow rv" style="--i:2">↓ error !</div>
        <div id="d41-except" class="d41-block d41-except rv" style="--i:2">
          <div class="d41-block-kw">except <code data-slot="except_type">ZeroDivisionError</code>:</div>
          <div class="d41-block-code">
            <code data-slot="except_action">print('Cannot divide by zero')</code>
          </div>
        </div>
        <div id="d41-path-err" class="d41-path-label d41-pl-red rv" style="--i:3">lines 2-3 did NOT run</div>
      </div>
    </div>

    <!-- FINALLY (beat 4) -->
    <div id="d41-finally" class="d41-block d41-finally rv" style="--i:4">
      <div class="d41-block-kw d41-kw-amber">finally: <span class="d41-always">ALWAYS runs</span></div>
      <div class="d41-block-code">
        <code data-slot="finally_action">print('Done')</code>
      </div>
    </div>

  </div>

</div>
</template>

<style>
[data-design="d-41"] {
  display:flex; align-items:center; justify-content:center; padding:36px;
}
.d41-flow { display:flex; flex-direction:column; gap:12px; width:100%; max-width:800px; }

.d41-block {
  border-radius:10px; padding:12px 18px;
}
.d41-try    { background:rgba(31,95,191,.08); border:2px solid var(--c-blue); }
.d41-except { background:rgba(185,28,28,.08); border:2px solid var(--c-red); }
.d41-finally{ background:rgba(242,184,75,.08); border:2px solid var(--c-amber); }

.d41-block-kw   { font:700 14px var(--font-mono); color:var(--syn-kw); margin-bottom:6px; }
.d41-kw-amber   { color:var(--c-amber); }
.d41-block-code { font:13px var(--font-mono); color:#D4D4D4;
                  display:flex; flex-direction:column; gap:2px; padding-left:16px; }
.d41-cl { display:flex; gap:8px; }
.d41-linenum { color:#9AA0A6; min-width:16px; }
.d41-always { font:700 11px var(--font-ui); color:var(--c-amber);
              background:rgba(242,184,75,.18); border-radius:4px; padding:1px 8px; margin-left:8px; }

.d41-fork { display:flex; gap:40px; align-items:flex-start; }
.d41-path { display:flex; flex-direction:column; gap:8px; }
.d41-path-arrow { font:700 13px var(--font-ui); }
.d41-ok-arrow   { color:var(--c-green); }
.d41-err-arrow  { color:var(--c-red); }
.d41-path-label { font:12px var(--font-ui); padding:4px 10px; border-radius:4px; }
.d41-pl-green   { color:var(--c-green); background:rgba(21,128,61,.1); }
.d41-pl-red     { color:var(--c-red);   background:rgba(185,28,28,.1); }
</style>
```
