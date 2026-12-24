# v28 teaching template library

The active Studio runtime contains **198** selectable templates.

Every record is editable through the v28 Studio fields and is available to the lesson renderer by its `id`.
The runtime remains one browser bundle so its shared animation helpers stay consistent; the manifest is the engine-facing catalogue.

| # | ID | Name | Group | Runtime |
|---:|---|---|---|---|
| 1 | `intro-course` | Intro: course opener | Intro & titles | standard |
| 2 | `intro-words` | Intro: big words one by one | Intro & titles | standard |
| 3 | `intro-picture` | Intro: words with pictures | Intro & titles | standard |
| 4 | `intro-today` | Intro: today you will | Intro & titles | standard |
| 5 | `intro-predict` | Intro: question and predict | Intro & titles | standard |
| 6 | `lv-mis` | Video: Common mistake | Video layouts | standard |
| 7 | `lv-intro` | Video: Introduction | Video layouts | standard |
| 8 | `lv-concept` | Video: Concept | Video layouts | standard |
| 9 | `lv-code` | Video: Code walkthrough | Video layouts | standard |
| 10 | `lv-how` | Video: Instructions | Video layouts | standard |
| 11 | `lv-gp` | Video: Guided practice | Video layouts | standard |
| 12 | `lv-dbg` | Video: Debugging | Video layouts | standard |
| 13 | `lv-kc` | Video: Quiz | Video layouts | standard |
| 14 | `lv-recap` | Video: Recap | Video layouts | standard |
| 15 | `lp-notes` | Video: Long notes | Video layouts | standard |
| 16 | `lp-terms` | Video: Key terms | Video layouts | standard |
| 17 | `lp-tools` | Video: Tool list | Video layouts | standard |
| 18 | `design-vscode` | Annotated VS Code layout | Scene designs | standard |
| 19 | `design-split` | Split-screen hook | Scene designs | standard |
| 20 | `design-paths` | Annotated path tree | Scene designs | standard |
| 21 | `design-countdown` | Countdown card | Scene designs | standard |
| 22 | `form-card` | Page: label and text | Pages | standard |
| 23 | `icon-list` | Page: icon list | Pages | standard |
| 24 | `card-def` | Page: Definition | Pages | standard |
| 25 | `card-ex` | Page: Example | Pages | standard |
| 26 | `card-demo` | Page: Demo | Pages | standard |
| 27 | `card-how` | Page: Instructions | Pages | standard |
| 28 | `card-sum` | Page: Summary | Pages | standard |
| 29 | `card-fm` | Page: Formula | Pages | standard |
| 30 | `card-tb` | Page: Table | Pages | standard |
| 31 | `card-cmp` | Page: Compare | Pages | standard |
| 32 | `card-q` | Page: Question | Pages | standard |
| 33 | `card-hook` | Page: Hook | Pages | standard |
| 34 | `card-out` | Page: Learning outcomes | Pages | standard |
| 35 | `card-dw` | Page: Debug workflow | Pages | standard |
| 36 | `card-gp` | Page: Guided practice | Pages | standard |
| 37 | `card-rec` | Page: Recap | Pages | standard |
| 38 | `card-task` | Page: Task | Pages | standard |
| 39 | `card-dbg` | Page: Debug record | Pages | standard |
| 40 | `quiz` | Quiz round + answer key | Pages | standard |
| 41 | `code` | Code editor | Code & terminals | standard |
| 42 | `cmd` | Terminal: cmd | Code & terminals | standard |
| 43 | `powershell` | Terminal: PowerShell | Code & terminals | standard |
| 44 | `bash` | Terminal: bash | Code & terminals | standard |
| 45 | `python` | Terminal: Python | Code & terminals | standard |
| 46 | `browser` | Browser page | Browser & DevTools | standard |
| 47 | `live-browser` | Live browser (responsive) | Browser & DevTools | standard |
| 48 | `dt-elements` | DevTools: elements | Browser & DevTools | standard |
| 49 | `dt-console` | DevTools: console | Browser & DevTools | standard |
| 50 | `dt-network` | DevTools: network | Browser & DevTools | standard |
| 51 | `d-19` | D-19 Live code to live render | Browser & DevTools | design |
| 52 | `d-21` | D-21 Browser console | Browser & DevTools | design |
| 53 | `d-22` | D-22 Network tab | Browser & DevTools | design |
| 54 | `d-66` | D-66 Network timing waterfall | Browser & DevTools | design |
| 55 | `live-lab` | Live browser + DevTools (real HTML and CSS) | Browser & DevTools | standard |
| 56 | `live-lab-box` | Live lab: box model (real HTML and CSS) | Browser & DevTools | standard |
| 57 | `live-lab-flex` | Live lab: flexbox (real HTML and CSS) | Browser & DevTools | standard |
| 58 | `live-lab-grid` | Live lab: CSS grid (real HTML and CSS) | Browser & DevTools | standard |
| 59 | `circuit` | Circuit | Diagrams | standard |
| 60 | `graph` | Line graph | Diagrams | standard |
| 61 | `flowchart` | Flowchart | Diagrams | standard |
| 62 | `tree` | Tree | Diagrams | standard |
| 63 | `array` | Array | Diagrams | standard |
| 64 | `cycle` | Cycle | Diagrams | standard |
| 65 | `bar-chart` | Bar chart | Diagrams | standard |
| 66 | `request` | Request | Diagrams | standard |
| 67 | `dns-chain` | DNS chain | Diagrams | standard |
| 68 | `box-model` | Box model | Diagrams | standard |
| 69 | `flexbox` | Flexbox | Diagrams | standard |
| 70 | `grid` | CSS grid | Diagrams | standard |
| 71 | `git-areas` | Git areas | Diagrams | standard |
| 72 | `commits` | Commit history | Diagrams | standard |
| 73 | `push` | Push to GitHub | Diagrams | standard |
| 74 | `blank-board` | Blank board (build your own) | Diagrams | standard |
| 75 | `module-graph` | Module import graph | Diagrams | standard |
| 76 | `cascade` | Cascade and specificity | Web concepts | standard |
| 77 | `file-paths` | Relative file paths | Web concepts | standard |
| 78 | `dom-link` | Page, DOM and code | Web concepts | standard |
| 79 | `form` | Form anatomy | Web concepts | standard |
| 80 | `script-loading` | Script loading | Web concepts | standard |
| 81 | `js-stepper` | Step through code | Web concepts | standard |
| 82 | `event-flow` | Event flow | Web concepts | standard |
| 83 | `landmarks` | Semantic landmarks | Web concepts | standard |
| 84 | `contrast` | Colour contrast | Web concepts | standard |
| 85 | `tokens` | Design tokens | Web concepts | standard |
| 86 | `image-sizes` | Image sizes (kB) | Web concepts | standard |
| 87 | `box-sizing` | box-sizing | Web concepts | standard |
| 88 | `flex-wrap` | Flex wrap and align | Web concepts | standard |
| 89 | `auto-fit` | Grid auto-fit | Web concepts | standard |
| 90 | `rubric` | Project rubric (%) | Web concepts | standard |
| 91 | `browser-server` | Browser/server mental model | Web concepts | standard |
| 92 | `project-folder` | Project folder and files | Web concepts | standard |
| 93 | `async-timeline` | Async timeline | Web concepts | standard |
| 94 | `ui-states` | Loading, error and success | Web concepts | standard |
| 95 | `status-codes` | HTTP status codes | Web concepts | standard |
| 96 | `optimistic` | Optimistic update and rollback | Web concepts | standard |
| 97 | `d-01` | D-01 HTTP request and response | Web concepts | design |
| 98 | `d-02` | D-02 DNS lookup | Web concepts | design |
| 99 | `d-03` | D-03 HTML skeleton | Web concepts | design |
| 100 | `d-04` | D-04 Tag anatomy | Web concepts | design |
| 101 | `d-06` | D-06 Relative file path | Web concepts | design |
| 102 | `d-07` | D-07 CSS box model | Web concepts | design |
| 103 | `d-08` | D-08 Flexbox axes | Web concepts | design |
| 104 | `d-09` | D-09 Grid lines and spans | Web concepts | design |
| 105 | `d-10` | D-10 DOM tree and HTML source | Web concepts | design |
| 106 | `d-11` | D-11 querySelector | Web concepts | design |
| 107 | `d-12` | D-12 Events and listeners | Web concepts | design |
| 108 | `d-58` | D-58 Fetch and JSON | Web concepts | design |
| 109 | `d-38` | D-38 Loading, error and empty states | Web concepts | design |
| 110 | `test-run` | Test runner (red to green) | Programming concepts | standard |
| 111 | `loop-trace` | Loop trace | Programming concepts | standard |
| 112 | `function-scope` | Function call and scope | Programming concepts | standard |
| 113 | `serialise` | Object to JSON to storage | Programming concepts | standard |
| 114 | `variables` | Variables as labelled boxes | Programming concepts | standard |
| 115 | `d-15` | D-15 Variable box farm | Programming concepts | design |
| 116 | `d-16` | D-16 Decision fork (if/else flowchart) | Programming concepts | design |
| 117 | `d-17` | D-17 Loop execution cycle with exit | Programming concepts | design |
| 118 | `d-18` | D-18 Function machine | Programming concepts | design |
| 119 | `d-23` | D-23 Promise traffic light and async/await | Programming concepts | design |
| 120 | `d-24` | D-24 Class blueprint to instances | Programming concepts | design |
| 121 | `d-39` | D-39 Python notebook cell to output | Programming concepts | design |
| 122 | `d-40` | D-40 String slice ruler | Programming concepts | design |
| 123 | `d-41` | D-41 Try, except and finally dual path | Programming concepts | design |
| 124 | `d-26` | D-26 Variable scope | Programming concepts | design |
| 125 | `d-53` | D-53 Arrays | Programming concepts | design |
| 126 | `d-57` | D-57 Objects | Programming concepts | design |
| 127 | `d-31` | D-31 Python indentation | Programming concepts | design |
| 128 | `d-42` | D-42 Virtual environments | Programming concepts | design |
| 129 | `d-51` | D-51 Lists and tuples | Programming concepts | design |
| 130 | `d-55` | D-55 Dictionaries | Programming concepts | design |
| 131 | `d-56` | D-56 Reading and writing files | Programming concepts | design |
| 132 | `d-64` | D-64 Virtual environment bubbles | Programming concepts | design |
| 133 | `erd` | Entity-relationship diagram | Data, backend & security | standard |
| 134 | `trust-boundary` | Trust boundary and secrets | Data, backend & security | standard |
| 135 | `sequence` | Sequence diagram (who talks to whom) | Data, backend & security | standard |
| 136 | `d-60` | D-60 Three-tier architecture stack | Data, backend & security | design |
| 137 | `d-45` | D-45 OWASP radial threat map | Data, backend & security | design |
| 138 | `d-28` | D-28 Auth flow sequence | Data, backend & security | design |
| 139 | `d-34` | D-34 Hashing one-way machine | Data, backend & security | design |
| 140 | `d-35` | D-35 RBAC permission matrix | Data, backend & security | design |
| 141 | `d-62` | D-62 SQL injection defence | Data, backend & security | design |
| 142 | `normalise` | Normalisation (one table splits) | Databases | standard |
| 143 | `sql-pipeline` | SQL clause pipeline | Databases | standard |
| 144 | `sql-write` | INSERT, UPDATE, DELETE | Databases | standard |
| 145 | `sql-join` | JOIN: matching rows | Databases | standard |
| 146 | `sql-group` | GROUP BY and aggregates | Databases | standard |
| 147 | `conn-string` | Connection string and roles | Databases | standard |
| 148 | `orm-map` | ORM: class to table | Databases | standard |
| 149 | `transaction` | Transaction: commit or roll back | Databases | standard |
| 150 | `migrations` | Migration version ladder | Databases | standard |
| 151 | `index-scan` | Index vs full scan, and N+1 | Databases | standard |
| 152 | `d-25` | D-25 SQL query to result grid | Databases | design |
| 153 | `d-32` | D-32 ERD with crow's foot | Databases | design |
| 154 | `d-59` | D-59 SQL clause anatomy | Databases | design |
| 155 | `d-33` | D-33 JOIN Venn and table merge | Databases | design |
| 156 | `d-36` | D-36 Index versus table scan | Databases | design |
| 157 | `d-61` | D-61 Transactions | Databases | design |
| 158 | `d-65` | D-65 JOIN Venn circles with result | Databases | design |
| 159 | `component-tree` | Component tree (props down, events up) | React & full stack | standard |
| 160 | `state-loop` | State, render and UI loop | React & full stack | standard |
| 161 | `controlled-input` | Controlled input loop | React & full stack | standard |
| 162 | `effect-lifecycle` | Effect lifecycle and cleanup | React & full stack | standard |
| 163 | `routing-map` | Routing and nested layouts | React & full stack | standard |
| 164 | `server-client` | Server and client components, rendering strategies | React & full stack | standard |
| 165 | `design-system` | Design system: tokens, variants, composition | React & full stack | standard |
| 166 | `url-state` | Query and URL state: search, filter, pages | React & full stack | standard |
| 167 | `performance` | Performance: bundle and flame chart | React & full stack | standard |
| 168 | `react-testing` | Component tests and end-to-end runs | React & full stack | standard |
| 169 | `d-27` | D-27 React partial re-render | React & full stack | design |
| 170 | `d-37` | D-37 Component tree and rendered UI | React & full stack | design |
| 171 | `d-44` | D-44 Next.js server and client boundary | React & full stack | design |
| 172 | `d-63` | D-63 useEffect lifecycle timeline | React & full stack | design |
| 173 | `d-50` | D-50 Full-stack architecture template | React & full stack | design |
| 174 | `d-43` | D-43 Server and client rendering | React & full stack | design |
| 175 | `kanban` | Sprint board (kanban) | Engineering & delivery | standard |
| 176 | `storyboard` | Demo storyboard | Engineering & delivery | standard |
| 177 | `pipeline` | Pipeline and environments | Engineering & delivery | standard |
| 178 | `test-pyramid` | Test pyramid | Engineering & delivery | standard |
| 179 | `ai-review` | AI proposal and human review | Engineering & delivery | standard |
| 180 | `product-board` | Product spec and portfolio board | Engineering & delivery | standard |
| 181 | `d-13` | D-13 Git three zones | Engineering & delivery | design |
| 182 | `d-29` | D-29 Docker build, run and port | Engineering & delivery | design |
| 183 | `d-30` | D-30 Merge conflict resolution | Engineering & delivery | design |
| 184 | `d-46` | D-46 CI/CD pipeline with failure halt | Engineering & delivery | design |
| 185 | `d-47` | D-47 Container versus VM layers | Engineering & delivery | design |
| 186 | `d-48` | D-48 Docker layer cache | Engineering & delivery | design |
| 187 | `d-49` | D-49 Observability: three signals | Engineering & delivery | design |
| 188 | `d-52` | D-52 Git branch, pull request and merge | Engineering & delivery | design |
| 189 | `d-14` | D-14 Git commit chain and push | Engineering & delivery | design |
| 190 | `tool-editor` | Editor, preview, problems | Tool windows | standard |
| 191 | `tool-explorer` | Explorer and terminal | Tool windows | standard |
| 192 | `tool-git` | Git terminal | Tool windows | standard |
| 193 | `tool-github` | GitHub repository | Tool windows | standard |
| 194 | `tool-validator` | HTML validator | Tool windows | standard |
| 195 | `tool-taborder` | Tab order and screen reader | Tool windows | standard |
| 196 | `tool-lighthouse` | Lighthouse audit | Tool windows | standard |
| 197 | `tool-dns` | Domain, DNS and HTTPS | Tool windows | standard |
| 198 | `d-05` | D-05 Folder tree and terminal | Tool windows | design |
