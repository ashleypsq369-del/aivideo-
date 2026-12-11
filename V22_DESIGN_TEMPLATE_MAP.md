# v22 design-template catalogue

Source audited: C:/Users/User/Downloads/ai_studio_designs_v22.html.
The audit copy is aivideo/design_stage_v22_source.html. The active engine file remains aivideo/design_stage_v18.html for compatibility, but its renderer content is the v22 design system.

## Counts

| What is counted | Count | Meaning |
|---|---:|---|
| Registered DZ teaching designs | 64 | Concrete authoritative mapped designs (d-01 through d-66, with reserved gaps; dNN is a placeholder) |
| DZ registry entries including placeholder | 65 | The Python registry includes one non-rendered dNN fallback entry |
| Actual DZ HTML fragments | 64 | template id=dNN fragments; placeholder dNN is excluded |
| Runtime template bank | 186 | All v22 templates available to the renderer, including intro, cards, windows, diagrams and DZ designs |
| Lesson range | 130 | L001-L130; a lesson can use several designs and role cards |

The 186 runtime templates are grouped as follows:

| Runtime group | Templates |
|---|---:|
| Intro & titles | 5 |
| Video layouts | 9 |
| Scene designs | 4 |
| Pages | 20 |
| Code & terminals | 5 |
| Browser & DevTools | 5 |
| Diagrams | 16 |
| Web concepts | 19 |
| Programming concepts | 5 |
| Data, backend & security | 3 |
| Databases | 10 |
| React & full stack | 10 |
| Engineering & delivery | 3 |
| Tool windows | 8 |
| CodeLaunch design-stage (DZ) | 64 |
| **Total** | **186** |

## Where and when the engine uses them

1. **Intro/title** - the #hero title card is rendered first for every lesson.
2. **Objectives** - the lesson-specific objective card follows the title; narration reads the objective list naturally without saying the words learning objectives.
3. **Concept explanation** - mapped DZ designs are used for explain, hook, orientation, or worked_example scenes when their lesson and subject signals match.
4. **Demonstration** - authored browser, VS Code, terminal, document, DevTools, code and live-render cards are used when the manuscript asks the learner to watch a real action.
5. **Guided practice, checks, misconception/debug and recap** - these use the dedicated role renderers (gp, check, misconception, recap) so an explanation is not replaced by a generic diagram.
6. **Outcome/close** - the deliverable and next step use the outcome card rather than reusing the intro or recap.

Selection priority is: explicit visual.dz_design -> lesson candidate list scored by scene title/narration/subject -> global subject match -> role renderer fallback. Authored visuals can set skip_dz when a real browser/editor/terminal capture is required.

## Registered DZ designs and lesson routing

The lesson IDs in each row are the lessons where that design is eligible. The subject signals are the matching terms used by the selector.

| ID | Design | Lesson IDs | Subject signals |
|---|---|---|---|
| d-01 | HTTP request and response | L001, L034, L036, L054, L061, L020 | http, request, response, server, browser, fetch, api |
| d-02 | DNS lookup | L020, L080 | dns, domain, ip, address, resolver, lookup |
| d-03 | HTML skeleton | L002, L006, L009 | html, head, body, structure, skeleton, doctype, title |
| d-04 | Tag anatomy | L002, L007 | tag, opening, closing, attribute, anatomy, element |
| d-05 | Folder tree and terminal | L001, L003, L008, L029, L041, L056 | folder, file, terminal, pwd, ls, directory, tree, project |
| d-06 | Relative file path | L003, L008, L049 | path, relative, href, src, file, folder, ../, images |
| d-07 | CSS box model | L011 | box model, margin, border, padding, content, box-sizing, css |
| d-08 | Flexbox axes | L013 | flexbox, flex, justify-content, align-items, main axis, cross axis, gap, alignment |
| d-09 | Grid lines and spans | L014 | grid, css grid, column, row, track, tracks, span, line |
| d-10 | DOM tree and HTML source | L016, L031, L032 | dom, tree, node, element, html, source, textcontent, mutation |
| d-11 | querySelector | L016, L031, L032 | queryselector, selector, find, dom, element, css selector |
| d-12 | Events and listeners | L017, L033 | event, listener, addeventlistener, click, handler, dom |
| d-13 | Git three zones | L018, L112 | git, working tree, staging, repository, add, commit, reset |
| d-14 | Git commit chain and push | L018, L019, L112 | git, commit, chain, push, history, head, main, branch |
| d-15 | Variable box farm | L021, L042 | variable, const, let, type, number, string, boolean, declare |
| d-16 | Decision fork | L022, L043, L051 | if, else, condition, branch, decision, truthiness, boolean |
| d-17 | Loop execution cycle with exit | L023, L043 | loop, for, while, iteration, counter, exit, body |
| d-18 | Function machine | L024, L044, L052 | function, parameter, return, call, argument, reusable |
| d-19 | Live code to live render | L001, L002, L003, L004, L005, L006, L007, L008, L009, L011, L012, L013, L014, L015, L016, L017 | html, css, javascript, editor, browser, live, render, vscode |
| d-21 | Browser console | L005, L021, L031 | console, javascript, expression, referenceerror, devtools, repl |
| d-22 | Network tab | L020, L034, L036 | network, devtools, request, waterfall, timing, 404, status |
| d-23 | Promise traffic light and async/await | L035, L036, L077 | promise, async, await, pending, fulfilled, rejected, fetch, upload |
| d-24 | Class blueprint to instances | L052, L082, L107 | class, instance, object, blueprint, init, self, method, oop |
| d-25 | SQL query to result grid | L064, L065, L066, L067, L068 | sql, select, from, where, order by, query, result, grid |
| d-26 | Variable scope | L025 | scope, variable, function, global, local, closure |
| d-27 | React partial re-render | L082, L083, L084, L085, L086, L097, L098 | react, re-render, state, setstate, virtual dom, diff, component, controlled input |
| d-28 | Auth flow sequence | L071, L072, L073, L094 | auth, login, jwt, token, password, hash, authorization, bearer |
| d-29 | Docker build, run and port | L117, L118, L119, L120, L128 | docker, dockerfile, build, run, port, container, image, layers |
| d-30 | Merge conflict resolution | L018, L112, L128 | git, merge, conflict, branch, markers, resolve |
| d-31 | Python indentation | L043 | indentation, python, block, colon, if, indent, error |
| d-32 | ERD with crow's foot | L063, L075, L064, L065 | erd, entity, relationship, foreign key, primary key, table, sql, database |
| d-33 | JOIN Venn and table merge | L065 | join, inner join, left join, sql, venn, table, overlap |
| d-34 | Hashing one-way machine | L071 | hash, bcrypt, password, plaintext, salt, one-way, security |
| d-35 | RBAC permission matrix | L074 | rbac, role, permission, admin, editor, viewer, access control |
| d-36 | Index versus table scan | L076 | index, scan, database, performance, query, btree, b-tree |
| d-37 | Component tree and rendered UI | L082, L083, L088 | component, tree, react, render, jsx, hierarchy, props |
| d-38 | Loading, error and empty states | L088, L116 | loading, error, empty, state, ui, fetch, spinner, timeout |
| d-39 | Python notebook cell to output | L041, L042, L043, L044, L045, L046, L047, L048, L049, L050, L051, L052, L053, L054, L055, L056, L057, L058, L059, L060 | python, notebook, jupyter, cell, output, venv, repl, pip |
| d-40 | String slice ruler | L048 | string, slice, index, python, ruler, substring, negative index |
| d-41 | Try, except and finally dual path | L051, L035 | try, except, finally, exception, error, python, path |
| d-42 | Virtual environments (terminal) | L050 | venv, virtualenv, pip, python, environment, activate, packages |
| d-43 | Server and client rendering | L091, L092 | csr, ssr, ssg, rendering, nextjs, server, client, static |
| d-44 | Next.js server and client boundary | L091, L092 | nextjs, server component, client component, use client, boundary, react |
| d-45 | OWASP radial threat map | L113, L074, L079 | owasp, security, injection, xss, csrf, authentication, access control, threat |
| d-46 | CI/CD pipeline with failure halt | L109, L110, L117, L118, L123 | cicd, pipeline, tests, testing, unit, integration, e2e, test pyramid |
| d-47 | Container versus VM layers | L119 | container, vm, docker, virtual machine, hypervisor, kernel, layers |
| d-48 | Docker layer cache | L119 | docker, layer, cache, dockerfile, build, rebuild, cached |
| d-49 | Observability: three signals | L111, L120 | observability, logs, metrics, traces, monitoring, alert, production |
| d-50 | Full-stack architecture template | L101, L105, L121, L125, L126, L127, L128, L129, L130 | fullstack, architecture, react, fastapi, postgresql, jwt, api, capstone |
| d-51 | Lists and tuples | L046 | list, tuple, python, mutable, immutable, append, sequence |
| d-52 | Git branch, pull request and merge | L112, L018 | git, branch, pull request, pr, merge, review, feature |
| d-53 | Arrays | L026, L037 | array, index, push, map, javascript, list, search, filter |
| d-55 | Dictionaries | L055 | dictionary, dict, key, value, python, lookup, hash |
| d-56 | Reading and writing files | L056 | file, open, read, write, python, with, path, csv |
| d-57 | Objects | L027 | object, property, key, value, javascript, destructure, dot notation |
| d-58 | Fetch and JSON | L036 | fetch, json, promise, then, catch, async, http, api |
| d-59 | SQL clause anatomy | L064 | sql, select, from, where, order by, clause, colour, syntax |
| d-60 | Three-tier architecture stack | L061, L095, L101 | architecture, browser, api, database, tier, http, json, sql |
| d-61 | Transactions | L078 | transaction, begin, commit, rollback, sql, database, acid |
| d-62 | SQL injection defence | L079 | sql injection, security, parameterised query, user input, safe, unsafe |
| d-63 | useEffect lifecycle timeline | L086 | useeffect, lifecycle, mount, unmount, cleanup, dependency, react |
| d-64 | Virtual environment bubbles | L041, L050 | venv, virtualenv, python, environment, bubble, packages, isolate |
| d-65 | JOIN Venn circles with result | L065 | join, inner join, left join, sql, venn, table, overlap, null |
| d-66 | Network timing waterfall | L005, L034, L090 | network, waterfall, timing, dns, ttfb, download, devtools, performance |
| dNN | Generic design placeholder |  |  |

## Compact lesson-to-design index

This is the reverse map for quick review. Lessons not listed here still receive the title/objectives and role-based cards; they simply have no registered DZ candidate.

    lesson: design IDs
    L001: d-01, d-05, d-19
    L002: d-03, d-04, d-19
    L003: d-05, d-06, d-19
    L004: d-19
    L005: d-19, d-21, d-66
    L006: d-03, d-19
    L007: d-04, d-19
    L008: d-05, d-06, d-19
    L009: d-03, d-19
    L011: d-07, d-19
    L012: d-19
    L013: d-08, d-19
    L014: d-09, d-19
    L015: d-19
    L016: d-10, d-11, d-19
    L017: d-12, d-19
    L018: d-13, d-14, d-30, d-52
    L019: d-14
    L020: d-01, d-02, d-22
    L021: d-15, d-21
    L022: d-16
    L023: d-17
    L024: d-18
    L025: d-26
    L026: d-53
    L027: d-57
    L029: d-05
    L031: d-10, d-11, d-21
    L032: d-10, d-11
    L033: d-12
    L034: d-01, d-22, d-66
    L035: d-23, d-41
    L036: d-01, d-22, d-23, d-58
    L037: d-53
    L041: d-05, d-39, d-64
    L042: d-15, d-39
    L043: d-16, d-17, d-31, d-39
    L044: d-18, d-39
    L045: d-39
    L046: d-39, d-51
    L047: d-39
    L048: d-39, d-40
    L049: d-06, d-39
    L050: d-39, d-42, d-64
    L051: d-16, d-39, d-41
    L052: d-18, d-24, d-39
    L053: d-39
    L054: d-01, d-39
    L055: d-39, d-55
    L056: d-05, d-39, d-56
    L057: d-39
    L058: d-39
    L059: d-39
    L060: d-39
    L061: d-01, d-60
    L063: d-32
    L064: d-25, d-32, d-59
    L065: d-25, d-32, d-33, d-65
    L066: d-25
    L067: d-25
    L068: d-25
    L071: d-28, d-34
    L072: d-28
    L073: d-28
    L074: d-35, d-45
    L075: d-32
    L076: d-36
    L077: d-23
    L078: d-61
    L079: d-45, d-62
    L080: d-02
    L082: d-24, d-27, d-37
    L083: d-27, d-37
    L084: d-27
    L085: d-27
    L086: d-27, d-63
    L088: d-37, d-38
    L090: d-66
    L091: d-43, d-44
    L092: d-43, d-44
    L094: d-28
    L095: d-60
    L097: d-27
    L098: d-27
    L101: d-50, d-60
    L105: d-50
    L107: d-24
    L109: d-46
    L110: d-46
    L111: d-49
    L112: d-13, d-14, d-30, d-52
    L113: d-45
    L116: d-38
    L117: d-29, d-46
    L118: d-29, d-46
    L119: d-29, d-47, d-48
    L120: d-29, d-49
    L121: d-50
    L123: d-46
    L125: d-50
    L126: d-50
    L127: d-50
    L128: d-29, d-30, d-50
    L129: d-50
    L130: d-50

## L001 routing example

For L001 (How the Web Works, VS Code, Files & Terminal), the intended path is:

intro/title -> objectives -> d-05 Folder tree and terminal -> d-01 HTTP request and response -> authored VS Code/editor/terminal demonstrations -> guided practice -> check -> recap -> outcome.

This keeps the file/terminal concept separate from the browser/server concept, and prevents the old generic overview panel from being selected.

## Validation notes

- v22 is the sole active design source; the legacy renderer is not selected by the capture path.
- Captions are rendered outside the design stage so they cannot cover VS Code, terminal, browser or diagram content.
- A design is not selected only because a lesson number matches: its subject signals and scene role must also match.
- If a manuscript contains a specific authored visual, that visual wins over a generic DZ candidate.


