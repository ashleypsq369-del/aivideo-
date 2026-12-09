# PART 5 — PROGRAMMING CORE
## D-15 to D-23 + D-26, D-53, D-57, D-58: Variables, control flow, functions, arrays, objects, async
*Lessons: L021–L038 | CL02 — JavaScript Programming*

---

# D-15 · VARIABLE BOX FARM

## Teaching purpose
Variables are the foundational abstraction. The box metaphor makes them physical: a labelled container holding a typed value. `const` locks the box; `let` lets you swap the contents.

## Learner × Teacher matrix

| | VISUAL | AUDITORY | KINESTHETIC | READING |
|---|---|---|---|---|
| **GUIDE** | Each box pops in with its label and type chip, one per beat. "This box is called age. It holds the number 25." | "A variable is a labelled box. The label is the name. What's inside is the value." | Declare a variable in the console (D-21), then change it, watch the box value flip. | Every box: name label + type chip + 1-line definition of that type. |
| **MAPPER** | "Every programming concept you meet — arrays, objects, functions — is a form of labelled storage. It starts here." | "Think of a locker: const locks it, let leaves it unlockable." | "Open the console. Type each declaration. Run it. Observe." | Reference table: `const` vs `let` vs `var` — 3 columns, 4 rows. |
| **CHALLENGER** | Show empty boxes with labels only. "What type does each hold? What would break if you used const for a counter?" | "Before I show the type — what type would you choose for a user's age?" | "Declare a const, then try to reassign it. Read the error." | Show only the code; learner identifies type for each variable. |
| **COACH** | Show, quiz 5 variables: "const or let? What type?" | Rapid-fire: "name + type from memory for each of the 5 boxes." | Drill: declare 5 variables of different types in 90 seconds, then run. | Cheat sheet: 6 primitive types + when to use const vs let. |
| **STORYTELLER** | "In a school register, each student has a row — a name (the label) and their score (the value). Variables are your program's register." | "Every piece of information your program needs lives in a named box — your program's memory." | — | Annotated register metaphor. |

## Slots
```json
{
  "id":"d-15","lessons":["L021","L042"],
  "slots":{
    "var_1_name": {"type":"text","default":"age"},
    "var_1_val":  {"type":"text","default":"25"},
    "var_1_type": {"type":"text","default":"number"},
    "var_2_name": {"type":"text","default":"name"},
    "var_2_val":  {"type":"text","default":"Alex"},
    "var_3_name": {"type":"text","default":"isActive"},
    "var_3_val":  {"type":"text","default":"true"}
  }
}
```

## Beats
```json
{"beats":[
  {"i":0,"el":"#d15-box-num","say":"A variable is a named container for a value. Here, age holds the number 25."},
  {"i":1,"el":"#d15-box-str","say":"This variable holds a string — text wrapped in quotes."},
  {"i":2,"el":"#d15-box-bool","say":"A boolean holds only two values — true or false."},
  {"i":3,"el":"#d15-const","say":"const means the variable cannot be reassigned. The box is locked. Use it for values that should never change."},
  {"i":4,"el":"#d15-let","say":"let allows reassignment. The age variable can flip from 25 to 26 — the label stays, only the contents change."},
  {"i":5,"el":"#d15-flip","say":"Watch: the value inside the let variable updates. The variable name stays the same."}
]}
```

## HTML fragment
```html
<template id="d15">
<div class="dz-frame" data-design="d-15">

  <div class="d15-boxes">

    <!-- Number box (beat 0) -->
    <div id="d15-box-num" class="d15-box rv" style="--i:0" aria-label="number variable">
      <div class="d15-box-top">
        <span class="d15-box-var-kw">const</span>
        <span class="d15-box-name" data-slot="var_1_name">age</span>
        <span class="d15-box-eq">=</span>
      </div>
      <div class="d15-box-value d15-val-num" data-slot="var_1_val">25</div>
      <span class="d15-type-chip d15-tc-num" data-slot="var_1_type">number</span>
    </div>

    <!-- String box (beat 1) -->
    <div id="d15-box-str" class="d15-box rv" style="--i:1" aria-label="string variable">
      <div class="d15-box-top">
        <span class="d15-box-var-kw">const</span>
        <span class="d15-box-name" data-slot="var_2_name">name</span>
        <span class="d15-box-eq">=</span>
      </div>
      <div class="d15-box-value d15-val-str">"<span data-slot="var_2_val">Alex</span>"</div>
      <span class="d15-type-chip d15-tc-str">string</span>
    </div>

    <!-- Boolean box (beat 2) -->
    <div id="d15-box-bool" class="d15-box rv" style="--i:2" aria-label="boolean variable">
      <div class="d15-box-top">
        <span class="d15-box-var-kw">let</span>
        <span class="d15-box-name" data-slot="var_3_name">isActive</span>
        <span class="d15-box-eq">=</span>
      </div>
      <div class="d15-box-value d15-val-bool" data-slot="var_3_val">true</div>
      <span class="d15-type-chip d15-tc-bool">boolean</span>
    </div>

  </div>

  <!-- const vs let labels (beats 3-4) -->
  <div class="d15-badges">
    <div id="d15-const" class="d15-badge d15-const rv" style="--i:3">
      <span class="d15-lock">🔒</span>
      <div>
        <code>const</code>
        <div class="d15-badge-desc">cannot reassign — use by default</div>
      </div>
    </div>
    <div id="d15-let" class="d15-badge d15-let rv" style="--i:4">
      <span class="d15-lock">🔓</span>
      <div>
        <code>let</code>
        <div class="d15-badge-desc">can reassign — use for counters, state</div>
      </div>
    </div>
  </div>

  <!-- Flip animation (beat 5) -->
  <div id="d15-flip" class="d15-flip-demo rv" style="--i:5">
    <div class="d15-flip-eq">
      <code>age = 26</code>
      <span class="d15-flip-arrow">→</span>
      <div class="d15-flip-box">
        <div class="d15-box-name">age</div>
        <div class="d15-flip-val">26</div>
      </div>
    </div>
    <div class="d15-flip-note">The label stays — only the value changes.</div>
  </div>

</div>
</template>

<style>
[data-design="d-15"] {
  display: flex;
  flex-direction: column;
  align-items: center;
  gap: 28px;
  padding: 36px;
}

.d15-boxes { display: flex; gap: 28px; }
.d15-box {
  width: 180px; min-height: 150px;
  background: rgba(255,255,255,.05);
  border: 2px solid rgba(255,255,255,.18);
  border-radius: 14px;
  padding: 16px;
  display: flex; flex-direction: column; align-items: center; gap: 8px;
  position: relative;
}

.d15-box-top { display: flex; align-items: baseline; gap: 5px; }
.d15-box-var-kw { font: 700 12px var(--font-mono); color: var(--syn-kw); }
.d15-box-name   { font: 700 14px var(--font-mono); color: var(--acc); }
.d15-box-eq     { font: 700 14px var(--font-mono); color: #D4D4D4; }

.d15-box-value { font: 700 36px var(--font-mono); padding: 8px 0; }
.d15-val-num  { color: var(--syn-num, #B5CEA8); }
.d15-val-str  { color: var(--syn-str); font-size: 26px; }
.d15-val-bool { color: var(--syn-kw); }

.d15-type-chip {
  position: absolute; bottom: 8px; right: 8px;
  padding: 2px 8px; border-radius: 20px;
  font: 700 10px var(--font-mono);
  color: #fff;
}
.d15-tc-num  { background: var(--c-teal); }
.d15-tc-str  { background: var(--c-amber); }
.d15-tc-bool { background: var(--c-blue); }

/* const/let badges */
.d15-badges { display: flex; gap: 24px; }
.d15-badge {
  display: flex; align-items: center; gap: 10px;
  padding: 10px 18px; border-radius: 10px;
}
.d15-const { background: rgba(185,28,28,.12); border: 1.5px solid var(--c-red); }
.d15-let   { background: rgba(21,128,61,.12);  border: 1.5px solid var(--c-green); }
.d15-lock  { font-size: 22px; }
.d15-badge code { font: 700 14px var(--font-mono); color: var(--acc); }
.d15-badge-desc { font: 11px var(--font-ui); color: #9AA0A6; }

/* Flip */
.d15-flip-demo {
  background: rgba(242,184,75,.08);
  border: 1.5px solid var(--c-amber);
  border-radius: 10px;
  padding: 14px 24px;
  display: flex; flex-direction: column; align-items: center; gap: 8px;
}
.d15-flip-eq {
  display: flex; align-items: center; gap: 14px;
}
.d15-flip-eq code { font: 700 15px var(--font-mono); color: var(--acc); }
.d15-flip-arrow   { font: 700 20px var(--font-ui); color: var(--acc); }
.d15-flip-box {
  background: rgba(255,255,255,.08); border-radius: 8px;
  padding: 8px 16px; text-align: center;
}
.d15-flip-val { font: 700 28px var(--font-mono); color: var(--c-green); }
.d15-flip-note { font: 11px var(--font-ui); color: #9AA0A6; }
</style>
```

---

# D-16 · DECISION FORK (If/Else Flowchart)

## Learner × Teacher matrix

| | VISUAL | AUDITORY | KINESTHETIC | READING |
|---|---|---|---|---|
| **GUIDE** | Diamond revealed first, then YES path, then NO path, then rejoin. | "The question is the diamond. If the answer is yes, we go this way. If no, we go that way." | "You are the runtime. I'll give you a value — trace the path." | Every path labelled YES/NO, every box has its code. |
| **MAPPER** | "Every condition you ever write — if, while, ternary — collapses to this diamond." | "The fork is the fundamental pattern. It appears in every language." | Modify the condition: `age >= 21` — which path changes? | Truthiness panel appears simultaneously as a reference. |
| **CHALLENGER** | Show code only. "Draw the flowchart." | "Before I show the diagram — say what happens when age is 15." | Provide 5 test values; trace each through the fork by hand. | Show the fork without YES/NO labels; learner adds them. |
| **COACH** | Show, quiz: "which path runs when age is 0? When age is 18? When age is 100?" | 5-scenario drill: "which path?" | Timed: 5 conditions, predict output, then verify in console. | Cheat sheet: truthy/falsy complete reference. |
| **STORYTELLER** | "Every if statement is a crossroads. The condition is the sign. You take one road." | "The computer never hesitates at the crossroads. It evaluates and chooses instantly." | — | Crossroads metaphor annotated. |

## Slots
```json
{
  "id":"d-16","lessons":["L022","L043","L051"],
  "slots":{
    "condition":  {"type":"text","default":"age >= 18"},
    "yes_action": {"type":"text","default":"grantAccess()"},
    "no_action":  {"type":"text","default":"denyAccess()"}
  }
}
```

## Beats
```json
{"beats":[
  {"i":0,"el":"#d16-diamond","say":"The if statement evaluates one condition — a question that is either true or false."},
  {"i":1,"el":"#d16-yes","say":"When the condition is true, the YES path runs. Only this block executes."},
  {"i":2,"el":"#d16-no","say":"When the condition is false, the NO path runs instead. The two paths are mutually exclusive."},
  {"i":3,"el":"#d16-rejoin","say":"Both paths rejoin — code after the if-else block runs regardless of which path was taken."},
  {"i":4,"el":"#d16-truthy","say":"JavaScript evaluates conditions using truthiness. Zero, empty string, null, undefined, and NaN are all falsy. Almost everything else is truthy."}
]}
```

## HTML fragment
```html
<template id="d16">
<div class="dz-frame" data-design="d-16">

  <div class="d16-flow">

    <!-- Entry arrow -->
    <div class="d16-entry-arrow">↓</div>

    <!-- Diamond (beat 0) -->
    <div id="d16-diamond" class="d16-diamond rv" style="--i:0"
         role="img" aria-label="Condition decision diamond">
      <div class="d16-diamond-inner">
        <code data-slot="condition">age >= 18</code>
        <span class="d16-q">?</span>
      </div>
    </div>

    <!-- YES / NO labels -->
    <div class="d16-fork-labels">
      <span class="d16-yes-label rv" style="--i:1">YES ✓</span>
      <span class="d16-no-label rv" style="--i:2">NO ✗</span>
    </div>

    <!-- Branches -->
    <div class="d16-branches">

      <!-- YES branch (beat 1) -->
      <div id="d16-yes" class="d16-branch d16-branch-yes rv" style="--i:1">
        <div class="d16-action d16-action-yes">
          <code data-slot="yes_action">grantAccess()</code>
        </div>
      </div>

      <!-- Space in between -->
      <div class="d16-branch-gap"></div>

      <!-- NO branch (beat 2) -->
      <div id="d16-no" class="d16-branch d16-branch-no rv" style="--i:2">
        <div class="d16-action d16-action-no">
          <code data-slot="no_action">denyAccess()</code>
        </div>
      </div>

    </div>

    <!-- Rejoin (beat 3) -->
    <div id="d16-rejoin" class="d16-rejoin rv" style="--i:3">
      <div class="d16-rejoin-arrow">↓&nbsp;&nbsp;&nbsp;&nbsp;&nbsp;&nbsp;&nbsp;↓</div>
      <div class="d16-rejoin-box">continues after if/else</div>
    </div>

  </div>

  <!-- Truthiness panel (beat 4) -->
  <div id="d16-truthy" class="d16-truthy-panel rv" style="--i:4"
       aria-label="Truthy and falsy values">
    <div class="d16-truthy-title">JavaScript truthiness</div>
    <div class="d16-truthy-cols">
      <div class="d16-tcol">
        <div class="d16-tcol-h d16-th-green">Truthy</div>
        <code>1  "hello"  []  {}  true</code>
      </div>
      <div class="d16-tcol">
        <div class="d16-tcol-h d16-th-red">Falsy</div>
        <code>0  ""  null  undefined  NaN  false</code>
      </div>
    </div>
  </div>

</div>
</template>

<style>
[data-design="d-16"] {
  display: flex;
  align-items: center;
  justify-content: center;
  gap: 40px;
  padding: 36px;
}

.d16-flow {
  display: flex;
  flex-direction: column;
  align-items: center;
  gap: 8px;
}

.d16-entry-arrow { font: 700 24px var(--font-ui); color: rgba(255,255,255,.4); }

/* Diamond */
.d16-diamond {
  width: 200px; height: 100px;
  background: rgba(242,184,75,.12);
  border: 2.5px solid var(--c-amber);
  transform: rotate(45deg) scale(.9);
  border-radius: 8px;
  display: flex; align-items: center; justify-content: center;
}
.d16-diamond-inner {
  transform: rotate(-45deg);
  display: flex; flex-direction: column; align-items: center; gap: 2px;
  text-align: center;
}
.d16-diamond-inner code { font: 700 14px var(--font-mono); color: var(--acc); }
.d16-q { font: 700 16px var(--font-ui); color: var(--acc); }

/* Fork labels */
.d16-fork-labels {
  display: flex; justify-content: space-between;
  width: 320px; padding: 0 40px;
}
.d16-yes-label { font: 700 13px var(--font-ui); color: var(--c-green); }
.d16-no-label  { font: 700 13px var(--font-ui); color: var(--c-red); }

/* Branches */
.d16-branches { display: flex; gap: 60px; }
.d16-branch { display: flex; flex-direction: column; align-items: center; }
.d16-branch-gap { width: 60px; }

.d16-action {
  padding: 14px 20px;
  border-radius: 10px;
  min-width: 140px; text-align: center;
}
.d16-action code { font: 700 14px var(--font-mono); }
.d16-action-yes { background: rgba(21,128,61,.15); border: 2px solid var(--c-green); }
.d16-action-yes code { color: var(--c-green); }
.d16-action-no  { background: rgba(185,28,28,.15); border: 2px solid var(--c-red); }
.d16-action-no code  { color: var(--c-red); }

/* Rejoin */
.d16-rejoin { display: flex; flex-direction: column; align-items: center; gap: 4px; }
.d16-rejoin-arrow { font: 700 18px var(--font-ui); color: rgba(255,255,255,.3); letter-spacing: 20px; }
.d16-rejoin-box {
  padding: 8px 20px;
  background: rgba(255,255,255,.04);
  border: 1px solid rgba(255,255,255,.12);
  border-radius: 8px;
  font: 13px var(--font-ui); color: #9AA0A6;
}

/* Truthiness */
.d16-truthy-panel {
  background: rgba(255,255,255,.04);
  border: 1px solid rgba(255,255,255,.12);
  border-radius: 12px;
  padding: 18px;
  min-width: 260px;
}
.d16-truthy-title {
  font: 700 12px var(--font-ui); color: var(--acc);
  text-transform: uppercase; margin-bottom: 10px;
}
.d16-truthy-cols { display: flex; flex-direction: column; gap: 8px; }
.d16-tcol { display: flex; flex-direction: column; gap: 4px; }
.d16-tcol-h { font: 700 11px var(--font-ui); padding: 2px 8px; border-radius: 4px; display:inline-block; margin-bottom:2px; }
.d16-th-green { background: rgba(21,128,61,.2); color: var(--c-green); }
.d16-th-red   { background: rgba(185,28,28,.2); color: var(--c-red); }
.d16-tcol code { font: 12px var(--font-mono); color: #D4D4D4; padding-left: 4px; }
</style>
```

---

# D-17 · LOOP EXECUTION CYCLE WITH EXIT

## Learner × Teacher matrix

| | VISUAL | AUDITORY | KINESTHETIC | READING |
|---|---|---|---|---|
| **GUIDE** | Each station pops in with its code label. The counter badge animates. "First initialise — i=0. Test — is i less than 3? Yes. Run the body. Update — i is now 1. Test again." | "Four stations: init once, test before every pass, body is the work, update advances the counter." | Predict: "how many times does the body run when i < 5?" before seeing the counter. | Every station labelled with the for-loop syntax it corresponds to. |
| **MAPPER** | "Every loop — for, while, for-of — has these same four concerns. The only difference is which one you write explicitly." | "while loops have no init and no update — you write them manually. for loops make all four explicit." | Convert the for loop to a while loop — the diagram stays identical. | Reference table: for / while / for-of with the four concerns shown for each. |
| **CHALLENGER** | Show init and body only. "What two stations are missing that prevent an infinite loop?" | "Without the update station — what happens?" | Remove the update line in real code, observe the browser tab freeze. | Show the loop without the exit branch; learner draws it in. |
| **COACH** | Show, quiz: "how many iterations when condition is `i < 10, i starts at 2, i += 3`?" | Rapid-fire: 5 loops, predict the iteration count. | Build 3 loops producing specific outputs in 3 minutes. | Loop trace table: i value → condition result → runs/exits. |
| **STORYTELLER** | "A loop is a roundabout. Init is the on-ramp. Test is the exit sign. Body is driving the circle. Update moves the sign post. Without the exit sign — infinite roundabout." | Full roundabout analogy. | "Drive the roundabout yourself — count your laps." | Annotated roundabout diagram. |

## Slots + Beats + HTML fragment
```json
{
  "id":"d-17","lessons":["L023","L043"],
  "slots":{
    "init":      {"type":"text","default":"let i = 0"},
    "condition": {"type":"text","default":"i < 3"},
    "update":    {"type":"text","default":"i++"},
    "body":      {"type":"text","default":"console.log(i)"}
  }
}
```
```json
{"beats":[
  {"i":0,"el":"#d17-init","say":"Initialise once: set the counter variable before the loop starts."},
  {"i":1,"el":"#d17-test","say":"Test before every pass. If the condition is false, the loop exits immediately."},
  {"i":2,"el":"#d17-body","say":"The body runs — this is the work the loop repeats."},
  {"i":3,"el":"#d17-update","say":"Update the counter. Without this, the condition never becomes false and the loop runs forever."},
  {"i":4,"el":"#d17-exit","say":"When the test returns false, execution leaves the loop. Here, that happens when i reaches 3."},
  {"i":5,"el":"#d17-counter","say":"The counter animates through its values: zero, one, two — then exits at three."}
]}
```

```html
<template id="d17">
<div class="dz-frame" data-design="d-17">

  <div class="d17-diagram">

    <!-- INIT (beat 0) -->
    <div id="d17-init" class="d17-node d17-init rv" style="--i:0"
         aria-label="Initialise">
      <span class="d17-label">1 init (once)</span>
      <code data-slot="init">let i = 0</code>
    </div>

    <div class="d17-arrow d17-down">↓</div>

    <!-- TEST (beat 1) -->
    <div class="d17-row">
      <div class="d17-arrow d17-invisible"></div>

      <div id="d17-test" class="d17-diamond rv" style="--i:1"
           aria-label="Test condition">
        <code data-slot="condition">i &lt; 3</code>
        <span class="d17-q">?</span>
      </div>

      <!-- EXIT branch (beat 4) -->
      <div id="d17-exit" class="d17-exit-branch rv" style="--i:4">
        <div class="d17-exit-arrow">NO →</div>
        <div class="d17-exit-box">exit loop</div>
      </div>
    </div>

    <div class="d17-arrow" style="color:var(--c-green)">↓ YES</div>

    <!-- BODY (beat 2) -->
    <div id="d17-body" class="d17-node d17-body rv" style="--i:2"
         aria-label="Loop body">
      <span class="d17-label">3 body (runs each pass)</span>
      <code data-slot="body">console.log(i)</code>
    </div>

    <div class="d17-arrow d17-down">↓</div>

    <!-- UPDATE (beat 3) -->
    <div id="d17-update" class="d17-node d17-update rv" style="--i:3"
         aria-label="Update">
      <span class="d17-label">4 update</span>
      <code data-slot="update">i++</code>
    </div>

    <!-- Back arrow to test -->
    <div class="d17-back-arrow">← back to test</div>

  </div>

  <!-- Counter animation (beat 5) -->
  <div id="d17-counter" class="d17-counter rv" style="--i:5"
       aria-label="Counter animation">
    <div class="d17-counter-title">i value per pass</div>
    <div class="d17-passes">
      <div class="d17-pass">
        <span class="d17-pass-num">i=0</span><span class="chip chip-green" style="font-size:11px">runs</span>
      </div>
      <div class="d17-pass">
        <span class="d17-pass-num">i=1</span><span class="chip chip-green" style="font-size:11px">runs</span>
      </div>
      <div class="d17-pass">
        <span class="d17-pass-num">i=2</span><span class="chip chip-green" style="font-size:11px">runs</span>
      </div>
      <div class="d17-pass d17-exit-pass">
        <span class="d17-pass-num">i=3</span><span class="chip chip-red" style="font-size:11px">exits</span>
      </div>
    </div>
  </div>

</div>
</template>

<style>
[data-design="d-17"] {
  display: flex; align-items: center; justify-content: center;
  gap: 40px; padding: 36px;
}
.d17-diagram { display:flex; flex-direction:column; align-items:center; gap:6px; }
.d17-node {
  padding: 12px 24px; border-radius: 10px;
  display: flex; flex-direction: column; align-items: center; gap: 4px;
  min-width: 200px; text-align: center;
}
.d17-init   { background:rgba(31,95,191,.1);  border:2px solid var(--c-blue); }
.d17-body   { background:rgba(21,128,61,.1);  border:2px solid var(--c-green); }
.d17-update { background:rgba(109,40,217,.1); border:2px solid var(--c-purple); }
.d17-node .d17-label { font:700 11px var(--font-ui); color:var(--acc); }
.d17-node code       { font:14px var(--font-mono); color:#D4D4D4; }

.d17-diamond {
  padding:14px 20px; border-radius:8px;
  background:rgba(242,184,75,.1); border:2px solid var(--c-amber);
  display:flex; flex-direction:column; align-items:center;
  min-width:160px; text-align:center;
}
.d17-diamond code { font:700 14px var(--font-mono); color:var(--acc); }
.d17-q { font:700 14px var(--font-ui); color:var(--acc); }

.d17-row { display:flex; align-items:center; gap:14px; }
.d17-exit-branch { display:flex; align-items:center; gap:8px; }
.d17-exit-arrow  { font:700 13px var(--font-ui); color:var(--c-red); }
.d17-exit-box {
  padding:8px 14px; background:rgba(185,28,28,.1);
  border:1.5px solid var(--c-red); border-radius:8px;
  font:13px var(--font-ui); color:var(--c-red);
}
.d17-invisible { opacity:0; width:80px; }
.d17-arrow { font:700 20px var(--font-ui); color:rgba(255,255,255,.4); }
.d17-down  { }
.d17-back-arrow {
  font:12px var(--font-ui); color:var(--c-purple);
  align-self:flex-end; margin-right:40px;
}

.d17-counter { background:rgba(255,255,255,.04); border:1px solid rgba(255,255,255,.12);
               border-radius:12px; padding:16px; min-width:180px; }
.d17-counter-title { font:700 11px var(--font-ui); color:var(--acc); margin-bottom:8px; text-transform:uppercase; }
.d17-passes { display:flex; flex-direction:column; gap:6px; }
.d17-pass   { display:flex; align-items:center; gap:10px; }
.d17-pass-num { font:700 15px var(--font-mono); color:#D4D4D4; min-width:48px; }
.d17-exit-pass .d17-pass-num { color:var(--c-red); }
</style>
```

---

# D-18 · FUNCTION MACHINE (Input → Process → Output)

## Learner × Teacher matrix

| | VISUAL | AUDITORY | KINESTHETIC | READING |
|---|---|---|---|---|
| **GUIDE** | Left chips appear, then the machine, then output. "These are the inputs. This is the machine — it runs the same process every time. This is the result." | "A function is a machine. You feed it inputs, it does its job, it gives you a result." | Call the function in the console with 3 different input pairs — watch different outputs. | Machine labelled: parameters, body logic, return value. |
| **MAPPER** | "Every function you write is a reusable machine. Build it once, use it everywhere." | "Functions give names to processes — the name says what happens, the body says how." | Write a function that doubles a number; call it 5 times. | Reference: function anatomy — name, parameters, body, return. |
| **CHALLENGER** | Show function call: `add(3,4)`. "What does the machine return?" (before showing output chip) | "Without looking — what does `add(3,4)` return? What does `add(10,5)` return?" | Write 3 functions from verbal descriptions: "multiply two numbers", "greet a user by name", "check if a number is even." | Show function body, hide function name. "Name this function." |
| **COACH** | Show, quiz: 5 function calls, predict outputs. | Rapid-fire: 5 inputs, predict output. | Timed: write 3 functions in 3 minutes. | Reference: parameters vs arguments, return vs console.log. |
| **STORYTELLER** | "A recipe is a function. Ingredients are parameters. The cooking is the body. The finished dish is the return value. The recipe never changes — only the ingredients." | Full recipe analogy narrated. | "Cook the recipe twice with different ingredients." | Annotated recipe metaphor. |

## Slots + Beats + HTML fragment
```json
{
  "id":"d-18","lessons":["L024","L044","L052"],
  "slots":{
    "fn_name":  {"type":"text","default":"add"},
    "params":   {"type":"text","default":"a, b"},
    "process":  {"type":"text","default":"a + b"},
    "input_a":  {"type":"text","default":"a = 3"},
    "input_b":  {"type":"text","default":"b = 4"},
    "output_1": {"type":"text","default":"7"},
    "call_2":   {"type":"text","default":"add(10, 5)"},
    "output_2": {"type":"text","default":"15"}
  }
}
```
```json
{"beats":[
  {"i":0,"el":"#d18-inputs","say":"A function receives inputs called parameters. Here, a and b are the two inputs."},
  {"i":1,"el":"#d18-machine","say":"The function body defines the process — what happens to the inputs. Here it adds them together."},
  {"i":2,"el":"#d18-output","say":"The function returns the result. Every call with these inputs produces this same output."},
  {"i":3,"el":"#d18-reuse","say":"Change the inputs and the same machine gives a different result. That is the power of a reusable function."},
  {"i":4,"el":"#d18-return-hint","say":"Without a return statement, the function produces undefined. Always be explicit about what the function gives back."}
]}
```

```html
<template id="d18">
<div class="dz-frame" data-design="d-18">

  <!-- Call 1 -->
  <div class="d18-call">

    <!-- Inputs (beat 0) -->
    <div id="d18-inputs" class="d18-inputs rv" style="--i:0"
         aria-label="Function inputs">
      <div class="d18-chip-in"><span class="syn-num" data-slot="input_a">a = 3</span></div>
      <div class="d18-chip-in"><span class="syn-num" data-slot="input_b">b = 4</span></div>
      <div class="d18-in-arrow">→</div>
    </div>

    <!-- Machine (beat 1) -->
    <div id="d18-machine" class="d18-machine rv" style="--i:1"
         aria-label="Function body">
      <div class="d18-fn-name" data-slot="fn_name">add</div>
      <div class="d18-fn-params">(<span data-slot="params">a, b</span>)</div>
      <div class="d18-fn-body">
        <code>return <span data-slot="process">a + b</span></code>
      </div>
      <div class="d18-gear">⚙️</div>
    </div>

    <!-- Output (beat 2) -->
    <div class="d18-out-arrow rv" style="--i:1">→</div>
    <div id="d18-output" class="d18-output rv" style="--i:2"
         aria-label="Return value">
      <span class="d18-out-label">returns</span>
      <span class="d18-out-val syn-num" data-slot="output_1">7</span>
    </div>

  </div>

  <!-- Call 2 (beat 3) -->
  <div id="d18-reuse" class="d18-call d18-call2 rv" style="--i:3"
       aria-label="Second function call">
    <div class="d18-call2-code">
      <code data-slot="call_2">add(10, 5)</code>
      <span class="d18-out-arrow">→</span>
      <span class="syn-num d18-out-val" data-slot="output_2">15</span>
    </div>
    <div class="d18-reuse-note">Same machine — different inputs — different result</div>
  </div>

  <!-- Return hint (beat 4) -->
  <div id="d18-return-hint" class="d18-hint rv" style="--i:4">
    <span class="chip chip-red" style="font-size:11px">Without return</span>
    <code>→ undefined</code>
    <span style="color:#9AA0A6;font-size:12px">Always be explicit.</span>
  </div>

</div>
</template>

<style>
[data-design="d-18"] {
  display:flex; flex-direction:column; align-items:center;
  gap:24px; padding:36px;
}
.d18-call { display:flex; align-items:center; gap:14px; }
.d18-inputs { display:flex; align-items:center; gap:10px; }
.d18-chip-in {
  padding:10px 16px; background:rgba(31,95,191,.12);
  border:1.5px solid var(--c-blue); border-radius:10px;
  font:700 16px var(--font-mono);
}
.d18-in-arrow,.d18-out-arrow {
  font:700 22px var(--font-ui); color:rgba(255,255,255,.4);
}

.d18-machine {
  background:rgba(109,40,217,.12); border:2px solid var(--c-purple);
  border-radius:14px; padding:18px 24px;
  display:flex; flex-direction:column; align-items:center; gap:4px;
  min-width:170px; text-align:center; position:relative;
}
.d18-fn-name  { font:700 20px var(--font-mono); color:var(--syn-kw); }
.d18-fn-params{ font:16px var(--font-mono); color:var(--acc); }
.d18-fn-body  { font:13px var(--font-mono); color:#D4D4D4; margin-top:4px; }
.d18-gear { font-size:22px; position:absolute; bottom:8px; right:10px; opacity:.5; }

.d18-output {
  display:flex; flex-direction:column; align-items:center; gap:4px;
  background:rgba(21,128,61,.12); border:2px solid var(--c-green);
  border-radius:10px; padding:12px 20px;
}
.d18-out-label { font:700 11px var(--font-ui); color:var(--acc); text-transform:uppercase; }
.d18-out-val   { font:700 32px var(--font-mono); }

.d18-call2 { flex-direction:column; align-items:center; gap:6px; }
.d18-call2-code { display:flex; align-items:center; gap:14px; font:700 16px var(--font-mono); }
.d18-call2-code code { color:var(--acc); }
.d18-reuse-note { font:12px var(--font-ui); color:#9AA0A6; }

.d18-hint { display:flex; align-items:center; gap:10px; }
.d18-hint code { font:14px var(--font-mono); color:var(--c-red); }
</style>
```

---

# D-23 · PROMISE TRAFFIC LIGHT + ASYNC/AWAIT PAUSE

## Learner × Teacher matrix

| | VISUAL | AUDITORY | KINESTHETIC | READING |
|---|---|---|---|---|
| **GUIDE** | Each light colour appears with label and consequence. "Yellow is pending — the request is in-flight. Green is fulfilled — data arrived, .then() runs. Red is rejected — something failed, .catch() runs." | "Think of it like a traffic light. You can't see the future — you only know which light you're at right now." | "Open the network tab (D-22). Make a fetch call. Watch which light you're on." | Full descriptions per state: cause, what runs, what to do. |
| **MAPPER** | "async/await is the same three states written differently. await pauses your function at the yellow light." | "Before async/await existed, .then().catch() handled the same three outcomes." | Rewrite a `.then().catch()` chain as `async/await try/catch`. | Reference: Promise methods + async/await equivalents in a 2-column table. |
| **CHALLENGER** | "Name the three states before the light appears." | "You call fetch() — which light are you on immediately after the call?" | Force a rejection: use a bad URL, observe the red light. | Show promise chain without state labels; learner labels each. |
| **COACH** | Show, quiz: "which light runs `.catch()`? What causes rejection?" | 5-scenario drill: "which state?" | Write fetch with correct error handling; handle all three states. | Cheat sheet: Promise API reference. |
| **STORYTELLER** | "A Promise is a certificate of future delivery. When you order a parcel: pending — out for delivery; fulfilled — it arrived; rejected — lost in transit." | Full parcel analogy. | — | Annotated parcel metaphor. |

## Slots + Beats + HTML
```json
{
  "id":"d-23","lessons":["L035","L036"],
  "slots":{
    "url":{"type":"text","default":"https://api.example.com/data"}
  }
}
```
```json
{"beats":[
  {"i":0,"el":"#d23-pending","say":"A Promise starts in the pending state — the request is in-flight. Your code continues running."},
  {"i":1,"el":"#d23-fulfilled","say":"When the server responds successfully, the Promise is fulfilled. The .then() handler runs with the data."},
  {"i":2,"el":"#d23-rejected","say":"If the request fails, the Promise is rejected. The .catch() handler runs with the error."},
  {"i":3,"el":"#d23-await","say":"async and await are syntax for the same three states. await pauses only the current function — not the whole application."},
  {"i":4,"el":"#d23-pause-note","say":"The paused function resumes when the Promise settles. Any parallel code — animations, other fetches — keeps running during the pause."}
]}
```

```html
<template id="d23">
<div class="dz-frame" data-design="d-23">

  <!-- Traffic light (beats 0-2) -->
  <div class="d23-light-panel">
    <div class="d23-light-housing" aria-label="Promise state traffic light">

      <div id="d23-pending" class="d23-light d23-yellow rv" style="--i:0"
           aria-label="Pending state">
        <div class="d23-bulb d23-bulb-on d23-bulb-yellow"></div>
        <div class="d23-state-label">pending</div>
        <div class="d23-state-desc">request in-flight…</div>
      </div>

      <div id="d23-fulfilled" class="d23-light d23-green rv" style="--i:1"
           aria-label="Fulfilled state">
        <div class="d23-bulb d23-bulb-on d23-bulb-green"></div>
        <div class="d23-state-label">.then(data)</div>
        <div class="d23-state-desc">data arrived ✓</div>
      </div>

      <div id="d23-rejected" class="d23-light d23-red rv" style="--i:2"
           aria-label="Rejected state">
        <div class="d23-bulb d23-bulb-on d23-bulb-red"></div>
        <div class="d23-state-label">.catch(err)</div>
        <div class="d23-state-desc">request failed ✗</div>
      </div>

    </div>
  </div>

  <!-- async/await panel (beats 3-4) -->
  <div class="d23-await-panel">
    <div class="d23-await-title rv" style="--i:3">async / await — same states, cleaner syntax</div>

    <div id="d23-await" class="d23-code-block rv" style="--i:3">
      <div class="d23-cl"><span class="syn-kw">async function</span> <span class="syn-num">loadData</span>() {</div>
      <div class="d23-cl d23-ind">
        <span class="syn-kw">const</span> data = <span class="d23-await-kw">await</span>
        <span class="syn-num">fetch</span>(<span class="syn-str" data-slot="url">"https://api.example.com/data"</span>);
        <span class="d23-pause-badge">⏸ pauses here</span>
      </div>
      <div class="d23-cl d23-ind"><span class="syn-cm">// resumes when Promise settles ↓</span></div>
      <div class="d23-cl d23-ind"><span class="syn-kw">return</span> data;</div>
      <div class="d23-cl">}</div>
    </div>

    <div id="d23-pause-note" class="d23-pause-note rv" style="--i:4">
      <span class="chip chip-amber" style="font-size:11px">⏸ pauses this function only</span>
      <span class="d23-note-text">Other code — animations, other fetches — keeps running.</span>
    </div>
  </div>

</div>
</template>

<style>
[data-design="d-23"] {
  display:flex; align-items:center; justify-content:center;
  gap:48px; padding:36px;
}
.d23-light-housing {
  display:flex; flex-direction:column; gap:12px;
  background:#0A0A0A; border-radius:16px; padding:16px; border:3px solid #333;
}
.d23-light {
  display:flex; align-items:center; gap:14px;
  padding:8px 16px;
}
.d23-bulb { width:40px; height:40px; border-radius:50%; flex-shrink:0; }
.d23-bulb-yellow { background:#FBBF24; box-shadow:0 0 16px #FBBF24; }
.d23-bulb-green  { background:var(--c-green); box-shadow:0 0 16px var(--c-green); }
.d23-bulb-red    { background:var(--c-red);   box-shadow:0 0 16px var(--c-red); }
.d23-state-label { font:700 14px var(--font-mono); color:#D4D4D4; }
.d23-state-desc  { font:11px var(--font-ui); color:#9AA0A6; white-space:nowrap; }

.d23-await-panel { flex:1; display:flex; flex-direction:column; gap:14px; }
.d23-await-title { font:700 13px var(--font-ui); color:var(--acc); }
.d23-code-block {
  background:var(--ed-bg); border-radius:10px; padding:16px 20px;
  font:14px var(--font-mono);
}
.d23-cl  { line-height:28px; color:#D4D4D4; }
.d23-ind { padding-left:20px; }
.d23-await-kw { color:var(--c-purple); font-weight:700; }
.d23-pause-badge {
  background:rgba(242,184,75,.18); border:1px solid var(--c-amber);
  border-radius:4px; padding:1px 8px;
  font:700 11px var(--font-ui); color:var(--acc);
  margin-left:8px;
}
.d23-pause-note { display:flex; align-items:center; gap:10px; }
.d23-note-text  { font:12px var(--font-ui); color:#9AA0A6; }
</style>
```
