# Complete v22 Studio template library

The Studio contains **185** selectable templates.

- **64 fixed HTML scenes** are separate files in `templates/`, with matching CSS in `styles/`.
- **121 runtime generators** are defined in the shared browser runtime `design_stage_modular.html`; they are not standalone `<template>` elements in the source.
- `studio_library.json` is the engine-facing inventory. Use each record's `id` with `TPL_MAP[id]`.

| # | ID | Name | Group | Kind | HTML file |
|---:|---|---|---|---|---|
| 1 | `intro-course` | Intro: course opener | Intro & titles | runtime-generator | `shared runtime` |
| 2 | `intro-words` | Intro: big words one by one | Intro & titles | runtime-generator | `shared runtime` |
| 3 | `intro-picture` | Intro: words with pictures | Intro & titles | runtime-generator | `shared runtime` |
| 4 | `intro-today` | Intro: today you will | Intro & titles | runtime-generator | `shared runtime` |
| 5 | `intro-predict` | Intro: question and predict | Intro & titles | runtime-generator | `shared runtime` |
| 6 | `lv-intro` | Video: Introduction | Video layouts | runtime-generator | `shared runtime` |
| 7 | `lv-concept` | Video: Concept | Video layouts | runtime-generator | `shared runtime` |
| 8 | `lv-code` | Video: Code walkthrough | Video layouts | runtime-generator | `shared runtime` |
| 9 | `lv-how` | Video: Instructions | Video layouts | runtime-generator | `shared runtime` |
| 10 | `lv-gp` | Video: Guided practice | Video layouts | runtime-generator | `shared runtime` |
| 11 | `lv-dbg` | Video: Debugging | Video layouts | runtime-generator | `shared runtime` |
| 12 | `lv-kc` | Video: Quiz | Video layouts | runtime-generator | `shared runtime` |
| 13 | `lv-recap` | Video: Recap | Video layouts | runtime-generator | `shared runtime` |
| 14 | `lv-mis` | Video: Common mistake | Video layouts | runtime-generator | `shared runtime` |
| 15 | `design-vscode` | Annotated VS Code layout | Scene designs | runtime-generator | `shared runtime` |
| 16 | `design-split` | Split-screen hook | Scene designs | runtime-generator | `shared runtime` |
| 17 | `design-paths` | Annotated path tree | Scene designs | runtime-generator | `shared runtime` |
| 18 | `design-countdown` | Countdown card | Scene designs | runtime-generator | `shared runtime` |
| 19 | `form-card` | Page: label and text | Pages | runtime-generator | `shared runtime` |
| 21 | `icon-list` | Page: icon list | Pages | runtime-generator | `shared runtime` |
| 22 | `card-def` | Page: Definition | Pages | runtime-generator | `shared runtime` |
| 23 | `card-ex` | Page: Example | Pages | runtime-generator | `shared runtime` |
| 24 | `card-demo` | Page: Demo | Pages | runtime-generator | `shared runtime` |
| 25 | `card-how` | Page: Instructions | Pages | runtime-generator | `shared runtime` |
| 26 | `card-sum` | Page: Summary | Pages | runtime-generator | `shared runtime` |
| 27 | `card-fm` | Page: Formula | Pages | runtime-generator | `shared runtime` |
| 28 | `card-tb` | Page: Table | Pages | runtime-generator | `shared runtime` |
| 29 | `card-cmp` | Page: Compare | Pages | runtime-generator | `shared runtime` |
| 30 | `card-q` | Page: Check | Pages | runtime-generator | `shared runtime` |
| 31 | `card-hook` | Page: Hook | Pages | runtime-generator | `shared runtime` |
| 32 | `card-out` | Page: Learning outcomes | Pages | runtime-generator | `shared runtime` |
| 33 | `card-dw` | Page: Debug workflow | Pages | runtime-generator | `shared runtime` |
| 34 | `card-gp` | Page: Guided practice | Pages | runtime-generator | `shared runtime` |
| 35 | `card-rec` | Page: Recap | Pages | runtime-generator | `shared runtime` |
| 36 | `card-task` | Page: Task | Pages | runtime-generator | `shared runtime` |
| 37 | `card-dbg` | Page: Debug record | Pages | runtime-generator | `shared runtime` |
| 38 | `quiz` | Quiz round + answer key | Pages | runtime-generator | `shared runtime` |
| 39 | `code` | Code editor | Code & terminals | runtime-generator | `shared runtime` |
| 40 | `cmd` | Terminal: cmd | Code & terminals | runtime-generator | `shared runtime` |
| 41 | `powershell` | Terminal: PowerShell | Code & terminals | runtime-generator | `shared runtime` |
| 42 | `bash` | Terminal: bash | Code & terminals | runtime-generator | `shared runtime` |
| 43 | `python` | Terminal: Python | Code & terminals | runtime-generator | `shared runtime` |
| 44 | `browser` | Browser page | Browser & DevTools | runtime-generator | `shared runtime` |
| 45 | `live-browser` | Live browser (responsive) | Browser & DevTools | runtime-generator | `shared runtime` |
| 46 | `dt-elements` | DevTools: elements | Browser & DevTools | runtime-generator | `shared runtime` |
| 47 | `dt-console` | DevTools: console | Browser & DevTools | runtime-generator | `shared runtime` |
| 48 | `dt-network` | DevTools: network | Browser & DevTools | runtime-generator | `shared runtime` |
| 49 | `circuit` | Circuit | Diagrams | runtime-generator | `shared runtime` |
| 50 | `graph` | Line graph | Diagrams | runtime-generator | `shared runtime` |
| 51 | `flowchart` | Flowchart | Diagrams | runtime-generator | `shared runtime` |
| 52 | `tree` | Tree | Diagrams | runtime-generator | `shared runtime` |
| 53 | `array` | Array | Diagrams | runtime-generator | `shared runtime` |
| 54 | `cycle` | Cycle | Diagrams | runtime-generator | `shared runtime` |
| 55 | `bar-chart` | Bar chart | Diagrams | runtime-generator | `shared runtime` |
| 56 | `request` | Request | Diagrams | runtime-generator | `shared runtime` |
| 57 | `dns-chain` | DNS chain | Diagrams | runtime-generator | `shared runtime` |
| 58 | `box-model` | Box model | Diagrams | runtime-generator | `shared runtime` |
| 59 | `flexbox` | Flexbox | Diagrams | runtime-generator | `shared runtime` |
| 60 | `grid` | CSS grid | Diagrams | runtime-generator | `shared runtime` |
| 61 | `git-areas` | Git areas | Diagrams | runtime-generator | `shared runtime` |
| 62 | `commits` | Commit history | Diagrams | runtime-generator | `shared runtime` |
| 63 | `push` | Push to GitHub | Diagrams | runtime-generator | `shared runtime` |
| 64 | `blank-board` | Blank board (build your own) | Diagrams | runtime-generator | `shared runtime` |
| 65 | `cascade` | Cascade and specificity | Web concepts | runtime-generator | `shared runtime` |
| 66 | `file-paths` | Relative file paths | Web concepts | runtime-generator | `shared runtime` |
| 67 | `dom-link` | Page, DOM and code | Web concepts | runtime-generator | `shared runtime` |
| 68 | `form` | Form anatomy | Web concepts | runtime-generator | `shared runtime` |
| 69 | `script-loading` | Script loading | Web concepts | runtime-generator | `shared runtime` |
| 70 | `js-stepper` | Step through code | Web concepts | runtime-generator | `shared runtime` |
| 71 | `event-flow` | Event flow | Web concepts | runtime-generator | `shared runtime` |
| 72 | `landmarks` | Semantic landmarks | Web concepts | runtime-generator | `shared runtime` |
| 73 | `contrast` | Colour contrast | Web concepts | runtime-generator | `shared runtime` |
| 74 | `tokens` | Design tokens | Web concepts | runtime-generator | `shared runtime` |
| 75 | `image-sizes` | Image sizes (kB) | Web concepts | runtime-generator | `shared runtime` |
| 76 | `box-sizing` | box-sizing | Web concepts | runtime-generator | `shared runtime` |
| 77 | `flex-wrap` | Flex wrap and align | Web concepts | runtime-generator | `shared runtime` |
| 78 | `auto-fit` | Grid auto-fit | Web concepts | runtime-generator | `shared runtime` |
| 79 | `rubric` | Project rubric (%) | Web concepts | runtime-generator | `shared runtime` |
| 80 | `browser-server` | Browser/server mental model | Web concepts | runtime-generator | `shared runtime` |
| 81 | `async-timeline` | Async timeline | Web concepts | runtime-generator | `shared runtime` |
| 82 | `ui-states` | Loading, error and success | Web concepts | runtime-generator | `shared runtime` |
| 83 | `status-codes` | HTTP status codes | Web concepts | runtime-generator | `shared runtime` |
| 84 | `test-run` | Test runner (red to green) | Programming concepts | runtime-generator | `shared runtime` |
| 85 | `loop-trace` | Loop trace | Programming concepts | runtime-generator | `shared runtime` |
| 86 | `function-scope` | Function call and scope | Programming concepts | runtime-generator | `shared runtime` |
| 87 | `serialise` | Object to JSON to storage | Programming concepts | runtime-generator | `shared runtime` |
| 88 | `variables` | Variables as labelled boxes | Programming concepts | runtime-generator | `shared runtime` |
| 89 | `erd` | Entity-relationship diagram | Data, backend & security | runtime-generator | `shared runtime` |
| 90 | `trust-boundary` | Trust boundary and secrets | Data, backend & security | runtime-generator | `shared runtime` |
| 91 | `sequence` | Sequence diagram (who talks to whom) | Data, backend & security | runtime-generator | `shared runtime` |
| 92 | `normalise` | Normalisation (one table splits) | Databases | runtime-generator | `shared runtime` |
| 93 | `sql-pipeline` | SQL clause pipeline | Databases | runtime-generator | `shared runtime` |
| 94 | `sql-write` | INSERT, UPDATE, DELETE | Databases | runtime-generator | `shared runtime` |
| 95 | `sql-join` | JOIN: matching rows | Databases | runtime-generator | `shared runtime` |
| 96 | `sql-group` | GROUP BY and aggregates | Databases | runtime-generator | `shared runtime` |
| 97 | `conn-string` | Connection string and roles | Databases | runtime-generator | `shared runtime` |
| 98 | `orm-map` | ORM: class to table | Databases | runtime-generator | `shared runtime` |
| 99 | `transaction` | Transaction: commit or roll back | Databases | runtime-generator | `shared runtime` |
| 100 | `migrations` | Migration version ladder | Databases | runtime-generator | `shared runtime` |
| 101 | `index-scan` | Index vs full scan, and N+1 | Databases | runtime-generator | `shared runtime` |
| 102 | `component-tree` | Component tree (props down, events up) | React & full stack | runtime-generator | `shared runtime` |
| 103 | `state-loop` | State, render and UI loop | React & full stack | runtime-generator | `shared runtime` |
| 104 | `controlled-input` | Controlled input loop | React & full stack | runtime-generator | `shared runtime` |
| 105 | `effect-lifecycle` | Effect lifecycle and cleanup | React & full stack | runtime-generator | `shared runtime` |
| 106 | `routing-map` | Routing and nested layouts | React & full stack | runtime-generator | `shared runtime` |
| 107 | `server-client` | Server and client components, rendering strategies | React & full stack | runtime-generator | `shared runtime` |
| 108 | `design-system` | Design system: tokens, variants, composition | React & full stack | runtime-generator | `shared runtime` |
| 109 | `url-state` | Query and URL state: search, filter, pages | React & full stack | runtime-generator | `shared runtime` |
| 110 | `performance` | Performance: bundle and flame chart | React & full stack | runtime-generator | `shared runtime` |
| 111 | `react-testing` | Component tests and end-to-end runs | React & full stack | runtime-generator | `shared runtime` |
| 112 | `kanban` | Sprint board (kanban) | Engineering & delivery | runtime-generator | `shared runtime` |
| 113 | `storyboard` | Demo storyboard | Engineering & delivery | runtime-generator | `shared runtime` |
| 114 | `pipeline` | Pipeline and environments | Engineering & delivery | runtime-generator | `shared runtime` |
| 115 | `tool-editor` | Editor, preview, problems | Tool windows | runtime-generator | `shared runtime` |
| 116 | `tool-explorer` | Explorer and terminal | Tool windows | runtime-generator | `shared runtime` |
| 117 | `tool-git` | Git terminal | Tool windows | runtime-generator | `shared runtime` |
| 118 | `tool-github` | GitHub repository | Tool windows | runtime-generator | `shared runtime` |
| 119 | `tool-validator` | HTML validator | Tool windows | runtime-generator | `shared runtime` |
| 120 | `tool-taborder` | Tab order and screen reader | Tool windows | runtime-generator | `shared runtime` |
| 121 | `tool-lighthouse` | Lighthouse audit | Tool windows | runtime-generator | `shared runtime` |
| 122 | `tool-dns` | Domain, DNS and HTTPS | Tool windows | runtime-generator | `shared runtime` |
| 123 | `http-request-and-response` | HTTP request and response | CodeLaunch designs | fixed-html-scene | `templates/http-request-and-response.html` |
| 124 | `dns-lookup` | DNS lookup | CodeLaunch designs | fixed-html-scene | `templates/dns-lookup.html` |
| 125 | `html-skeleton` | HTML skeleton | CodeLaunch designs | fixed-html-scene | `templates/html-skeleton.html` |
| 126 | `tag-anatomy` | Tag anatomy | CodeLaunch designs | fixed-html-scene | `templates/tag-anatomy.html` |
| 127 | `folder-tree-and-terminal` | Folder tree and terminal | CodeLaunch designs | fixed-html-scene | `templates/folder-tree-and-terminal.html` |
| 128 | `relative-file-path` | Relative file path | CodeLaunch designs | fixed-html-scene | `templates/relative-file-path.html` |
| 129 | `css-box-model` | CSS box model | CodeLaunch designs | fixed-html-scene | `templates/css-box-model.html` |
| 130 | `flexbox-axes` | Flexbox axes | CodeLaunch designs | fixed-html-scene | `templates/flexbox-axes.html` |
| 131 | `grid-lines-and-spans` | Grid lines and spans | CodeLaunch designs | fixed-html-scene | `templates/grid-lines-and-spans.html` |
| 132 | `dom-tree-and-html-source` | DOM tree and HTML source | CodeLaunch designs | fixed-html-scene | `templates/dom-tree-and-html-source.html` |
| 133 | `git-three-zones` | Git three zones | CodeLaunch designs | fixed-html-scene | `templates/git-three-zones.html` |
| 134 | `live-code-to-live-render` | Live code to live render | CodeLaunch designs | fixed-html-scene | `templates/live-code-to-live-render.html` |
| 135 | `variable-box-farm` | Variable box farm | CodeLaunch designs | fixed-html-scene | `templates/variable-box-farm.html` |
| 136 | `decision-fork-if-else-flowchart` | Decision fork (if/else flowchart) | CodeLaunch designs | fixed-html-scene | `templates/decision-fork-if-else-flowchart.html` |
| 137 | `loop-execution-cycle-with-exit` | Loop execution cycle with exit | CodeLaunch designs | fixed-html-scene | `templates/loop-execution-cycle-with-exit.html` |
| 138 | `function-machine` | Function machine | CodeLaunch designs | fixed-html-scene | `templates/function-machine.html` |
| 139 | `promise-traffic-light-and-async-await` | Promise traffic light and async/await | CodeLaunch designs | fixed-html-scene | `templates/promise-traffic-light-and-async-await.html` |
| 140 | `class-blueprint-to-instances` | Class blueprint to instances | CodeLaunch designs | fixed-html-scene | `templates/class-blueprint-to-instances.html` |
| 141 | `python-notebook-cell-to-output` | Python notebook cell to output | CodeLaunch designs | fixed-html-scene | `templates/python-notebook-cell-to-output.html` |
| 142 | `string-slice-ruler` | String slice ruler | CodeLaunch designs | fixed-html-scene | `templates/string-slice-ruler.html` |
| 143 | `try-except-and-finally-dual-path` | Try, except and finally dual path | CodeLaunch designs | fixed-html-scene | `templates/try-except-and-finally-dual-path.html` |
| 144 | `react-partial-re-render` | React partial re-render | CodeLaunch designs | fixed-html-scene | `templates/react-partial-re-render.html` |
| 145 | `component-tree-and-rendered-ui` | Component tree and rendered UI | CodeLaunch designs | fixed-html-scene | `templates/component-tree-and-rendered-ui.html` |
| 146 | `next-js-server-and-client-boundary` | Next.js server and client boundary | CodeLaunch designs | fixed-html-scene | `templates/next-js-server-and-client-boundary.html` |
| 147 | `useeffect-lifecycle-timeline` | useEffect lifecycle timeline | CodeLaunch designs | fixed-html-scene | `templates/useeffect-lifecycle-timeline.html` |
| 148 | `sql-query-to-result-grid` | SQL query to result grid | CodeLaunch designs | fixed-html-scene | `templates/sql-query-to-result-grid.html` |
| 149 | `erd-with-crow-s-foot` | ERD with crow's foot | CodeLaunch designs | fixed-html-scene | `templates/erd-with-crow-s-foot.html` |
| 150 | `sql-clause-anatomy` | SQL clause anatomy | CodeLaunch designs | fixed-html-scene | `templates/sql-clause-anatomy.html` |
| 151 | `three-tier-architecture-stack` | Three-tier architecture stack | CodeLaunch designs | fixed-html-scene | `templates/three-tier-architecture-stack.html` |
| 152 | `docker-build-run-and-port` | Docker build, run and port | CodeLaunch designs | fixed-html-scene | `templates/docker-build-run-and-port.html` |
| 153 | `merge-conflict-resolution` | Merge conflict resolution | CodeLaunch designs | fixed-html-scene | `templates/merge-conflict-resolution.html` |
| 154 | `owasp-radial-threat-map` | OWASP radial threat map | CodeLaunch designs | fixed-html-scene | `templates/owasp-radial-threat-map.html` |
| 155 | `ci-cd-pipeline-with-failure-halt` | CI/CD pipeline with failure halt | CodeLaunch designs | fixed-html-scene | `templates/ci-cd-pipeline-with-failure-halt.html` |
| 156 | `container-versus-vm-layers` | Container versus VM layers | CodeLaunch designs | fixed-html-scene | `templates/container-versus-vm-layers.html` |
| 157 | `docker-layer-cache` | Docker layer cache | CodeLaunch designs | fixed-html-scene | `templates/docker-layer-cache.html` |
| 158 | `observability-three-signals` | Observability: three signals | CodeLaunch designs | fixed-html-scene | `templates/observability-three-signals.html` |
| 159 | `full-stack-architecture-template` | Full-stack architecture template | CodeLaunch designs | fixed-html-scene | `templates/full-stack-architecture-template.html` |
| 160 | `git-branch-pull-request-and-merge` | Git branch, pull request and merge | CodeLaunch designs | fixed-html-scene | `templates/git-branch-pull-request-and-merge.html` |
| 161 | `queryselector` | querySelector | CodeLaunch designs | fixed-html-scene | `templates/queryselector.html` |
| 162 | `events-and-listeners` | Events and listeners | CodeLaunch designs | fixed-html-scene | `templates/events-and-listeners.html` |
| 163 | `git-commit-chain-and-push` | Git commit chain and push | CodeLaunch designs | fixed-html-scene | `templates/git-commit-chain-and-push.html` |
| 164 | `browser-console` | Browser console | CodeLaunch designs | fixed-html-scene | `templates/browser-console.html` |
| 165 | `network-tab` | Network tab | CodeLaunch designs | fixed-html-scene | `templates/network-tab.html` |
| 166 | `variable-scope` | Variable scope | CodeLaunch designs | fixed-html-scene | `templates/variable-scope.html` |
| 167 | `arrays` | Arrays | CodeLaunch designs | fixed-html-scene | `templates/arrays.html` |
| 168 | `objects` | Objects | CodeLaunch designs | fixed-html-scene | `templates/objects.html` |
| 169 | `fetch-and-json` | Fetch and JSON | CodeLaunch designs | fixed-html-scene | `templates/fetch-and-json.html` |
| 170 | `python-indentation` | Python indentation | CodeLaunch designs | fixed-html-scene | `templates/python-indentation.html` |
| 171 | `virtual-environments` | Virtual environments | CodeLaunch designs | fixed-html-scene | `templates/virtual-environments.html` |
| 172 | `lists-and-tuples` | Lists and tuples | CodeLaunch designs | fixed-html-scene | `templates/lists-and-tuples.html` |
| 173 | `dictionaries` | Dictionaries | CodeLaunch designs | fixed-html-scene | `templates/dictionaries.html` |
| 174 | `reading-and-writing-files` | Reading and writing files | CodeLaunch designs | fixed-html-scene | `templates/reading-and-writing-files.html` |
| 175 | `auth-flow-sequence` | Auth flow sequence | CodeLaunch designs | fixed-html-scene | `templates/auth-flow-sequence.html` |
| 176 | `join-venn-and-table-merge` | JOIN Venn and table merge | CodeLaunch designs | fixed-html-scene | `templates/join-venn-and-table-merge.html` |
| 177 | `hashing-one-way-machine` | Hashing one-way machine | CodeLaunch designs | fixed-html-scene | `templates/hashing-one-way-machine.html` |
| 178 | `rbac-permission-matrix` | RBAC permission matrix | CodeLaunch designs | fixed-html-scene | `templates/rbac-permission-matrix.html` |
| 179 | `index-versus-table-scan` | Index versus table scan | CodeLaunch designs | fixed-html-scene | `templates/index-versus-table-scan.html` |
| 180 | `transactions` | Transactions | CodeLaunch designs | fixed-html-scene | `templates/transactions.html` |
| 181 | `sql-injection-defence` | SQL injection defence | CodeLaunch designs | fixed-html-scene | `templates/sql-injection-defence.html` |
| 182 | `loading-error-and-empty-states` | Loading, error and empty states | CodeLaunch designs | fixed-html-scene | `templates/loading-error-and-empty-states.html` |
| 183 | `server-and-client-rendering` | Server and client rendering | CodeLaunch designs | fixed-html-scene | `templates/server-and-client-rendering.html` |
| 184 | `virtual-environment-bubbles` | Virtual environment bubbles | CodeLaunch designs | fixed-html-scene | `templates/virtual-environment-bubbles.html` |
| 185 | `join-venn-circles-with-result` | JOIN Venn circles with result | CodeLaunch designs | fixed-html-scene | `templates/join-venn-circles-with-result.html` |
| 186 | `network-timing-waterfall` | Network timing waterfall | CodeLaunch designs | fixed-html-scene | `templates/network-timing-waterfall.html` |
