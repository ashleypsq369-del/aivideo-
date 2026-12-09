# PART 7 — BACKEND
## D-25, D-28, D-32–D-36, D-59–D-62: SQL, ERD, auth, RBAC, 3-tier, normalisation, JWT, transactions
*Lessons: L061–L080 | CL04 — Databases, APIs & Backend Development*

---

# D-25 · SQL QUERY → RESULT GRID (STAGE)

## Learner × Teacher matrix

| | VISUAL | AUDITORY | KINESTHETIC | READING |
|---|---|---|---|---|
| **GUIDE** | "Watch the bottom panel. When I press run, the rows that match the WHERE clause appear." | "SELECT says what columns. FROM says which table. WHERE filters. ORDER BY sorts. The result is what satisfies all four." | Modify WHERE condition, predict how many rows change, then run. | Each clause colour-coded; each result column labelled with its source. |
| **MAPPER** | "SQL is a language for describing what data you want, not how to find it. That is the fundamental difference from Python." | "Unlike Python loops, SQL describes the goal — the database works out the path." | Write a JOIN query that connects users to their projects. | Reference: SELECT clause cheat sheet. |
| **CHALLENGER** | "Before I add WHERE — how many rows?" | "Write the SQL that returns only completed courses." | 5-minute challenge: 5 queries of increasing complexity. | Show result; write the SQL that produced it. |
| **COACH** | Show, quiz: "which clause filters? Which sorts?" | 5 rapid-fire SQL clause identifications. | Timed: 5 queries in 5 minutes. | Reference card: 7 SQL clauses + purpose. |
| **STORYTELLER** | "SQL is a conversation with the database: 'give me the name and email of every user older than 18, sorted by name.'" | Full natural-language-to-SQL translation narrated. | "Translate: 'everyone who bought something last month' into SQL." | Annotated natural-language-to-SQL pairs. |

## Slots + Beats + HTML
```json
{
  "id":"d-25","lessons":["L064","L065","L066","L067","L068"],
  "slots":{
    "query":    {"type":"text","default":"SELECT name, email\nFROM users\nWHERE age > 18\nORDER BY name ASC;"},
    "col_1":    {"type":"text","default":"name"},
    "col_2":    {"type":"text","default":"email"},
    "row_count":{"type":"text","default":"5 rows · 0.012s"}
  }
}
```
```json
{"beats":[
  {"i":0,"el":"#d25-query","say":"The query editor holds the SQL. Each clause has a specific job: SELECT, FROM, WHERE, and ORDER BY."},
  {"i":1,"el":"#d25-clauses","say":"SELECT names the columns you want. FROM names the table. WHERE filters rows. ORDER BY sorts the result."},
  {"i":2,"el":"#d25-run","say":"Press run. The database executes the query and returns only the rows that match every clause."},
  {"i":3,"el":"#d25-grid","say":"The result grid shows the returned data — column headers, matching rows, and a timing footer."},
  {"i":4,"el":"#d25-null","say":"NULL appears when a column has no value for that row. It is not zero or empty string — it means the value is unknown."}
]}
```

```html
<template id="d25">
<div class="dz-frame" data-design="d-25">

  <!-- Query editor (beat 0) -->
  <div id="d25-query" class="d25-editor rv" style="--i:0"
       aria-label="SQL query editor">
    <div class="d25-editor-header">
      <span class="d25-editor-label">SQL Query</span>
      <div id="d25-run" class="d25-run-btn rv" style="--i:2"
           aria-label="Run button">▶ Run</div>
    </div>

    <!-- Colour-coded clauses (beat 1) -->
    <div id="d25-clauses" class="d25-code rv" style="--i:1">
      <div class="d25-cl">
        <span class="d25-kw-blue">SELECT</span>
        <span class="d25-cols"> <span data-slot="col_1">name</span>, <span data-slot="col_2">email</span></span>
      </div>
      <div class="d25-cl"><span class="d25-kw-green">FROM</span> <span class="d25-tbl">users</span></div>
      <div class="d25-cl"><span class="d25-kw-amber">WHERE</span> <span class="d25-cond">age &gt; 18</span></div>
      <div class="d25-cl"><span class="d25-kw-purple">ORDER BY</span> <span class="d25-cond">name ASC</span>;</div>
    </div>

    <!-- Clause legend -->
    <div class="d25-legend">
      <span class="d25-legend-item" style="color:var(--c-blue)">■ SELECT = columns</span>
      <span class="d25-legend-item" style="color:var(--c-green)">■ FROM = table</span>
      <span class="d25-legend-item" style="color:var(--c-amber)">■ WHERE = filter</span>
      <span class="d25-legend-item" style="color:var(--c-purple)">■ ORDER BY = sort</span>
    </div>
  </div>

  <!-- Result grid (beat 3) -->
  <div id="d25-grid" class="d25-grid rv" style="--i:3"
       aria-label="Query result grid" role="table">
    <div class="d25-grid-header" role="row">
      <span role="columnheader" data-slot="col_1">name</span>
      <span role="columnheader" data-slot="col_2">email</span>
    </div>

    <div class="d25-row rv" style="--i:3" role="row">
      <span role="cell">Alex Rodriguez</span>
      <span role="cell">alex@codelaunch.dev</span>
    </div>
    <div class="d25-row d25-row-alt rv" style="--i:3" role="row">
      <span role="cell">Beth Osei</span>
      <span role="cell">beth@codelaunch.dev</span>
    </div>
    <div class="d25-row rv" style="--i:3" role="row">
      <span role="cell">Carlos M.</span>
      <span role="cell" id="d25-null" class="d25-null rv" style="--i:4">NULL</span>
    </div>

    <div class="d25-grid-footer" data-slot="row_count">5 rows · 0.012s</div>
  </div>

</div>
</template>

<style>
[data-design="d-25"] {
  display:flex; flex-direction:column; gap:16px; padding:32px;
}

.d25-editor {
  background:var(--ed-bg); border-radius:10px; overflow:hidden;
}
.d25-editor-header {
  background:var(--ed-bar); height:36px;
  display:flex; align-items:center; justify-content:space-between;
  padding:0 14px;
}
.d25-editor-label { font:700 12px var(--font-ui); color:#9AA0A6; }
.d25-run-btn {
  background:var(--c-green); color:#fff;
  border-radius:6px; padding:4px 14px;
  font:700 13px var(--font-ui); cursor:pointer;
}

.d25-code { padding:14px 18px; display:flex; flex-direction:column; gap:3px; font:16px var(--font-mono); }
.d25-cl { }
.d25-kw-blue   { color:var(--c-blue);   font-weight:700; }
.d25-kw-green  { color:var(--c-green);  font-weight:700; }
.d25-kw-amber  { color:var(--c-amber);  font-weight:700; }
.d25-kw-purple { color:var(--c-purple); font-weight:700; }
.d25-cols { color:var(--acc); }
.d25-tbl  { color:var(--c-green); }
.d25-cond { color:#D4D4D4; }

.d25-legend {
  display:flex; gap:20px; padding:8px 18px;
  border-top:1px solid rgba(255,255,255,.08);
  font:11px var(--font-ui);
}

/* Grid */
.d25-grid {
  background:rgba(255,255,255,.04);
  border:1px solid rgba(255,255,255,.12);
  border-radius:10px; overflow:hidden;
}
.d25-grid-header {
  background:#2C3E50; display:flex;
  font:700 13px var(--font-ui); color:#D4D4D4;
}
.d25-grid-header span { flex:1; padding:10px 14px; }
.d25-row { display:flex; border-bottom:1px solid rgba(255,255,255,.06); }
.d25-row-alt { background:rgba(255,255,255,.025); }
.d25-row span { flex:1; padding:9px 14px; font:13px var(--font-ui); color:#D4D4D4; }
.d25-null { font-style:italic; color:#9AA0A6 !important; }
.d25-grid-footer {
  padding:8px 14px; font:11px var(--font-ui); color:#9AA0A6;
  border-top:1px solid rgba(255,255,255,.08);
}
</style>
```

---

# D-32 · ERD WITH CROW'S FOOT

## Learner × Teacher matrix + Slots + Beats + HTML

| | VISUAL | AUDITORY | KINESTHETIC | READING |
|---|---|---|---|---|
| **GUIDE** | "Here is the user table. Here is the project table. The line connects them — one user owns many projects." | "An ERD is the blueprint of your database. Every table is a box, every relationship is a line." | "Before writing any code, draw the ERD for your project." | PK, FK, 1, N labels all visible immediately. |
| **MAPPER** | "Every `REFERENCES` clause in SQL corresponds to a line in this diagram." | "The crow's-foot notation is universal — you'll read it in every ERD tool." | Add a `comment` table to the diagram. Where does the FK go? | Reference: ERD notation legend. |
| **CHALLENGER** | Show two tables, no line. "Draw the relationship." | "Describe the relationship between user and project in English, then draw the line." | Model a 3-table schema from a verbal description. | Show SQL; draw the ERD. |
| **COACH** | Quiz: "which side has the crow's foot? What does it mean?" | "One user — many projects. Where does the foreign key go?" | Write SQL from this ERD: users, projects, comments. | Reference: 1:1, 1:N, N:M patterns. |

```json
{"id":"d-32","lessons":["L063","L075","L064","L065"],"slots":{"table_1":{"type":"text","default":"user"},"pk_1":{"type":"text","default":"id"},"col_1a":{"type":"text","default":"name TEXT"},"col_1b":{"type":"text","default":"email TEXT"},"table_2":{"type":"text","default":"project"},"pk_2":{"type":"text","default":"id"},"fk_col":{"type":"text","default":"owner_id"},"col_2a":{"type":"text","default":"title TEXT"}}}
```
```json
{"beats":[
  {"i":0,"el":"#d32-t1","say":"Each table in a relational database maps to one real-world entity. Here, the user table holds one row per user."},
  {"i":1,"el":"#d32-t2","say":"The project table holds one row per project. Every project belongs to exactly one user."},
  {"i":2,"el":"#d32-fk-line","say":"The foreign key — owner_id — creates the relationship. It stores the user's id inside each project row."},
  {"i":3,"el":"#d32-crow","say":"The crow's-foot at the project end means 'many'. One user can own many projects. This is a one-to-many relationship."},
  {"i":4,"el":"#d32-legend","say":"Primary key uniquely identifies a row. Foreign key references a primary key in another table. These two constraints maintain data integrity."}
]}
```

```html
<template id="d32">
<div class="dz-frame" data-design="d-32">

  <!-- User table (beat 0) -->
  <div id="d32-t1" class="d32-table rv" style="--i:0"
       aria-label="user table">
    <div class="d32-tbl-header d32-h-blue" data-slot="table_1">user</div>
    <div class="d32-tbl-row d32-pk-row">
      <span class="d32-pk-badge">PK</span>
      <span data-slot="pk_1">id</span>
      <span class="d32-col-type">BIGSERIAL</span>
    </div>
    <div class="d32-tbl-row"><span data-slot="col_1a">name TEXT</span></div>
    <div class="d32-tbl-row"><span data-slot="col_1b">email TEXT</span></div>
  </div>

  <!-- Relationship line (beat 2-3) -->
  <div class="d32-rel-wrap">
    <div id="d32-fk-line" class="d32-rel-line rv" style="--i:2">
      <div class="d32-rel-top">1</div>
      <div class="d32-rel-mid-line"></div>
      <div id="d32-crow" class="d32-crow rv" style="--i:3">N</div>
    </div>
    <div class="d32-rel-label rv" style="--i:3">
      1 user → many projects
    </div>
  </div>

  <!-- Project table (beat 1) -->
  <div id="d32-t2" class="d32-table rv" style="--i:1"
       aria-label="project table">
    <div class="d32-tbl-header d32-h-purple" data-slot="table_2">project</div>
    <div class="d32-tbl-row d32-pk-row">
      <span class="d32-pk-badge">PK</span>
      <span data-slot="pk_2">id</span>
      <span class="d32-col-type">BIGSERIAL</span>
    </div>
    <div class="d32-tbl-row d32-fk-row">
      <span class="d32-fk-badge">FK</span>
      <span class="d32-fk-col" data-slot="fk_col">owner_id</span>
      <span class="d32-col-type">→ user.id</span>
    </div>
    <div class="d32-tbl-row"><span data-slot="col_2a">title TEXT</span></div>
  </div>

  <!-- Legend (beat 4) -->
  <div id="d32-legend" class="d32-legend rv" style="--i:4">
    <span class="d32-pk-badge">PK</span> Primary key — unique row ID &nbsp;
    <span class="d32-fk-badge">FK</span> Foreign key — references another table
  </div>

</div>
</template>

<style>
[data-design="d-32"] {
  display:flex; align-items:center; justify-content:center;
  gap:20px; padding:36px; flex-direction:column;
}
/* Layout row */
[data-design="d-32"] { flex-direction:row; align-items:center; }
/* Actual row of tables + line */
.d32-table {
  min-width:200px; border-radius:10px; overflow:hidden;
  border:2px solid rgba(255,255,255,.18);
}
.d32-tbl-header {
  font:700 15px var(--font-ui); color:#fff;
  padding:10px 14px;
}
.d32-h-blue   { background:var(--c-blue); }
.d32-h-purple { background:var(--c-purple); }

.d32-tbl-row {
  display:flex; align-items:center; gap:8px;
  padding:7px 14px; border-bottom:1px solid rgba(255,255,255,.06);
  font:13px var(--font-mono); color:#D4D4D4;
}
.d32-pk-row { background:rgba(31,95,191,.08); }
.d32-fk-row { background:rgba(109,40,217,.08); }
.d32-pk-badge {
  font:700 10px var(--font-ui); color:#fff;
  background:var(--c-blue); border-radius:3px;
  padding:1px 5px; flex-shrink:0;
}
.d32-fk-badge {
  font:700 10px var(--font-ui); color:#fff;
  background:var(--c-purple); border-radius:3px;
  padding:1px 5px; flex-shrink:0;
}
.d32-fk-col { color:var(--c-amber); }
.d32-col-type { font-size:11px; color:#9AA0A6; margin-left:auto; }

/* Relationship line */
.d32-rel-wrap { display:flex; flex-direction:column; align-items:center; gap:6px; }
.d32-rel-line { display:flex; align-items:center; }
.d32-rel-top,.d32-crow { font:700 16px var(--font-ui); color:var(--acc); padding:0 6px; }
.d32-rel-mid-line { width:80px; height:3px; background:var(--acc); }
.d32-rel-label { font:11px var(--font-ui); color:#9AA0A6; white-space:nowrap; }

.d32-legend {
  font:12px var(--font-ui); color:#9AA0A6;
  display:flex; align-items:center; gap:6px; flex-wrap:wrap;
  width:100%; padding-top:12px;
}
</style>
```

---

# D-59 · SQL CLAUSE ANATOMY (colour-coded + filter+sort animation)

## Full spec (shortened for compactness)

**Purpose:** colour-code each SQL clause, then animate filter and sort on a mini table.

**Learner styles:** VISUAL — colours per clause; READING — labels per clause; KINESTHETIC — predict result count before filter.

```json
{"id":"d-59","lessons":["L064"],"slots":{"query_full":{"type":"text","default":"SELECT name, email\nFROM users\nWHERE age > 18\nORDER BY name ASC"}}}
```
```json
{"beats":[
  {"i":0,"el":"#d59-select","say":"SELECT declares the columns you want returned. Only these appear in the result."},
  {"i":1,"el":"#d59-from","say":"FROM names the table you are reading from."},
  {"i":2,"el":"#d59-where","say":"WHERE is the filter — only rows where this condition is true survive."},
  {"i":3,"el":"#d59-order","say":"ORDER BY sorts the survivors. ASC is smallest first; DESC is largest first."},
  {"i":4,"el":"#d59-anim-filter","say":"Watch: WHERE removes rows that do not match."},
  {"i":5,"el":"#d59-anim-sort","say":"ORDER BY then reorders the remaining rows."}
]}
```

```html
<template id="d59">
<div class="dz-frame" data-design="d-59">
  <div class="d59-top">

    <!-- Annotated query -->
    <div class="d59-code-panel">
      <div class="d59-cl"><span id="d59-select" class="d59-kw d59-blue rv" style="--i:0">SELECT</span> <span class="d59-cols">name, email</span></div>
      <div class="d59-cl"><span id="d59-from" class="d59-kw d59-green rv" style="--i:1">FROM</span> <span class="d59-tbl">users</span></div>
      <div class="d59-cl"><span id="d59-where" class="d59-kw d59-amber rv" style="--i:2">WHERE</span> <span class="d59-cond">age &gt; 18</span></div>
      <div class="d59-cl"><span id="d59-order" class="d59-kw d59-purple rv" style="--i:3">ORDER BY</span> <span class="d59-cond">name ASC</span></div>

      <!-- Legend -->
      <div class="d59-legend">
        <span class="d59-blue">SELECT = what columns</span>
        <span class="d59-green">FROM = which table</span>
        <span class="d59-amber">WHERE = which rows</span>
        <span class="d59-purple">ORDER BY = how to sort</span>
      </div>
    </div>

    <!-- Mini table animation -->
    <div class="d59-mini-table">
      <div class="d59-mt-header"><span>name</span><span>age</span></div>

      <div class="d59-mt-row" id="d59-row-1"><span>Alice</span><span>22</span></div>
      <div id="d59-anim-filter" class="d59-mt-row d59-row-removed rv" style="--i:4" aria-label="Filtered out row">
        <span>Bob</span><span>16</span>
        <span class="d59-removed-badge">✗ WHERE</span>
      </div>
      <div class="d59-mt-row" id="d59-row-3"><span>Carol</span><span>30</span></div>
      <div class="d59-mt-row" id="d59-row-4"><span>Dan</span><span>19</span></div>

      <!-- Sort reorder hint (beat 5) -->
      <div id="d59-anim-sort" class="d59-sort-hint rv" style="--i:5">
        ↕ ORDER BY name → Alice, Carol, Dan
      </div>
    </div>
  </div>
</div>
</template>

<style>
[data-design="d-59"] { display:flex; align-items:center; justify-content:center; padding:36px; }
.d59-top { display:flex; gap:40px; align-items:flex-start; width:100%; }
.d59-code-panel { flex:1; }
.d59-cl { font:16px var(--font-mono); line-height:30px; }
.d59-kw { font-weight:700; }
.d59-blue   { color:var(--c-blue); }   .d59-green  { color:var(--c-green); }
.d59-amber  { color:var(--c-amber); }  .d59-purple { color:var(--c-purple); }
.d59-cols { color:var(--acc); }        .d59-tbl   { color:var(--c-green); }
.d59-cond { color:#D4D4D4; }
.d59-legend { display:flex; flex-direction:column; gap:3px; margin-top:12px;
              font:11px var(--font-ui); }

.d59-mini-table { flex:0 0 260px; }
.d59-mt-header  { display:flex; background:#2C3E50; border-radius:6px 6px 0 0;
                  font:700 12px var(--font-ui); color:#D4D4D4; }
.d59-mt-header span { flex:1; padding:7px 10px; }
.d59-mt-row { display:flex; border-bottom:1px solid rgba(255,255,255,.06); position:relative; }
.d59-mt-row span { flex:1; padding:7px 10px; font:13px var(--font-ui); color:#D4D4D4; }
.d59-row-removed { opacity:.4; text-decoration:line-through; }
.d59-removed-badge {
  position:absolute; right:4px; top:50%; transform:translateY(-50%);
  font:700 10px var(--font-ui); color:var(--c-red);
  background:rgba(185,28,28,.2); border-radius:4px; padding:1px 6px;
}
.d59-sort-hint {
  font:11px var(--font-ui); color:var(--c-purple);
  padding:6px 10px; background:rgba(109,40,217,.08);
  border:1px solid var(--c-purple); border-radius:0 0 6px 6px;
}
</style>
```

---

# D-60 · 3-TIER ARCHITECTURE STACK

## Full spec

**Purpose:** Browser → FastAPI → PostgreSQL with protocol labels — the mental model for all backend lessons.

```json
{"id":"d-60","lessons":["L061","L095","L101"],"slots":{"frontend":{"type":"text","default":"React (Browser)"},"backend":{"type":"text","default":"FastAPI (Python)"},"database":{"type":"text","default":"PostgreSQL"}}}
```
```json
{"beats":[
  {"i":0,"el":"#d60-tier1","say":"The frontend runs in the user's browser. It sends requests and renders responses — but it cannot access the database directly."},
  {"i":1,"el":"#d60-proto1","say":"HTTP and JSON connect the frontend to the backend. The browser sends a request; the API returns JSON."},
  {"i":2,"el":"#d60-tier2","say":"The backend API processes the request, applies business logic, and queries the database."},
  {"i":3,"el":"#d60-proto2","say":"SQL connects the backend to the database. The backend sends queries; the database returns rows."},
  {"i":4,"el":"#d60-tier3","say":"The database stores data persistently. Only the backend can reach it — the browser never touches the database directly."}
]}
```

```html
<template id="d60">
<div class="dz-frame" data-design="d-60">
  <div class="d60-stack">

    <div id="d60-tier1" class="d60-tier d60-t1 rv" style="--i:0"
         aria-label="Frontend tier">
      <span class="d60-tier-icon">🌐</span>
      <div class="d60-tier-name" data-slot="frontend">React (Browser)</div>
      <div class="d60-tier-desc">Renders UI · Sends HTTP requests</div>
    </div>

    <div id="d60-proto1" class="d60-proto rv" style="--i:1" aria-label="HTTP protocol">
      <span class="d60-proto-label">HTTP · JSON</span>
      <div class="d60-proto-arrows">↕</div>
    </div>

    <div id="d60-tier2" class="d60-tier d60-t2 rv" style="--i:2"
         aria-label="Backend API tier">
      <span class="d60-tier-icon">🐍</span>
      <div class="d60-tier-name" data-slot="backend">FastAPI (Python)</div>
      <div class="d60-tier-desc">Business logic · Auth · API endpoints</div>
    </div>

    <div id="d60-proto2" class="d60-proto rv" style="--i:3" aria-label="SQL protocol">
      <span class="d60-proto-label">SQL · Result rows</span>
      <div class="d60-proto-arrows">↕</div>
    </div>

    <div id="d60-tier3" class="d60-tier d60-t3 rv" style="--i:4"
         aria-label="Database tier">
      <span class="d60-tier-icon">🐘</span>
      <div class="d60-tier-name" data-slot="database">PostgreSQL</div>
      <div class="d60-tier-desc">Persistent data · Relationships · Constraints</div>
    </div>

  </div>
</div>
</template>

<style>
[data-design="d-60"] {
  display:flex; align-items:center; justify-content:center; padding:36px;
}
.d60-stack { display:flex; flex-direction:column; align-items:center; gap:0; width:400px; }
.d60-tier {
  width:100%; padding:20px 24px; border-radius:12px;
  display:flex; align-items:center; gap:14px;
}
.d60-t1 { background:rgba(31,95,191,.1);  border:2px solid var(--c-blue); }
.d60-t2 { background:rgba(21,128,61,.1);  border:2px solid var(--c-green); }
.d60-t3 { background:rgba(109,40,217,.1); border:2px solid var(--c-purple); }
.d60-tier-icon { font-size:30px; }
.d60-tier-name { font:700 15px var(--font-ui); color:#D4D4D4; }
.d60-tier-desc { font:11px var(--font-ui); color:#9AA0A6; }

.d60-proto {
  display:flex; flex-direction:column; align-items:center; gap:2px;
  padding:6px;
}
.d60-proto-label  { font:700 12px var(--font-mono); color:var(--acc); }
.d60-proto-arrows { font:20px var(--font-ui); color:rgba(255,255,255,.3); }
</style>
```
