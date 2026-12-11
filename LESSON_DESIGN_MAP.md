# CodeLaunch lesson visual routing map

Generated from `curriculum/CodeLaunch/10_lesson_metadata.json` and the active scene dispatcher.

A v18 design is assigned only when the scene concept matches its registered subjects. If no design matches, the engine uses the normal Studio role renderer so it never shows an unrelated diagram.

## Legend

- `d-XX` — matched v18 design-stage visual; slot content is populated from the lesson scene.
- `Studio role renderer` — safe content-specific intro, editor, terminal, browser, practice, debug, check, or recap visual.
- Intro, demonstration, practice, debugging, knowledge-check, and recap scenes remain role-directed; the table below maps concept scenes.

## Lesson map

### L001 — How the Web Works, VS Code, Files & Terminal

Registered candidates: `d-01` HTTP request and response, `d-05` Folder tree and terminal, `d-19` Live code to live render

- **browser/server mental model** → `d-01` HTTP request and response
- **VS Code interface** → `d-19` Live code to live render
- **folders and files** → `d-05` Folder tree and terminal
- **pwd and ls** → `d-05` Folder tree and terminal

Non-concept scenes: intro card → demonstrations → guided practice → debugging → knowledge check → recap, selected by teaching role.

### L002 — HTML Structure, Elements & Nesting

Registered candidates: `d-03` HTML skeleton, `d-04` Tag anatomy, `d-19` Live code to live render

- **DOCTYPE** → `d-03` HTML skeleton
- **html/head/body** → `d-03` HTML skeleton
- **elements and tags** → `d-04` Tag anatomy
- **semantic hierarchy** → Studio role renderer (safe fallback; no matched v18 design)
- **nesting** → Studio role renderer (safe fallback; no matched v18 design)

Non-concept scenes: intro card → demonstrations → guided practice → debugging → knowledge check → recap, selected by teaching role.

### L003 — Links, File Paths, Images & Navigation

Registered candidates: `d-05` Folder tree and terminal, `d-06` Relative file path, `d-19` Live code to live render

- **attributes** → Studio role renderer (safe fallback; no matched v18 design)
- **href and src** → `d-06` Relative file path
- **relative paths** → `d-06` Relative file path
- **anchor links** → Studio role renderer (safe fallback; no matched v18 design)
- **alt text** → Studio role renderer (safe fallback; no matched v18 design)

Non-concept scenes: intro card → demonstrations → guided practice → debugging → knowledge check → recap, selected by teaching role.

### L004 — CSS Foundations: Selectors, Properties & the Cascade

Registered candidates: `d-19` Live code to live render

- **selectors** → Studio role renderer (safe fallback; no matched v18 design)
- **properties and values** → Studio role renderer (safe fallback; no matched v18 design)
- **inheritance** → Studio role renderer (safe fallback; no matched v18 design)
- **cascade** → Studio role renderer (safe fallback; no matched v18 design)
- **spacing and typography** → Studio role renderer (safe fallback; no matched v18 design)

Non-concept scenes: intro card → demonstrations → guided practice → debugging → knowledge check → recap, selected by teaching role.

### L005 — First JavaScript, DevTools & Week 1 Consolidation

Registered candidates: `d-19` Live code to live render, `d-21` Browser console, `d-66` Network timing waterfall

- **script loading** → Studio role renderer (safe fallback; no matched v18 design)
- **console** → `d-21` Browser console
- **DevTools** → `d-21` Browser console
- **simple statements** → Studio role renderer (safe fallback; no matched v18 design)
- **debugging cycle** → Studio role renderer (safe fallback; no matched v18 design)

Non-concept scenes: intro card → demonstrations → guided practice → debugging → knowledge check → recap, selected by teaching role.

### L006 — Semantic HTML for Real Pages

Registered candidates: `d-03` HTML skeleton, `d-19` Live code to live render

- **header/nav/main/footer** → Studio role renderer (safe fallback; no matched v18 design)
- **article/section/aside** → Studio role renderer (safe fallback; no matched v18 design)
- **semantic choice** → Studio role renderer (safe fallback; no matched v18 design)
- **document outline** → Studio role renderer (safe fallback; no matched v18 design)

Non-concept scenes: intro card → demonstrations → guided practice → debugging → knowledge check → recap, selected by teaching role.

### L007 — Forms and Accessible Inputs

Registered candidates: `d-04` Tag anatomy, `d-19` Live code to live render

- **form** → `d-19` Live code to live render
- **label** → `d-19` Live code to live render
- **input types** → `d-19` Live code to live render
- **name/value** → Studio role renderer (safe fallback; no matched v18 design)
- **required** → `d-19` Live code to live render
- **accessible form controls** → `d-19` Live code to live render

Non-concept scenes: intro card → demonstrations → guided practice → debugging → knowledge check → recap, selected by teaching role.

### L008 — Multi-page Websites & Relative Paths

Registered candidates: `d-05` Folder tree and terminal, `d-06` Relative file path, `d-19` Live code to live render

- **multiple HTML files** → `d-06` Relative file path
- **relative navigation** → `d-06` Relative file path
- **folder structure** → `d-05` Folder tree and terminal
- **index conventions** → Studio role renderer (safe fallback; no matched v18 design)

Non-concept scenes: intro card → demonstrations → guided practice → debugging → knowledge check → recap, selected by teaching role.

### L009 — Images, Media & Accessible Content

Registered candidates: `d-03` HTML skeleton, `d-19` Live code to live render

- **responsive images** → Studio role renderer (safe fallback; no matched v18 design)
- **figure/figcaption** → Studio role renderer (safe fallback; no matched v18 design)
- **image formats** → Studio role renderer (safe fallback; no matched v18 design)
- **alt decisions** → Studio role renderer (safe fallback; no matched v18 design)
- **media embeds** → Studio role renderer (safe fallback; no matched v18 design)

Non-concept scenes: intro card → demonstrations → guided practice → debugging → knowledge check → recap, selected by teaching role.

### L010 — HTML Validation, Accessibility & Week 2 Mini-project

Registered candidates: none

- **validation** → `d-19` Live code to live render
- **keyboard navigation** → Studio role renderer (safe fallback; no matched v18 design)
- **landmarks** → Studio role renderer (safe fallback; no matched v18 design)
- **heading order** → Studio role renderer (safe fallback; no matched v18 design)
- **accessibility inspection** → Studio role renderer (safe fallback; no matched v18 design)

Non-concept scenes: intro card → demonstrations → guided practice → debugging → knowledge check → recap, selected by teaching role.

### L011 — The CSS Box Model

Registered candidates: `d-07` CSS box model, `d-19` Live code to live render

- **content** → `d-07` CSS box model
- **padding** → `d-07` CSS box model
- **border** → `d-07` CSS box model
- **margin** → `d-07` CSS box model
- **box-sizing** → `d-07` CSS box model

Non-concept scenes: intro card → demonstrations → guided practice → debugging → knowledge check → recap, selected by teaching role.

### L012 — Typography, Colour & Design Tokens

Registered candidates: `d-19` Live code to live render

- **font stacks** → Studio role renderer (safe fallback; no matched v18 design)
- **type scale** → Studio role renderer (safe fallback; no matched v18 design)
- **line height** → Studio role renderer (safe fallback; no matched v18 design)
- **CSS custom properties** → `d-19` Live code to live render
- **contrast** → Studio role renderer (safe fallback; no matched v18 design)

Non-concept scenes: intro card → demonstrations → guided practice → debugging → knowledge check → recap, selected by teaching role.

### L013 — Flexbox for One-dimensional Layouts

Registered candidates: `d-08` Flexbox axes, `d-19` Live code to live render

- **flex container** → `d-08` Flexbox axes
- **main/cross axis** → `d-08` Flexbox axes
- **gap** → `d-08` Flexbox axes
- **alignment** → `d-08` Flexbox axes
- **wrapping** → `d-08` Flexbox axes

Non-concept scenes: intro card → demonstrations → guided practice → debugging → knowledge check → recap, selected by teaching role.

### L014 — CSS Grid for Page Layout

Registered candidates: `d-09` Grid lines and spans, `d-19` Live code to live render

- **grid container** → `d-09` Grid lines and spans
- **tracks** → `d-09` Grid lines and spans
- **fr units** → `d-09` Grid lines and spans
- **gap** → `d-09` Grid lines and spans
- **minmax** → `d-09` Grid lines and spans
- **auto-fit** → `d-09` Grid lines and spans

Non-concept scenes: intro card → demonstrations → guided practice → debugging → knowledge check → recap, selected by teaching role.

### L015 — Responsive Design & Mobile-first CSS

Registered candidates: `d-19` Live code to live render

- **viewport** → Studio role renderer (safe fallback; no matched v18 design)
- **media queries** → Studio role renderer (safe fallback; no matched v18 design)
- **fluid sizing** → Studio role renderer (safe fallback; no matched v18 design)
- **breakpoints** → Studio role renderer (safe fallback; no matched v18 design)
- **mobile-first** → Studio role renderer (safe fallback; no matched v18 design)

Non-concept scenes: intro card → demonstrations → guided practice → debugging → knowledge check → recap, selected by teaching role.

### L016 — JavaScript and the DOM

Registered candidates: `d-10` DOM tree and HTML source, `d-11` querySelector, `d-19` Live code to live render

- **DOM tree** → `d-10` DOM tree and HTML source
- **querySelector** → `d-11` querySelector
- **textContent** → `d-10` DOM tree and HTML source
- **classList** → Studio role renderer (safe fallback; no matched v18 design)
- **element references** → `d-10` DOM tree and HTML source

Non-concept scenes: intro card → demonstrations → guided practice → debugging → knowledge check → recap, selected by teaching role.

### L017 — Events, Menus & Simple Form Behaviour

Registered candidates: `d-12` Events and listeners, `d-19` Live code to live render

- **event listeners** → `d-12` Events and listeners
- **click/input/submit** → `d-12` Events and listeners
- **preventDefault** → Studio role renderer (safe fallback; no matched v18 design)
- **class toggling** → Studio role renderer (safe fallback; no matched v18 design)

Non-concept scenes: intro card → demonstrations → guided practice → debugging → knowledge check → recap, selected by teaching role.

### L018 — Git Fundamentals

Registered candidates: `d-13` Git three zones, `d-14` Git commit chain and push, `d-30` Merge conflict resolution, `d-52` Git branch, pull request and merge

- **repository** → `d-13` Git three zones
- **working tree** → `d-13` Git three zones
- **staging** → `d-13` Git three zones
- **commit** → `d-14` Git commit chain and push
- **status/log/diff** → Studio role renderer (safe fallback; no matched v18 design)

Non-concept scenes: intro card → demonstrations → guided practice → debugging → knowledge check → recap, selected by teaching role.

### L019 — GitHub, Remotes & Deployment

Registered candidates: `d-14` Git commit chain and push

- **remote repository** → `d-14` Git commit chain and push
- **push/pull** → `d-14` Git commit chain and push
- **README** → Studio role renderer (safe fallback; no matched v18 design)
- **static deployment** → Studio role renderer (safe fallback; no matched v18 design)

Non-concept scenes: intro card → demonstrations → guided practice → debugging → knowledge check → recap, selected by teaching role.

### L020 — Domains, DNS, HTTPS & Course Project Review

Registered candidates: `d-01` HTTP request and response, `d-02` DNS lookup, `d-22` Network tab

- **domain** → `d-02` DNS lookup
- **DNS records** → `d-02` DNS lookup
- **hosting** → Studio role renderer (safe fallback; no matched v18 design)
- **HTTPS** → `d-01` HTTP request and response
- **production checklist** → Studio role renderer (safe fallback; no matched v18 design)

Non-concept scenes: intro card → demonstrations → guided practice → debugging → knowledge check → recap, selected by teaching role.

### L021 — Variables, Types & Expressions

Registered candidates: `d-15` Variable box farm, `d-21` Browser console

- **let/const** → `d-15` Variable box farm
- **primitive types** → `d-15` Variable box farm
- **operators** → Studio role renderer (safe fallback; no matched v18 design)
- **type coercion** → `d-15` Variable box farm

Non-concept scenes: intro card → demonstrations → guided practice → debugging → knowledge check → recap, selected by teaching role.

### L022 — Conditions, Comparisons & Truthiness

Registered candidates: `d-16` Decision fork

- **if/else** → `d-16` Decision fork
- **comparison operators** → Studio role renderer (safe fallback; no matched v18 design)
- **logical operators** → Studio role renderer (safe fallback; no matched v18 design)
- **truthy/falsy** → Studio role renderer (safe fallback; no matched v18 design)

Non-concept scenes: intro card → demonstrations → guided practice → debugging → knowledge check → recap, selected by teaching role.

### L023 — Loops & Repetition

Registered candidates: `d-17` Loop execution cycle with exit

- **for** → `d-17` Loop execution cycle with exit
- **while** → `d-17` Loop execution cycle with exit
- **for...of** → `d-17` Loop execution cycle with exit
- **iteration** → `d-17` Loop execution cycle with exit
- **loop control** → `d-17` Loop execution cycle with exit

Non-concept scenes: intro card → demonstrations → guided practice → debugging → knowledge check → recap, selected by teaching role.

### L024 — Functions, Parameters, Return Values & Scope

Registered candidates: `d-18` Function machine

- **function declarations** → `d-18` Function machine
- **parameters** → `d-18` Function machine
- **return** → `d-18` Function machine
- **scope** → Studio role renderer (safe fallback; no matched v18 design)
- **pure functions** → `d-18` Function machine

Non-concept scenes: intro card → demonstrations → guided practice → debugging → knowledge check → recap, selected by teaching role.

### L025 — JavaScript Fundamentals Mini-project

Registered candidates: `d-26` Variable scope

- **problem decomposition** → Studio role renderer (safe fallback; no matched v18 design)
- **control flow** → Studio role renderer (safe fallback; no matched v18 design)
- **functions** → `d-26` Variable scope
- **testing by examples** → Studio role renderer (safe fallback; no matched v18 design)

Non-concept scenes: intro card → demonstrations → guided practice → debugging → knowledge check → recap, selected by teaching role.

### L026 — Arrays & Collection Thinking

Registered candidates: `d-53` Arrays

- **arrays** → `d-53` Arrays
- **indexing** → Studio role renderer (safe fallback; no matched v18 design)
- **push/pop** → `d-53` Arrays
- **iteration** → Studio role renderer (safe fallback; no matched v18 design)
- **immutability awareness** → Studio role renderer (safe fallback; no matched v18 design)

Non-concept scenes: intro card → demonstrations → guided practice → debugging → knowledge check → recap, selected by teaching role.

### L027 — Objects & Structured Data

Registered candidates: `d-57` Objects

- **objects** → `d-57` Objects
- **properties** → Studio role renderer (safe fallback; no matched v18 design)
- **methods** → Studio role renderer (safe fallback; no matched v18 design)
- **destructuring** → Studio role renderer (safe fallback; no matched v18 design)
- **nested data** → Studio role renderer (safe fallback; no matched v18 design)

Non-concept scenes: intro card → demonstrations → guided practice → debugging → knowledge check → recap, selected by teaching role.

### L028 — Array Methods: map, filter, find & reduce

Registered candidates: none

- **map** → `d-53` Arrays
- **filter** → `d-53` Arrays
- **find** → `d-11` querySelector
- **some/every** → Studio role renderer (safe fallback; no matched v18 design)
- **reduce** → Studio role renderer (safe fallback; no matched v18 design)

Non-concept scenes: intro card → demonstrations → guided practice → debugging → knowledge check → recap, selected by teaching role.

### L029 — Modules & Code Organisation

Registered candidates: `d-05` Folder tree and terminal

- **export/import** → `d-05` Folder tree and terminal
- **module boundaries** → `d-05` Folder tree and terminal
- **single responsibility** → Studio role renderer (safe fallback; no matched v18 design)
- **file organisation** → `d-05` Folder tree and terminal

Non-concept scenes: intro card → demonstrations → guided practice → debugging → knowledge check → recap, selected by teaching role.

### L030 — Debugging JavaScript Systematically

Registered candidates: none

- **breakpoints** → Studio role renderer (safe fallback; no matched v18 design)
- **console inspection** → `d-21` Browser console
- **stack traces** → `d-49` Observability: three signals
- **hypothesis testing** → `d-46` CI/CD pipeline with failure halt

Non-concept scenes: intro card → demonstrations → guided practice → debugging → knowledge check → recap, selected by teaching role.

### L031 — DOM Querying & Dynamic Rendering

Registered candidates: `d-10` DOM tree and HTML source, `d-11` querySelector, `d-21` Browser console

- **querySelectorAll** → Studio role renderer (safe fallback; no matched v18 design)
- **createElement** → Studio role renderer (safe fallback; no matched v18 design)
- **append** → Studio role renderer (safe fallback; no matched v18 design)
- **templates** → Studio role renderer (safe fallback; no matched v18 design)
- **render functions** → Studio role renderer (safe fallback; no matched v18 design)

Non-concept scenes: intro card → demonstrations → guided practice → debugging → knowledge check → recap, selected by teaching role.

### L032 — Events & Form Validation

Registered candidates: `d-10` DOM tree and HTML source, `d-11` querySelector

- **event object** → Studio role renderer (safe fallback; no matched v18 design)
- **form events** → Studio role renderer (safe fallback; no matched v18 design)
- **validation rules** → Studio role renderer (safe fallback; no matched v18 design)
- **error messages** → Studio role renderer (safe fallback; no matched v18 design)

Non-concept scenes: intro card → demonstrations → guided practice → debugging → knowledge check → recap, selected by teaching role.

### L033 — Application State & localStorage

Registered candidates: `d-12` Events and listeners

- **state** → Studio role renderer (safe fallback; no matched v18 design)
- **serialisation** → Studio role renderer (safe fallback; no matched v18 design)
- **JSON.stringify/parse** → Studio role renderer (safe fallback; no matched v18 design)
- **localStorage** → Studio role renderer (safe fallback; no matched v18 design)

Non-concept scenes: intro card → demonstrations → guided practice → debugging → knowledge check → recap, selected by teaching role.

### L034 — HTTP, JSON & Fetch

Registered candidates: `d-01` HTTP request and response, `d-22` Network tab, `d-66` Network timing waterfall

- **request/response** → `d-01` HTTP request and response
- **HTTP methods** → `d-01` HTTP request and response
- **status codes** → `d-22` Network tab
- **JSON** → Studio role renderer (safe fallback; no matched v18 design)
- **fetch** → `d-01` HTTP request and response

Non-concept scenes: intro card → demonstrations → guided practice → debugging → knowledge check → recap, selected by teaching role.

### L035 — Async/Await & Network Error Handling

Registered candidates: `d-23` Promise traffic light and async/await, `d-41` Try, except and finally dual path

- **promises** → `d-23` Promise traffic light and async/await
- **async/await** → `d-23` Promise traffic light and async/await
- **try/catch** → `d-41` Try, except and finally dual path
- **loading/error states** → `d-41` Try, except and finally dual path

Non-concept scenes: intro card → demonstrations → guided practice → debugging → knowledge check → recap, selected by teaching role.

### L036 — Working with External APIs

Registered candidates: `d-01` HTTP request and response, `d-22` Network tab, `d-23` Promise traffic light and async/await, `d-58` Fetch and JSON

- **API documentation** → `d-01` HTTP request and response
- **query parameters** → Studio role renderer (safe fallback; no matched v18 design)
- **API keys** → `d-01` HTTP request and response
- **rate limits** → Studio role renderer (safe fallback; no matched v18 design)

Non-concept scenes: intro card → demonstrations → guided practice → debugging → knowledge check → recap, selected by teaching role.

### L037 — Search, Filter & Sort Patterns

Registered candidates: `d-53` Arrays

- **derived state** → `d-53` Arrays
- **search normalisation** → `d-53` Arrays
- **sorting comparators** → `d-53` Arrays
- **empty states** → `d-53` Arrays

Non-concept scenes: intro card → demonstrations → guided practice → debugging → knowledge check → recap, selected by teaching role.

### L038 — Accessibility & Performance in Interactive Apps

Registered candidates: none

- **keyboard interaction** → Studio role renderer (safe fallback; no matched v18 design)
- **focus** → Studio role renderer (safe fallback; no matched v18 design)
- **ARIA restraint** → Studio role renderer (safe fallback; no matched v18 design)
- **network/performance inspection** → `d-22` Network tab

Non-concept scenes: intro card → demonstrations → guided practice → debugging → knowledge check → recap, selected by teaching role.

### L039 — Course Project Build Sprint

Registered candidates: none

- **planning** → Studio role renderer (safe fallback; no matched v18 design)
- **feature slicing** → `d-52` Git branch, pull request and merge
- **integration** → `d-46` CI/CD pipeline with failure halt
- **debugging** → Studio role renderer (safe fallback; no matched v18 design)

Non-concept scenes: intro card → demonstrations → guided practice → debugging → knowledge check → recap, selected by teaching role.

### L040 — Testing, Documentation & Deployment

Registered candidates: none

- **manual test cases** → Studio role renderer (safe fallback; no matched v18 design)
- **basic automated tests** → `d-46` CI/CD pipeline with failure halt
- **README** → `d-50` Full-stack architecture template
- **deployment** → Studio role renderer (safe fallback; no matched v18 design)

Non-concept scenes: intro card → demonstrations → guided practice → debugging → knowledge check → recap, selected by teaching role.

### L041 — Python Environment, Terminal & Virtual Environments

Registered candidates: `d-05` Folder tree and terminal, `d-39` Python notebook cell to output, `d-64` Virtual environment bubbles

- **python interpreter** → `d-39` Python notebook cell to output
- **venv** → `d-39` Python notebook cell to output
- **pip** → `d-39` Python notebook cell to output
- **project folder** → `d-05` Folder tree and terminal
- **REPL** → `d-39` Python notebook cell to output

Non-concept scenes: intro card → demonstrations → guided practice → debugging → knowledge check → recap, selected by teaching role.

### L042 — Python Variables, Types & Input/Output

Registered candidates: `d-15` Variable box farm, `d-39` Python notebook cell to output

- **variables** → `d-15` Variable box farm
- **strings/numbers/booleans** → `d-15` Variable box farm
- **input** → Studio role renderer (safe fallback; no matched v18 design)
- **print** → Studio role renderer (safe fallback; no matched v18 design)
- **type conversion** → `d-15` Variable box farm

Non-concept scenes: intro card → demonstrations → guided practice → debugging → knowledge check → recap, selected by teaching role.

### L043 — Python Conditions & Loops

Registered candidates: `d-16` Decision fork, `d-17` Loop execution cycle with exit, `d-31` Python indentation, `d-39` Python notebook cell to output

- **if/elif/else** → `d-16` Decision fork
- **for** → `d-17` Loop execution cycle with exit
- **while** → `d-17` Loop execution cycle with exit
- **range** → Studio role renderer (safe fallback; no matched v18 design)
- **loop control** → `d-17` Loop execution cycle with exit

Non-concept scenes: intro card → demonstrations → guided practice → debugging → knowledge check → recap, selected by teaching role.

### L044 — Functions, Parameters & Scope in Python

Registered candidates: `d-18` Function machine, `d-39` Python notebook cell to output

- **def** → Studio role renderer (safe fallback; no matched v18 design)
- **parameters** → `d-18` Function machine
- **return** → `d-18` Function machine
- **scope** → Studio role renderer (safe fallback; no matched v18 design)
- **docstrings** → Studio role renderer (safe fallback; no matched v18 design)

Non-concept scenes: intro card → demonstrations → guided practice → debugging → knowledge check → recap, selected by teaching role.

### L045 — Python Fundamentals Mini-project

Registered candidates: `d-39` Python notebook cell to output

- **problem decomposition** → Studio role renderer (safe fallback; no matched v18 design)
- **functions** → Studio role renderer (safe fallback; no matched v18 design)
- **control flow** → Studio role renderer (safe fallback; no matched v18 design)
- **input/output** → `d-39` Python notebook cell to output

Non-concept scenes: intro card → demonstrations → guided practice → debugging → knowledge check → recap, selected by teaching role.

### L046 — Lists & Tuples

Registered candidates: `d-39` Python notebook cell to output, `d-51` Lists and tuples

- **lists** → `d-51` Lists and tuples
- **slicing** → Studio role renderer (safe fallback; no matched v18 design)
- **methods** → Studio role renderer (safe fallback; no matched v18 design)
- **tuples** → `d-51` Lists and tuples
- **iteration** → Studio role renderer (safe fallback; no matched v18 design)

Non-concept scenes: intro card → demonstrations → guided practice → debugging → knowledge check → recap, selected by teaching role.

### L047 — Dictionaries & Sets

Registered candidates: `d-39` Python notebook cell to output

- **dict** → Studio role renderer (safe fallback; no matched v18 design)
- **key/value** → Studio role renderer (safe fallback; no matched v18 design)
- **set** → Studio role renderer (safe fallback; no matched v18 design)
- **membership** → Studio role renderer (safe fallback; no matched v18 design)
- **frequency counting** → Studio role renderer (safe fallback; no matched v18 design)

Non-concept scenes: intro card → demonstrations → guided practice → debugging → knowledge check → recap, selected by teaching role.

### L048 — Strings & Text Processing

Registered candidates: `d-39` Python notebook cell to output, `d-40` String slice ruler

- **string methods** → `d-40` String slice ruler
- **split/join** → Studio role renderer (safe fallback; no matched v18 design)
- **formatting** → Studio role renderer (safe fallback; no matched v18 design)
- **regular-expression introduction** → Studio role renderer (safe fallback; no matched v18 design)

Non-concept scenes: intro card → demonstrations → guided practice → debugging → knowledge check → recap, selected by teaching role.

### L049 — Files, Paths, CSV & JSON

Registered candidates: `d-06` Relative file path, `d-39` Python notebook cell to output

- **pathlib** → Studio role renderer (safe fallback; no matched v18 design)
- **open/read/write** → Studio role renderer (safe fallback; no matched v18 design)
- **CSV** → Studio role renderer (safe fallback; no matched v18 design)
- **JSON** → Studio role renderer (safe fallback; no matched v18 design)
- **encoding** → Studio role renderer (safe fallback; no matched v18 design)

Non-concept scenes: intro card → demonstrations → guided practice → debugging → knowledge check → recap, selected by teaching role.

### L050 — Modules, Packages & Reuse

Registered candidates: `d-39` Python notebook cell to output, `d-42` Virtual environments (terminal), `d-64` Virtual environment bubbles

- **imports** → Studio role renderer (safe fallback; no matched v18 design)
- **modules** → Studio role renderer (safe fallback; no matched v18 design)
- **packages** → `d-42` Virtual environments (terminal)
- **__name__** → Studio role renderer (safe fallback; no matched v18 design)
- **dependency management** → Studio role renderer (safe fallback; no matched v18 design)

Non-concept scenes: intro card → demonstrations → guided practice → debugging → knowledge check → recap, selected by teaching role.

### L051 — Exceptions & Defensive Programming

Registered candidates: `d-16` Decision fork, `d-39` Python notebook cell to output, `d-41` Try, except and finally dual path

- **exceptions** → `d-41` Try, except and finally dual path
- **try/except/else/finally** → `d-41` Try, except and finally dual path
- **raise** → Studio role renderer (safe fallback; no matched v18 design)
- **validation** → Studio role renderer (safe fallback; no matched v18 design)

Non-concept scenes: intro card → demonstrations → guided practice → debugging → knowledge check → recap, selected by teaching role.

### L052 — Object-oriented Programming

Registered candidates: `d-18` Function machine, `d-24` Class blueprint to instances, `d-39` Python notebook cell to output

- **classes** → Studio role renderer (safe fallback; no matched v18 design)
- **instances** → `d-24` Class blueprint to instances
- **attributes** → Studio role renderer (safe fallback; no matched v18 design)
- **methods** → `d-24` Class blueprint to instances
- **composition** → Studio role renderer (safe fallback; no matched v18 design)

Non-concept scenes: intro card → demonstrations → guided practice → debugging → knowledge check → recap, selected by teaching role.

### L053 — Testing with pytest

Registered candidates: `d-39` Python notebook cell to output

- **unit tests** → Studio role renderer (safe fallback; no matched v18 design)
- **assertions** → Studio role renderer (safe fallback; no matched v18 design)
- **fixtures** → Studio role renderer (safe fallback; no matched v18 design)
- **test organisation** → Studio role renderer (safe fallback; no matched v18 design)
- **edge cases** → Studio role renderer (safe fallback; no matched v18 design)

Non-concept scenes: intro card → demonstrations → guided practice → debugging → knowledge check → recap, selected by teaching role.

### L054 — APIs with requests

Registered candidates: `d-01` HTTP request and response, `d-39` Python notebook cell to output

- **HTTP client** → `d-01` HTTP request and response
- **requests** → `d-01` HTTP request and response
- **parameters** → Studio role renderer (safe fallback; no matched v18 design)
- **headers** → Studio role renderer (safe fallback; no matched v18 design)
- **JSON** → Studio role renderer (safe fallback; no matched v18 design)

Non-concept scenes: intro card → demonstrations → guided practice → debugging → knowledge check → recap, selected by teaching role.

### L055 — Data Processing with pandas

Registered candidates: `d-39` Python notebook cell to output, `d-55` Dictionaries

- **DataFrame** → Studio role renderer (safe fallback; no matched v18 design)
- **read_csv** → Studio role renderer (safe fallback; no matched v18 design)
- **selection** → Studio role renderer (safe fallback; no matched v18 design)
- **grouping** → Studio role renderer (safe fallback; no matched v18 design)
- **export** → Studio role renderer (safe fallback; no matched v18 design)

Non-concept scenes: intro card → demonstrations → guided practice → debugging → knowledge check → recap, selected by teaching role.

### L056 — Filesystem Automation

Registered candidates: `d-05` Folder tree and terminal, `d-39` Python notebook cell to output, `d-56` Reading and writing files

- **pathlib** → `d-56` Reading and writing files
- **glob** → `d-56` Reading and writing files
- **rename/move/copy** → `d-56` Reading and writing files
- **idempotence** → `d-56` Reading and writing files

Non-concept scenes: intro card → demonstrations → guided practice → debugging → knowledge check → recap, selected by teaching role.

### L057 — API & Web-service Automation

Registered candidates: `d-39` Python notebook cell to output

- **scheduled workflow concepts** → Studio role renderer (safe fallback; no matched v18 design)
- **API loops** → Studio role renderer (safe fallback; no matched v18 design)
- **pagination** → Studio role renderer (safe fallback; no matched v18 design)
- **rate handling** → Studio role renderer (safe fallback; no matched v18 design)

Non-concept scenes: intro card → demonstrations → guided practice → debugging → knowledge check → recap, selected by teaching role.

### L058 — Configuration, CLI Arguments & Logging

Registered candidates: `d-39` Python notebook cell to output

- **argparse** → Studio role renderer (safe fallback; no matched v18 design)
- **configuration** → Studio role renderer (safe fallback; no matched v18 design)
- **environment variables** → Studio role renderer (safe fallback; no matched v18 design)
- **logging** → Studio role renderer (safe fallback; no matched v18 design)

Non-concept scenes: intro card → demonstrations → guided practice → debugging → knowledge check → recap, selected by teaching role.

### L059 — Course Project Build Sprint

Registered candidates: `d-39` Python notebook cell to output

- **project planning** → Studio role renderer (safe fallback; no matched v18 design)
- **integration** → Studio role renderer (safe fallback; no matched v18 design)
- **tests** → Studio role renderer (safe fallback; no matched v18 design)
- **error handling** → Studio role renderer (safe fallback; no matched v18 design)

Non-concept scenes: intro card → demonstrations → guided practice → debugging → knowledge check → recap, selected by teaching role.

### L060 — Packaging, Documentation & Handover

Registered candidates: `d-39` Python notebook cell to output

- **requirements** → Studio role renderer (safe fallback; no matched v18 design)
- **README** → Studio role renderer (safe fallback; no matched v18 design)
- **usage examples** → Studio role renderer (safe fallback; no matched v18 design)
- **project structure** → Studio role renderer (safe fallback; no matched v18 design)

Non-concept scenes: intro card → demonstrations → guided practice → debugging → knowledge check → recap, selected by teaching role.

### L061 — Backend Architecture, HTTP & FastAPI Setup

Registered candidates: `d-01` HTTP request and response, `d-60` Three-tier architecture stack

- **client/server** → `d-01` HTTP request and response
- **HTTP lifecycle** → `d-01` HTTP request and response
- **REST** → Studio role renderer (safe fallback; no matched v18 design)
- **FastAPI** → `d-60` Three-tier architecture stack
- **development server** → `d-01` HTTP request and response

Non-concept scenes: intro card → demonstrations → guided practice → debugging → knowledge check → recap, selected by teaching role.

### L062 — Requests, Responses & Data Models

Registered candidates: none

- **path/query/body parameters** → `d-03` HTML skeleton
- **Pydantic models** → Studio role renderer (safe fallback; no matched v18 design)
- **serialization** → Studio role renderer (safe fallback; no matched v18 design)
- **status codes** → `d-22` Network tab

Non-concept scenes: intro card → demonstrations → guided practice → debugging → knowledge check → recap, selected by teaching role.

### L063 — Relational Data Modelling

Registered candidates: `d-32` ERD with crow's foot

- **entities** → Studio role renderer (safe fallback; no matched v18 design)
- **primary/foreign keys** → `d-32` ERD with crow's foot
- **relationships** → `d-32` ERD with crow's foot
- **normalisation** → Studio role renderer (safe fallback; no matched v18 design)

Non-concept scenes: intro card → demonstrations → guided practice → debugging → knowledge check → recap, selected by teaching role.

### L064 — SQL Fundamentals

Registered candidates: `d-25` SQL query to result grid, `d-32` ERD with crow's foot, `d-59` SQL clause anatomy

- **SELECT** → `d-25` SQL query to result grid
- **INSERT** → Studio role renderer (safe fallback; no matched v18 design)
- **UPDATE** → Studio role renderer (safe fallback; no matched v18 design)
- **DELETE** → Studio role renderer (safe fallback; no matched v18 design)
- **WHERE/ORDER** → `d-25` SQL query to result grid

Non-concept scenes: intro card → demonstrations → guided practice → debugging → knowledge check → recap, selected by teaching role.

### L065 — Joins, Aggregation & Subqueries

Registered candidates: `d-25` SQL query to result grid, `d-32` ERD with crow's foot, `d-33` JOIN Venn and table merge, `d-65` JOIN Venn circles with result

- **JOIN** → `d-33` JOIN Venn and table merge
- **GROUP BY** → Studio role renderer (safe fallback; no matched v18 design)
- **aggregates** → Studio role renderer (safe fallback; no matched v18 design)
- **subqueries** → Studio role renderer (safe fallback; no matched v18 design)

Non-concept scenes: intro card → demonstrations → guided practice → debugging → knowledge check → recap, selected by teaching role.

### L066 — PostgreSQL Setup & Database Tooling

Registered candidates: `d-25` SQL query to result grid

- **PostgreSQL** → Studio role renderer (safe fallback; no matched v18 design)
- **connection strings** → Studio role renderer (safe fallback; no matched v18 design)
- **roles** → Studio role renderer (safe fallback; no matched v18 design)
- **database client** → `d-25` SQL query to result grid

Non-concept scenes: intro card → demonstrations → guided practice → debugging → knowledge check → recap, selected by teaching role.

### L067 — FastAPI + SQLAlchemy Integration

Registered candidates: `d-25` SQL query to result grid

- **ORM** → Studio role renderer (safe fallback; no matched v18 design)
- **engine/session** → Studio role renderer (safe fallback; no matched v18 design)
- **models** → Studio role renderer (safe fallback; no matched v18 design)
- **repositories** → Studio role renderer (safe fallback; no matched v18 design)

Non-concept scenes: intro card → demonstrations → guided practice → debugging → knowledge check → recap, selected by teaching role.

### L068 — CRUD Service Design

Registered candidates: `d-25` SQL query to result grid

- **CRUD** → Studio role renderer (safe fallback; no matched v18 design)
- **service layer** → Studio role renderer (safe fallback; no matched v18 design)
- **repository pattern** → Studio role renderer (safe fallback; no matched v18 design)
- **resource design** → Studio role renderer (safe fallback; no matched v18 design)

Non-concept scenes: intro card → demonstrations → guided practice → debugging → knowledge check → recap, selected by teaching role.

### L069 — Validation, Errors & HTTP Semantics

Registered candidates: none

- **validation** → `d-19` Live code to live render
- **exceptions** → `d-41` Try, except and finally dual path
- **404/400/409** → `d-22` Network tab
- **error schemas** → `d-31` Python indentation

Non-concept scenes: intro card → demonstrations → guided practice → debugging → knowledge check → recap, selected by teaching role.

### L070 — API Documentation & Testing

Registered candidates: none

- **OpenAPI** → Studio role renderer (safe fallback; no matched v18 design)
- **interactive docs** → Studio role renderer (safe fallback; no matched v18 design)
- **API client** → `d-01` HTTP request and response
- **test cases** → Studio role renderer (safe fallback; no matched v18 design)

Non-concept scenes: intro card → demonstrations → guided practice → debugging → knowledge check → recap, selected by teaching role.

### L071 — Authentication Concepts & Password Security

Registered candidates: `d-28` Auth flow sequence, `d-34` Hashing one-way machine

- **identity** → Studio role renderer (safe fallback; no matched v18 design)
- **authentication** → Studio role renderer (safe fallback; no matched v18 design)
- **authorisation** → Studio role renderer (safe fallback; no matched v18 design)
- **hashing** → `d-34` Hashing one-way machine
- **tokens/sessions** → `d-28` Auth flow sequence

Non-concept scenes: intro card → demonstrations → guided practice → debugging → knowledge check → recap, selected by teaching role.

### L072 — Implementing Authentication

Registered candidates: `d-28` Auth flow sequence

- **registration** → Studio role renderer (safe fallback; no matched v18 design)
- **login** → `d-28` Auth flow sequence
- **token handling** → `d-28` Auth flow sequence
- **protected routes** → Studio role renderer (safe fallback; no matched v18 design)

Non-concept scenes: intro card → demonstrations → guided practice → debugging → knowledge check → recap, selected by teaching role.

### L073 — Authorisation & Roles

Registered candidates: `d-28` Auth flow sequence

- **ownership** → Studio role renderer (safe fallback; no matched v18 design)
- **role checks** → Studio role renderer (safe fallback; no matched v18 design)
- **permissions** → Studio role renderer (safe fallback; no matched v18 design)
- **least privilege** → Studio role renderer (safe fallback; no matched v18 design)

Non-concept scenes: intro card → demonstrations → guided practice → debugging → knowledge check → recap, selected by teaching role.

### L074 — Backend Security, CORS, Secrets & Configuration

Registered candidates: `d-35` RBAC permission matrix, `d-45` OWASP radial threat map

- **CORS** → Studio role renderer (safe fallback; no matched v18 design)
- **environment variables** → Studio role renderer (safe fallback; no matched v18 design)
- **secret management** → Studio role renderer (safe fallback; no matched v18 design)
- **input trust boundaries** → Studio role renderer (safe fallback; no matched v18 design)

Non-concept scenes: intro card → demonstrations → guided practice → debugging → knowledge check → recap, selected by teaching role.

### L075 — Transactions, Migrations & Data Integrity

Registered candidates: `d-32` ERD with crow's foot

- **transactions** → Studio role renderer (safe fallback; no matched v18 design)
- **constraints** → Studio role renderer (safe fallback; no matched v18 design)
- **migrations** → Studio role renderer (safe fallback; no matched v18 design)
- **rollback** → Studio role renderer (safe fallback; no matched v18 design)

Non-concept scenes: intro card → demonstrations → guided practice → debugging → knowledge check → recap, selected by teaching role.

### L076 — Indexes & Query Performance

Registered candidates: `d-36` Index versus table scan

- **indexes** → Studio role renderer (safe fallback; no matched v18 design)
- **query plans** → `d-36` Index versus table scan
- **N+1 awareness** → Studio role renderer (safe fallback; no matched v18 design)
- **pagination** → Studio role renderer (safe fallback; no matched v18 design)

Non-concept scenes: intro card → demonstrations → guided practice → debugging → knowledge check → recap, selected by teaching role.

### L077 — Uploads, Background Work & Operational Patterns

Registered candidates: `d-23` Promise traffic light and async/await

- **file uploads** → `d-23` Promise traffic light and async/await
- **background tasks** → `d-23` Promise traffic light and async/await
- **size/type validation** → Studio role renderer (safe fallback; no matched v18 design)
- **job boundaries** → Studio role renderer (safe fallback; no matched v18 design)

Non-concept scenes: intro card → demonstrations → guided practice → debugging → knowledge check → recap, selected by teaching role.

### L078 — Backend Testing

Registered candidates: `d-61` Transactions

- **unit/integration tests** → Studio role renderer (safe fallback; no matched v18 design)
- **test database** → `d-61` Transactions
- **fixtures** → Studio role renderer (safe fallback; no matched v18 design)
- **API tests** → Studio role renderer (safe fallback; no matched v18 design)

Non-concept scenes: intro card → demonstrations → guided practice → debugging → knowledge check → recap, selected by teaching role.

### L079 — Course Project Build & Security Review

Registered candidates: `d-45` OWASP radial threat map, `d-62` SQL injection defence

- **integration** → Studio role renderer (safe fallback; no matched v18 design)
- **security checklist** → `d-45` OWASP radial threat map
- **data integrity** → Studio role renderer (safe fallback; no matched v18 design)
- **documentation** → Studio role renderer (safe fallback; no matched v18 design)

Non-concept scenes: intro card → demonstrations → guided practice → debugging → knowledge check → recap, selected by teaching role.

### L080 — Deploying API + Database

Registered candidates: `d-02` DNS lookup

- **production config** → Studio role renderer (safe fallback; no matched v18 design)
- **managed database** → Studio role renderer (safe fallback; no matched v18 design)
- **HTTPS** → Studio role renderer (safe fallback; no matched v18 design)
- **health check** → Studio role renderer (safe fallback; no matched v18 design)
- **migration run** → Studio role renderer (safe fallback; no matched v18 design)

Non-concept scenes: intro card → demonstrations → guided practice → debugging → knowledge check → recap, selected by teaching role.

### L081 — TypeScript Essentials for JavaScript Developers

Registered candidates: none

- **types** → `d-15` Variable box farm
- **interfaces** → `d-19` Live code to live render
- **unions** → Studio role renderer (safe fallback; no matched v18 design)
- **generics introduction** → Studio role renderer (safe fallback; no matched v18 design)
- **type inference** → `d-15` Variable box farm

Non-concept scenes: intro card → demonstrations → guided practice → debugging → knowledge check → recap, selected by teaching role.

### L082 — React Fundamentals & JSX

Registered candidates: `d-24` Class blueprint to instances, `d-27` React partial re-render, `d-37` Component tree and rendered UI

- **components** → `d-37` Component tree and rendered UI
- **JSX** → `d-37` Component tree and rendered UI
- **rendering** → Studio role renderer (safe fallback; no matched v18 design)
- **component tree** → `d-37` Component tree and rendered UI

Non-concept scenes: intro card → demonstrations → guided practice → debugging → knowledge check → recap, selected by teaching role.

### L083 — Props, Composition & Reuse

Registered candidates: `d-27` React partial re-render, `d-37` Component tree and rendered UI

- **props** → `d-37` Component tree and rendered UI
- **children** → Studio role renderer (safe fallback; no matched v18 design)
- **composition** → Studio role renderer (safe fallback; no matched v18 design)
- **data flow** → Studio role renderer (safe fallback; no matched v18 design)

Non-concept scenes: intro card → demonstrations → guided practice → debugging → knowledge check → recap, selected by teaching role.

### L084 — State & Events in React

Registered candidates: `d-27` React partial re-render

- **useState** → Studio role renderer (safe fallback; no matched v18 design)
- **event handling** → Studio role renderer (safe fallback; no matched v18 design)
- **derived state** → `d-27` React partial re-render
- **state updates** → `d-27` React partial re-render

Non-concept scenes: intro card → demonstrations → guided practice → debugging → knowledge check → recap, selected by teaching role.

### L085 — Forms & Controlled Inputs

Registered candidates: `d-27` React partial re-render

- **controlled inputs** → `d-27` React partial re-render
- **validation** → `d-27` React partial re-render
- **submission** → `d-27` React partial re-render
- **form state** → `d-27` React partial re-render

Non-concept scenes: intro card → demonstrations → guided practice → debugging → knowledge check → recap, selected by teaching role.

### L086 — Effects & Synchronising with External Systems

Registered candidates: `d-27` React partial re-render, `d-63` useEffect lifecycle timeline

- **useEffect** → `d-63` useEffect lifecycle timeline
- **dependencies** → Studio role renderer (safe fallback; no matched v18 design)
- **cleanup** → `d-63` useEffect lifecycle timeline
- **effect misuse** → Studio role renderer (safe fallback; no matched v18 design)

Non-concept scenes: intro card → demonstrations → guided practice → debugging → knowledge check → recap, selected by teaching role.

### L087 — Fetching Data from APIs

Registered candidates: none

- **data fetching** → Studio role renderer (safe fallback; no matched v18 design)
- **loading/error states** → `d-27` React partial re-render
- **abort/cancellation awareness** → Studio role renderer (safe fallback; no matched v18 design)

Non-concept scenes: intro card → demonstrations → guided practice → debugging → knowledge check → recap, selected by teaching role.

### L088 — Routing & Application Structure

Registered candidates: `d-37` Component tree and rendered UI, `d-38` Loading, error and empty states

- **routing** → Studio role renderer (safe fallback; no matched v18 design)
- **layouts** → Studio role renderer (safe fallback; no matched v18 design)
- **navigation** → Studio role renderer (safe fallback; no matched v18 design)
- **feature organisation** → Studio role renderer (safe fallback; no matched v18 design)

Non-concept scenes: intro card → demonstrations → guided practice → debugging → knowledge check → recap, selected by teaching role.

### L089 — Reusable UI & Design Systems

Registered candidates: none

- **component API** → `d-01` HTTP request and response
- **variants** → Studio role renderer (safe fallback; no matched v18 design)
- **tokens** → `d-28` Auth flow sequence
- **composition** → Studio role renderer (safe fallback; no matched v18 design)

Non-concept scenes: intro card → demonstrations → guided practice → debugging → knowledge check → recap, selected by teaching role.

### L090 — Accessibility, Loading & Error UX

Registered candidates: `d-66` Network timing waterfall

- **focus** → Studio role renderer (safe fallback; no matched v18 design)
- **semantic components** → Studio role renderer (safe fallback; no matched v18 design)
- **error boundaries concepts** → Studio role renderer (safe fallback; no matched v18 design)
- **skeleton/status feedback** → Studio role renderer (safe fallback; no matched v18 design)

Non-concept scenes: intro card → demonstrations → guided practice → debugging → knowledge check → recap, selected by teaching role.

### L091 — Next.js Architecture: Server and Client Responsibilities

Registered candidates: `d-43` Server and client rendering, `d-44` Next.js server and client boundary

- **routing** → Studio role renderer (safe fallback; no matched v18 design)
- **server/client components concepts** → `d-43` Server and client rendering
- **rendering choices** → `d-43` Server and client rendering
- **project structure** → Studio role renderer (safe fallback; no matched v18 design)

Non-concept scenes: intro card → demonstrations → guided practice → debugging → knowledge check → recap, selected by teaching role.

### L092 — Data Loading & Rendering Strategies

Registered candidates: `d-43` Server and client rendering, `d-44` Next.js server and client boundary

- **server data fetching** → `d-43` Server and client rendering
- **client fetching** → `d-43` Server and client rendering
- **caching concepts** → Studio role renderer (safe fallback; no matched v18 design)
- **freshness** → Studio role renderer (safe fallback; no matched v18 design)

Non-concept scenes: intro card → demonstrations → guided practice → debugging → knowledge check → recap, selected by teaching role.

### L093 — Forms, Mutations & Validation

Registered candidates: none

- **form submission** → `d-19` Live code to live render
- **server-side validation** → `d-01` HTTP request and response
- **mutations** → `d-10` DOM tree and HTML source
- **optimistic UI concepts** → Studio role renderer (safe fallback; no matched v18 design)

Non-concept scenes: intro card → demonstrations → guided practice → debugging → knowledge check → recap, selected by teaching role.

### L094 — Authentication Integration

Registered candidates: `d-28` Auth flow sequence

- **session/token integration** → `d-28` Auth flow sequence
- **protected routes** → Studio role renderer (safe fallback; no matched v18 design)
- **identity state** → Studio role renderer (safe fallback; no matched v18 design)

Non-concept scenes: intro card → demonstrations → guided practice → debugging → knowledge check → recap, selected by teaching role.

### L095 — Full-stack Data Integration

Registered candidates: `d-60` Three-tier architecture stack

- **API client layer** → `d-60` Three-tier architecture stack
- **typed data** → Studio role renderer (safe fallback; no matched v18 design)
- **CRUD UI** → Studio role renderer (safe fallback; no matched v18 design)
- **error propagation** → Studio role renderer (safe fallback; no matched v18 design)

Non-concept scenes: intro card → demonstrations → guided practice → debugging → knowledge check → recap, selected by teaching role.

### L096 — Search, Pagination & Data-heavy Interfaces

Registered candidates: none

- **query state** → `d-25` SQL query to result grid
- **pagination** → Studio role renderer (safe fallback; no matched v18 design)
- **filters** → `d-53` Arrays
- **URL state** → `d-27` React partial re-render

Non-concept scenes: intro card → demonstrations → guided practice → debugging → knowledge check → recap, selected by teaching role.

### L097 — Application Performance

Registered candidates: `d-27` React partial re-render

- **bundle awareness** → Studio role renderer (safe fallback; no matched v18 design)
- **render profiling** → Studio role renderer (safe fallback; no matched v18 design)
- **image optimisation** → Studio role renderer (safe fallback; no matched v18 design)
- **caching** → Studio role renderer (safe fallback; no matched v18 design)

Non-concept scenes: intro card → demonstrations → guided practice → debugging → knowledge check → recap, selected by teaching role.

### L098 — Testing React Components

Registered candidates: `d-27` React partial re-render

- **component tests** → `d-27` React partial re-render
- **user-event style tests** → Studio role renderer (safe fallback; no matched v18 design)
- **mocking boundaries** → Studio role renderer (safe fallback; no matched v18 design)

Non-concept scenes: intro card → demonstrations → guided practice → debugging → knowledge check → recap, selected by teaching role.

### L099 — End-to-end Testing Concepts

Registered candidates: none

- **critical journeys** → Studio role renderer (safe fallback; no matched v18 design)
- **browser automation** → `d-01` HTTP request and response
- **test data** → Studio role renderer (safe fallback; no matched v18 design)
- **flakiness** → Studio role renderer (safe fallback; no matched v18 design)

Non-concept scenes: intro card → demonstrations → guided practice → debugging → knowledge check → recap, selected by teaching role.

### L100 — Deployment & Environment Management

Registered candidates: none

- **build** → `d-29` Docker build, run and port
- **environment variables** → `d-15` Variable box farm
- **preview/production** → `d-49` Observability: three signals
- **deployment checks** → Studio role renderer (safe fallback; no matched v18 design)

Non-concept scenes: intro card → demonstrations → guided practice → debugging → knowledge check → recap, selected by teaching role.

### L101 — Full-stack Project: Scope & Architecture

Registered candidates: `d-50` Full-stack architecture template, `d-60` Three-tier architecture stack

- **requirements** → Studio role renderer (safe fallback; no matched v18 design)
- **user stories** → Studio role renderer (safe fallback; no matched v18 design)
- **data model** → Studio role renderer (safe fallback; no matched v18 design)
- **architecture diagram** → `d-50` Full-stack architecture template

Non-concept scenes: intro card → demonstrations → guided practice → debugging → knowledge check → recap, selected by teaching role.

### L102 — Full-stack Project Build I

Registered candidates: none

- **vertical slice** → `d-40` String slice ruler
- **authentication** → `d-45` OWASP radial threat map
- **core data flow** → Studio role renderer (safe fallback; no matched v18 design)
- **incremental integration** → `d-46` CI/CD pipeline with failure halt

Non-concept scenes: intro card → demonstrations → guided practice → debugging → knowledge check → recap, selected by teaching role.

### L103 — Full-stack Project Build II

Registered candidates: none

- **feature integration** → `d-46` CI/CD pipeline with failure halt
- **edge cases** → Studio role renderer (safe fallback; no matched v18 design)
- **state/error handling** → `d-27` React partial re-render

Non-concept scenes: intro card → demonstrations → guided practice → debugging → knowledge check → recap, selected by teaching role.

### L104 — Hardening, Accessibility & Code Review

Registered candidates: none

- **a11y audit** → Studio role renderer (safe fallback; no matched v18 design)
- **security checks** → `d-34` Hashing one-way machine
- **peer/self review** → `d-24` Class blueprint to instances
- **refactoring** → Studio role renderer (safe fallback; no matched v18 design)

Non-concept scenes: intro card → demonstrations → guided practice → debugging → knowledge check → recap, selected by teaching role.

### L105 — Documentation, Demo & Course Assessment

Registered candidates: `d-50` Full-stack architecture template

- **README** → `d-50` Full-stack architecture template
- **architecture note** → `d-50` Full-stack architecture template
- **demo script** → `d-50` Full-stack architecture template
- **deployment evidence** → `d-50` Full-stack architecture template

Non-concept scenes: intro card → demonstrations → guided practice → debugging → knowledge check → recap, selected by teaching role.

### L106 — Software Architecture & Separation of Concerns

Registered candidates: none

- **layers/modules** → `d-05` Folder tree and terminal
- **coupling/cohesion** → Studio role renderer (safe fallback; no matched v18 design)
- **boundaries** → Studio role renderer (safe fallback; no matched v18 design)
- **dependency direction** → `d-63` useEffect lifecycle timeline

Non-concept scenes: intro card → demonstrations → guided practice → debugging → knowledge check → recap, selected by teaching role.

### L107 — Refactoring & Technical Debt

Registered candidates: `d-24` Class blueprint to instances

- **code smells** → Studio role renderer (safe fallback; no matched v18 design)
- **safe refactoring** → Studio role renderer (safe fallback; no matched v18 design)
- **incremental change** → Studio role renderer (safe fallback; no matched v18 design)
- **regression protection** → Studio role renderer (safe fallback; no matched v18 design)

Non-concept scenes: intro card → demonstrations → guided practice → debugging → knowledge check → recap, selected by teaching role.

### L108 — Readable Code, Interfaces & Documentation

Registered candidates: none

- **naming** → Studio role renderer (safe fallback; no matched v18 design)
- **function/API design** → `d-01` HTTP request and response
- **comments vs docs** → Studio role renderer (safe fallback; no matched v18 design)
- **contracts** → Studio role renderer (safe fallback; no matched v18 design)

Non-concept scenes: intro card → demonstrations → guided practice → debugging → knowledge check → recap, selected by teaching role.

### L109 — Testing Strategy

Registered candidates: `d-46` CI/CD pipeline with failure halt

- **test pyramid concepts** → `d-46` CI/CD pipeline with failure halt
- **unit/integration/e2e boundaries** → `d-46` CI/CD pipeline with failure halt
- **risk-based testing** → `d-46` CI/CD pipeline with failure halt

Non-concept scenes: intro card → demonstrations → guided practice → debugging → knowledge check → recap, selected by teaching role.

### L110 — Building an Automated Test Suite

Registered candidates: `d-46` CI/CD pipeline with failure halt

- **coverage judgement** → `d-46` CI/CD pipeline with failure halt
- **fixtures** → `d-46` CI/CD pipeline with failure halt
- **mocks** → `d-46` CI/CD pipeline with failure halt
- **CI-friendly tests** → `d-46` CI/CD pipeline with failure halt

Non-concept scenes: intro card → demonstrations → guided practice → debugging → knowledge check → recap, selected by teaching role.

### L111 — Systematic Debugging, Logging & Observability

Registered candidates: `d-49` Observability: three signals

- **reproduction** → Studio role renderer (safe fallback; no matched v18 design)
- **logs** → `d-49` Observability: three signals
- **structured logging** → Studio role renderer (safe fallback; no matched v18 design)
- **metrics/traces concepts** → `d-49` Observability: three signals

Non-concept scenes: intro card → demonstrations → guided practice → debugging → knowledge check → recap, selected by teaching role.

### L112 — Git Branching, Pull Requests & Code Review

Registered candidates: `d-13` Git three zones, `d-14` Git commit chain and push, `d-30` Merge conflict resolution, `d-52` Git branch, pull request and merge

- **branches** → Studio role renderer (safe fallback; no matched v18 design)
- **PRs** → `d-52` Git branch, pull request and merge
- **review comments** → `d-52` Git branch, pull request and merge
- **merge/conflicts** → `d-30` Merge conflict resolution

Non-concept scenes: intro card → demonstrations → guided practice → debugging → knowledge check → recap, selected by teaching role.

### L113 — Threat Modelling & Common Web Vulnerabilities

Registered candidates: `d-45` OWASP radial threat map

- **assets/actors** → Studio role renderer (safe fallback; no matched v18 design)
- **attack surface** → Studio role renderer (safe fallback; no matched v18 design)
- **injection** → `d-45` OWASP radial threat map
- **XSS/CSRF concepts** → `d-45` OWASP radial threat map
- **OWASP awareness** → `d-45` OWASP radial threat map

Non-concept scenes: intro card → demonstrations → guided practice → debugging → knowledge check → recap, selected by teaching role.

### L114 — Secrets, Dependencies & Supply-chain Risk

Registered candidates: none

- **secret scanning** → Studio role renderer (safe fallback; no matched v18 design)
- **dependency updates** → `d-63` useEffect lifecycle timeline
- **lockfiles** → Studio role renderer (safe fallback; no matched v18 design)
- **least privilege** → Studio role renderer (safe fallback; no matched v18 design)

Non-concept scenes: intro card → demonstrations → guided practice → debugging → knowledge check → recap, selected by teaching role.

### L115 — Performance Profiling & Optimisation

Registered candidates: none

- **measurement** → Studio role renderer (safe fallback; no matched v18 design)
- **profiling** → Studio role renderer (safe fallback; no matched v18 design)
- **latency** → Studio role renderer (safe fallback; no matched v18 design)
- **database/app/frontend bottlenecks** → `d-25` SQL query to result grid

Non-concept scenes: intro card → demonstrations → guided practice → debugging → knowledge check → recap, selected by teaching role.

### L116 — Reliability & Failure Design

Registered candidates: `d-38` Loading, error and empty states

- **timeouts** → `d-38` Loading, error and empty states
- **retries** → `d-38` Loading, error and empty states
- **idempotence** → `d-38` Loading, error and empty states
- **graceful degradation** → `d-38` Loading, error and empty states

Non-concept scenes: intro card → demonstrations → guided practice → debugging → knowledge check → recap, selected by teaching role.

### L117 — CI/CD Concepts

Registered candidates: `d-29` Docker build, run and port, `d-46` CI/CD pipeline with failure halt

- **pipeline stages** → `d-46` CI/CD pipeline with failure halt
- **quality gates** → Studio role renderer (safe fallback; no matched v18 design)
- **artifacts** → Studio role renderer (safe fallback; no matched v18 design)
- **environments** → Studio role renderer (safe fallback; no matched v18 design)

Non-concept scenes: intro card → demonstrations → guided practice → debugging → knowledge check → recap, selected by teaching role.

### L118 — GitHub Actions: Automated Quality Pipeline

Registered candidates: `d-29` Docker build, run and port, `d-46` CI/CD pipeline with failure halt

- **workflow YAML** → Studio role renderer (safe fallback; no matched v18 design)
- **test/lint/build jobs** → `d-46` CI/CD pipeline with failure halt
- **secrets** → Studio role renderer (safe fallback; no matched v18 design)

Non-concept scenes: intro card → demonstrations → guided practice → debugging → knowledge check → recap, selected by teaching role.

### L119 — Containers & Reproducible Runtime

Registered candidates: `d-29` Docker build, run and port, `d-47` Container versus VM layers, `d-48` Docker layer cache

- **container image** → `d-29` Docker build, run and port
- **Dockerfile** → `d-29` Docker build, run and port
- **ports** → `d-29` Docker build, run and port
- **environment** → Studio role renderer (safe fallback; no matched v18 design)
- **volumes concepts** → Studio role renderer (safe fallback; no matched v18 design)

Non-concept scenes: intro card → demonstrations → guided practice → debugging → knowledge check → recap, selected by teaching role.

### L120 — Production Deployment & Monitoring

Registered candidates: `d-29` Docker build, run and port, `d-49` Observability: three signals

- **health checks** → Studio role renderer (safe fallback; no matched v18 design)
- **logs** → `d-49` Observability: three signals
- **alerts concepts** → `d-49` Observability: three signals
- **runbook** → Studio role renderer (safe fallback; no matched v18 design)

Non-concept scenes: intro card → demonstrations → guided practice → debugging → knowledge check → recap, selected by teaching role.

### L121 — AI-assisted Development Workflows

Registered candidates: `d-50` Full-stack architecture template

- **AI coding assistant roles** → Studio role renderer (safe fallback; no matched v18 design)
- **specification quality** → `d-50` Full-stack architecture template
- **context** → `d-50` Full-stack architecture template
- **verification** → Studio role renderer (safe fallback; no matched v18 design)

Non-concept scenes: intro card → demonstrations → guided practice → debugging → knowledge check → recap, selected by teaching role.

### L122 — Prompting AI for Code, Tests & Documentation

Registered candidates: none

- **task decomposition** → Studio role renderer (safe fallback; no matched v18 design)
- **constraints** → Studio role renderer (safe fallback; no matched v18 design)
- **examples** → Studio role renderer (safe fallback; no matched v18 design)
- **acceptance criteria** → Studio role renderer (safe fallback; no matched v18 design)

Non-concept scenes: intro card → demonstrations → guided practice → debugging → knowledge check → recap, selected by teaching role.

### L123 — Reviewing AI-generated Code

Registered candidates: `d-46` CI/CD pipeline with failure halt

- **hallucinated APIs** → `d-46` CI/CD pipeline with failure halt
- **security defects** → Studio role renderer (safe fallback; no matched v18 design)
- **logic errors** → Studio role renderer (safe fallback; no matched v18 design)
- **licensing/provenance awareness** → Studio role renderer (safe fallback; no matched v18 design)

Non-concept scenes: intro card → demonstrations → guided practice → debugging → knowledge check → recap, selected by teaching role.

### L124 — Production-readiness Audit & Refactor Sprint

Registered candidates: none

- **checklist** → Studio role renderer (safe fallback; no matched v18 design)
- **prioritisation** → Studio role renderer (safe fallback; no matched v18 design)
- **risk** → Studio role renderer (safe fallback; no matched v18 design)
- **refactoring** → Studio role renderer (safe fallback; no matched v18 design)

Non-concept scenes: intro card → demonstrations → guided practice → debugging → knowledge check → recap, selected by teaching role.

### L125 — Professional Software Engineering Assessment

Registered candidates: `d-50` Full-stack architecture template

- **technical explanation** → Studio role renderer (safe fallback; no matched v18 design)
- **review defence** → Studio role renderer (safe fallback; no matched v18 design)
- **handover** → `d-50` Full-stack architecture template
- **reflection** → `d-50` Full-stack architecture template

Non-concept scenes: intro card → demonstrations → guided practice → debugging → knowledge check → recap, selected by teaching role.

### L126 — Capstone: Problem Framing & Product Specification

Registered candidates: `d-50` Full-stack architecture template

- **user problem** → Studio role renderer (safe fallback; no matched v18 design)
- **scope** → Studio role renderer (safe fallback; no matched v18 design)
- **acceptance criteria** → Studio role renderer (safe fallback; no matched v18 design)
- **ethical/risk considerations** → Studio role renderer (safe fallback; no matched v18 design)

Non-concept scenes: intro card → demonstrations → guided practice → debugging → knowledge check → recap, selected by teaching role.

### L127 — Capstone: Architecture, Data Model & Prototype

Registered candidates: `d-50` Full-stack architecture template

- **architecture** → `d-50` Full-stack architecture template
- **data model** → Studio role renderer (safe fallback; no matched v18 design)
- **API/UI boundaries** → `d-50` Full-stack architecture template
- **prototype** → Studio role renderer (safe fallback; no matched v18 design)

Non-concept scenes: intro card → demonstrations → guided practice → debugging → knowledge check → recap, selected by teaching role.

### L128 — Capstone: Implementation & Testing Sprint

Registered candidates: `d-29` Docker build, run and port, `d-30` Merge conflict resolution, `d-50` Full-stack architecture template

- **incremental delivery** → Studio role renderer (safe fallback; no matched v18 design)
- **tests** → Studio role renderer (safe fallback; no matched v18 design)
- **integration** → Studio role renderer (safe fallback; no matched v18 design)
- **issue tracking** → Studio role renderer (safe fallback; no matched v18 design)

Non-concept scenes: intro card → demonstrations → guided practice → debugging → knowledge check → recap, selected by teaching role.

### L129 — Capstone: Deployment, Documentation & Demo

Registered candidates: `d-50` Full-stack architecture template

- **production deployment** → Studio role renderer (safe fallback; no matched v18 design)
- **README** → `d-50` Full-stack architecture template
- **runbook** → Studio role renderer (safe fallback; no matched v18 design)
- **demo narrative** → `d-50` Full-stack architecture template

Non-concept scenes: intro card → demonstrations → guided practice → debugging → knowledge check → recap, selected by teaching role.

### L130 — Capstone: Defence & Portfolio Review

Registered candidates: `d-50` Full-stack architecture template

- **technical defence** → `d-50` Full-stack architecture template
- **portfolio curation** → Studio role renderer (safe fallback; no matched v18 design)
- **reflection** → `d-50` Full-stack architecture template
- **next-step plan** → Studio role renderer (safe fallback; no matched v18 design)

Non-concept scenes: intro card → demonstrations → guided practice → debugging → knowledge check → recap, selected by teaching role.

## Totals

- Lessons: 130
- Concept routes evaluated: 557
- Matched v18 concept routes: 241
- Safe Studio fallbacks: 316
