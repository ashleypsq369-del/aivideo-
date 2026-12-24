# CodeLaunch 130 — Illustrated Video Asset Checklist

This checklist was prepared from the 130 primary lesson manuscripts. It is for narration-led videos with no screen recordings: every editor, terminal, browser, API, database, CI, and code moment must be recreated as an illustrated visual.

The detailed scene-by-scene storyboard is in [CODELAUNCH_SCENES.md](CODELAUNCH_SCENES.md) and covers all 130 lessons and 2,398 scene beats. This file answers the production question: what visual assets must exist for each lesson to be understandable?

Source: C:\Users\User\Downloads\boame\Mayoba_CodeLaunch_130_Full_Lesson_Manuscripts_v1.0

## Mandatory visual package for every lesson

1. Intro/outcome card: lesson title, outcomes, and final deliverable.
2. Concept visual: one labelled diagram, flow, tree, timeline, table, or state model for each concept group.
3. Worked example: readable code/specification card with animated line highlights and visible output/UI/data result.
4. Guided practice: task card, prediction pause, stepwise state changes, and success criteria.
5. Debugging: failure → evidence → fix → retest, with no magical jump to the answer.
6. Knowledge check: question, pause, answer, and reason.
7. Recap: connect concepts to the lesson deliverable and next step.
8. Independent task: starter asset, task, rubric/checklist, reflection, and solution-review handoff.

## Visual rules

- Use neutral illustrated UI panels, not captured desktops or real screen recordings.
- Keep code large and readable; highlight only the active lines and show the resulting state beside them.
- Use consistent colors for input, processing, output, evidence, risk, success, and error.
- Any terminal/API/database view is a vector simulation with typed commands, payloads, results, and evidence.
- UI lessons must show before, interaction, loading/empty/error where relevant, and after.

## CL01 — Web Development Foundations

Course visual language: Illustrated browser/page mockups, neutral editor panels, vector terminals, file trees, DOM trees, style states, and Git graphs as appropriate to the concepts.

### L001 — How the Web Works, VS Code, Files & Terminal

- **Concepts that must be illustrated:** browser/server mental model , VS Code interface , folders and files , pwd and ls.
- **Primary concept visual:** Request/response swimlane: browser or client → network/HTTP → server/service → response, with URL, payload, status, and local path or API evidence.
- **Worked-example/code/UI visual:** Animate the relevant HTML/CSS/JavaScript/Git/terminal code or structured command line-by-line, then connect it to the visible page, file tree, terminal, or commit state.
- **Practice and debugging visual:** Show broken page/editor state → highlighted markup/path/style/console evidence → corrected code → verified browser result.
- **End-of-lesson deliverable visual:** Create a local project folder with index.html, style.css and script.js; confirm the working directory and files from the terminal.
- **Asset handoff:** Starter L001_starter/; solution/review L001_solution/; asset IDs should use L001_intro, L001_concept_01, L001_demo, L001_debug, L001_task.
- **Detailed storyboard:** [L001 scene plan](CODELAUNCH_SCENES.md#l001)

### L002 — HTML Structure, Elements & Nesting

- **Concepts that must be illustrated:** DOCTYPE , html/head/body , elements and tags , semantic hierarchy , nesting.
- **Primary concept visual:** HTML skeleton and expanding DOM/semantic tree: tags wrap content, parent-child relationships are highlighted, and the rendered page changes with the tree.
- **Worked-example/code/UI visual:** Animate the relevant HTML/CSS/JavaScript/Git/terminal code or structured command line-by-line, then connect it to the visible page, file tree, terminal, or commit state.
- **Practice and debugging visual:** Show broken page/editor state → highlighted markup/path/style/console evidence → corrected code → verified browser result.
- **End-of-lesson deliverable visual:** Build a valid single-page HTML document with header, main, sections, headings and paragraphs.
- **Asset handoff:** Starter L002_starter/; solution/review L002_solution/; asset IDs should use L002_intro, L002_concept_01, L002_demo, L002_debug, L002_task.
- **Detailed storyboard:** [L002 scene plan](CODELAUNCH_SCENES.md#l002)

### L003 — Links, File Paths, Images & Navigation

- **Concepts that must be illustrated:** attributes , href and src , relative paths , anchor links , alt text.
- **Primary concept visual:** File-tree/path animation: folders, files, href/src tokens, correct resolution, and a visibly broken path that fails.
- **Worked-example/code/UI visual:** Animate the relevant HTML/CSS/JavaScript/Git/terminal code or structured command line-by-line, then connect it to the visible page, file tree, terminal, or commit state.
- **Practice and debugging visual:** Show broken page/editor state → highlighted markup/path/style/console evidence → corrected code → verified browser result.
- **End-of-lesson deliverable visual:** Add working page navigation, one external link and an image stored in an images folder with useful alternative text.
- **Asset handoff:** Starter L003_starter/; solution/review L003_solution/; asset IDs should use L003_intro, L003_concept_01, L003_demo, L003_debug, L003_task.
- **Detailed storyboard:** [L003 scene plan](CODELAUNCH_SCENES.md#l003)

### L004 — CSS Foundations: Selectors, Properties & the Cascade

- **Concepts that must be illustrated:** selectors , properties and values , inheritance , cascade , spacing and typography.
- **Primary concept visual:** Style-rule cards flowing into a page mockup: selectors, values, inheritance/cascade, tokens, type, spacing, and contrast changes.
- **Worked-example/code/UI visual:** Animate the relevant HTML/CSS/JavaScript/Git/terminal code or structured command line-by-line, then connect it to the visible page, file tree, terminal, or commit state.
- **Practice and debugging visual:** Show broken page/editor state → highlighted markup/path/style/console evidence → corrected code → verified browser result.
- **End-of-lesson deliverable visual:** Create an external stylesheet that controls typography, width, spacing and navigation presentation.
- **Asset handoff:** Starter L004_starter/; solution/review L004_solution/; asset IDs should use L004_intro, L004_concept_01, L004_demo, L004_debug, L004_task.
- **Detailed storyboard:** [L004 scene plan](CODELAUNCH_SCENES.md#l004)

### L005 — First JavaScript, DevTools & Week 1 Consolidation

- **Concepts that must be illustrated:** script loading , console , DevTools , simple statements , debugging cycle.
- **Primary concept visual:** Failure/evidence board with traceback, log, metric, or console evidence appearing before the minimal fix and retest.
- **Worked-example/code/UI visual:** Animate the relevant HTML/CSS/JavaScript/Git/terminal code or structured command line-by-line, then connect it to the visible page, file tree, terminal, or commit state.
- **Practice and debugging visual:** Show broken page/editor state → highlighted markup/path/style/console evidence → corrected code → verified browser result.
- **End-of-lesson deliverable visual:** Write and run a first JavaScript statement, inspect it in DevTools and complete a Week 1 webpage consolidation challenge.
- **Asset handoff:** Starter L005_starter/; solution/review L005_solution/; asset IDs should use L005_intro, L005_concept_01, L005_demo, L005_debug, L005_task.
- **Detailed storyboard:** [L005 scene plan](CODELAUNCH_SCENES.md#l005)

### L006 — Semantic HTML for Real Pages

- **Concepts that must be illustrated:** header/nav/main/footer , article/section/aside , semantic choice , document outline.
- **Primary concept visual:** HTML skeleton and expanding DOM/semantic tree: tags wrap content, parent-child relationships are highlighted, and the rendered page changes with the tree.
- **Worked-example/code/UI visual:** Animate the relevant HTML/CSS/JavaScript/Git/terminal code or structured command line-by-line, then connect it to the visible page, file tree, terminal, or commit state.
- **Practice and debugging visual:** Show broken page/editor state → highlighted markup/path/style/console evidence → corrected code → verified browser result.
- **End-of-lesson deliverable visual:** Refactor the website into a clear semantic structure and justify the choice of major elements.
- **Asset handoff:** Starter L006_starter/; solution/review L006_solution/; asset IDs should use L006_intro, L006_concept_01, L006_demo, L006_debug, L006_task.
- **Detailed storyboard:** [L006 scene plan](CODELAUNCH_SCENES.md#l006)

### L007 — Forms and Accessible Inputs

- **Concepts that must be illustrated:** form , label , input types , name/value , required , accessible form controls.
- **Primary concept visual:** Accessible form anatomy: label-to-control connections, input-type variations, required/error states, focus order, and the submitted name/value payload.
- **Worked-example/code/UI visual:** Animate the relevant HTML/CSS/JavaScript/Git/terminal code or structured command line-by-line, then connect it to the visible page, file tree, terminal, or commit state.
- **Practice and debugging visual:** Show broken page/editor state → highlighted markup/path/style/console evidence → corrected code → verified browser result.
- **End-of-lesson deliverable visual:** Build an accessible contact form with labels, appropriate input types and basic browser validation.
- **Asset handoff:** Starter L007_starter/; solution/review L007_solution/; asset IDs should use L007_intro, L007_concept_01, L007_demo, L007_debug, L007_task.
- **Detailed storyboard:** [L007 scene plan](CODELAUNCH_SCENES.md#l007)

### L008 — Multi-page Websites & Relative Paths

- **Concepts that must be illustrated:** multiple HTML files , relative navigation , folder structure , index conventions.
- **Primary concept visual:** File-tree/path animation: folders, files, href/src tokens, correct resolution, and a visibly broken path that fails.
- **Worked-example/code/UI visual:** Animate the relevant HTML/CSS/JavaScript/Git/terminal code or structured command line-by-line, then connect it to the visible page, file tree, terminal, or commit state.
- **Practice and debugging visual:** Show broken page/editor state → highlighted markup/path/style/console evidence → corrected code → verified browser result.
- **End-of-lesson deliverable visual:** Create About and Publications pages and connect them with navigation that works from every page.
- **Asset handoff:** Starter L008_starter/; solution/review L008_solution/; asset IDs should use L008_intro, L008_concept_01, L008_demo, L008_debug, L008_task.
- **Detailed storyboard:** [L008 scene plan](CODELAUNCH_SCENES.md#l008)

### L009 — Images, Media & Accessible Content

- **Concepts that must be illustrated:** responsive images , figure/figcaption , image formats , alt decisions , media embeds.
- **Primary concept visual:** One page morphing across phone, tablet, and desktop frames, with media-query and fluid-sizing decisions visible.
- **Worked-example/code/UI visual:** Animate the relevant HTML/CSS/JavaScript/Git/terminal code or structured command line-by-line, then connect it to the visible page, file tree, terminal, or commit state.
- **Practice and debugging visual:** Show broken page/editor state → highlighted markup/path/style/console evidence → corrected code → verified browser result.
- **End-of-lesson deliverable visual:** Create an accessible media section with an informative image, caption and sensible dimensions.
- **Asset handoff:** Starter L009_starter/; solution/review L009_solution/; asset IDs should use L009_intro, L009_concept_01, L009_demo, L009_debug, L009_task.
- **Detailed storyboard:** [L009 scene plan](CODELAUNCH_SCENES.md#l009)

### L010 — HTML Validation, Accessibility & Week 2 Mini-project

- **Concepts that must be illustrated:** validation , keyboard navigation , landmarks , heading order , accessibility inspection.
- **Primary concept visual:** Accessibility audit board: validation errors, keyboard focus moving through landmarks, heading hierarchy, and inspection findings changing from fail to pass.
- **Worked-example/code/UI visual:** Animate the relevant HTML/CSS/JavaScript/Git/terminal code or structured command line-by-line, then connect it to the visible page, file tree, terminal, or commit state.
- **Practice and debugging visual:** Show broken page/editor state → highlighted markup/path/style/console evidence → corrected code → verified browser result.
- **End-of-lesson deliverable visual:** Audit and correct the multi-page site, then complete a mini-project without copying the instructor solution.
- **Asset handoff:** Starter L010_starter/; solution/review L010_solution/; asset IDs should use L010_intro, L010_concept_01, L010_demo, L010_debug, L010_task.
- **Detailed storyboard:** [L010 scene plan](CODELAUNCH_SCENES.md#l010)

### L011 — The CSS Box Model

- **Concepts that must be illustrated:** content , padding , border , margin , box-sizing.
- **Primary concept visual:** Layered CSS box cutaway: content, padding, border, margin, box-sizing, dimensions, and before/after card spacing.
- **Worked-example/code/UI visual:** Animate the relevant HTML/CSS/JavaScript/Git/terminal code or structured command line-by-line, then connect it to the visible page, file tree, terminal, or commit state.
- **Practice and debugging visual:** Show broken page/editor state → highlighted markup/path/style/console evidence → corrected code → verified browser result.
- **End-of-lesson deliverable visual:** Use the box model deliberately to create consistent cards and sections without accidental spacing.
- **Asset handoff:** Starter L011_starter/; solution/review L011_solution/; asset IDs should use L011_intro, L011_concept_01, L011_demo, L011_debug, L011_task.
- **Detailed storyboard:** [L011 scene plan](CODELAUNCH_SCENES.md#l011)

### L012 — Typography, Colour & Design Tokens

- **Concepts that must be illustrated:** font stacks , type scale , line height , CSS custom properties , contrast.
- **Primary concept visual:** Style-rule cards flowing into a page mockup: selectors, values, inheritance/cascade, tokens, type, spacing, and contrast changes.
- **Worked-example/code/UI visual:** Animate the relevant HTML/CSS/JavaScript/Git/terminal code or structured command line-by-line, then connect it to the visible page, file tree, terminal, or commit state.
- **Practice and debugging visual:** Show broken page/editor state → highlighted markup/path/style/console evidence → corrected code → verified browser result.
- **End-of-lesson deliverable visual:** Create a small design token system for type, spacing and colour and apply it consistently.
- **Asset handoff:** Starter L012_starter/; solution/review L012_solution/; asset IDs should use L012_intro, L012_concept_01, L012_demo, L012_debug, L012_task.
- **Detailed storyboard:** [L012 scene plan](CODELAUNCH_SCENES.md#l012)

### L013 — Flexbox for One-dimensional Layouts

- **Concepts that must be illustrated:** flex container , main/cross axis , gap , alignment , wrapping.
- **Primary concept visual:** Flexbox container with animated main/cross axes, gap, alignment, and wrapping of cards at different widths.
- **Worked-example/code/UI visual:** Animate the relevant HTML/CSS/JavaScript/Git/terminal code or structured command line-by-line, then connect it to the visible page, file tree, terminal, or commit state.
- **Practice and debugging visual:** Show broken page/editor state → highlighted markup/path/style/console evidence → corrected code → verified browser result.
- **End-of-lesson deliverable visual:** Build a responsive navigation/header and a flexible row of content cards using Flexbox.
- **Asset handoff:** Starter L013_starter/; solution/review L013_solution/; asset IDs should use L013_intro, L013_concept_01, L013_demo, L013_debug, L013_task.
- **Detailed storyboard:** [L013 scene plan](CODELAUNCH_SCENES.md#l013)

### L014 — CSS Grid for Page Layout

- **Concepts that must be illustrated:** grid container , tracks , fr units , gap , minmax , auto-fit.
- **Primary concept visual:** CSS Grid with labelled tracks, fr units, minmax limits, gap, auto-fit, and cards reflowing as the container changes.
- **Worked-example/code/UI visual:** Animate the relevant HTML/CSS/JavaScript/Git/terminal code or structured command line-by-line, then connect it to the visible page, file tree, terminal, or commit state.
- **Practice and debugging visual:** Show broken page/editor state → highlighted markup/path/style/console evidence → corrected code → verified browser result.
- **End-of-lesson deliverable visual:** Build a responsive project/publication grid with CSS Grid.
- **Asset handoff:** Starter L014_starter/; solution/review L014_solution/; asset IDs should use L014_intro, L014_concept_01, L014_demo, L014_debug, L014_task.
- **Detailed storyboard:** [L014 scene plan](CODELAUNCH_SCENES.md#l014)

### L015 — Responsive Design & Mobile-first CSS

- **Concepts that must be illustrated:** viewport , media queries , fluid sizing , breakpoints , mobile-first.
- **Primary concept visual:** One page morphing across phone, tablet, and desktop frames, with media-query and fluid-sizing decisions visible.
- **Worked-example/code/UI visual:** Animate the relevant HTML/CSS/JavaScript/Git/terminal code or structured command line-by-line, then connect it to the visible page, file tree, terminal, or commit state.
- **Practice and debugging visual:** Show broken page/editor state → highlighted markup/path/style/console evidence → corrected code → verified browser result.
- **End-of-lesson deliverable visual:** Make the whole website usable across phone, tablet and desktop widths and document the breakpoint decisions.
- **Asset handoff:** Starter L015_starter/; solution/review L015_solution/; asset IDs should use L015_intro, L015_concept_01, L015_demo, L015_debug, L015_task.
- **Detailed storyboard:** [L015 scene plan](CODELAUNCH_SCENES.md#l015)

### L016 — JavaScript and the DOM

- **Concepts that must be illustrated:** DOM tree , querySelector , textContent , classList , element references.
- **Primary concept visual:** Style-rule cards flowing into a page mockup: selectors, values, inheritance/cascade, tokens, type, spacing, and contrast changes.
- **Worked-example/code/UI visual:** Animate the relevant HTML/CSS/JavaScript/Git/terminal code or structured command line-by-line, then connect it to the visible page, file tree, terminal, or commit state.
- **Practice and debugging visual:** Show broken page/editor state → highlighted markup/path/style/console evidence → corrected code → verified browser result.
- **End-of-lesson deliverable visual:** Use JavaScript to select page elements and change content/classes in response to a simple condition.
- **Asset handoff:** Starter L016_starter/; solution/review L016_solution/; asset IDs should use L016_intro, L016_concept_01, L016_demo, L016_debug, L016_task.
- **Detailed storyboard:** [L016 scene plan](CODELAUNCH_SCENES.md#l016)

### L017 — Events, Menus & Simple Form Behaviour

- **Concepts that must be illustrated:** event listeners , click/input/submit , preventDefault , class toggling.
- **Primary concept visual:** Event flow: user action → listener → prevent/default decision → state change → visible menu/form/UI result.
- **Worked-example/code/UI visual:** Animate the relevant HTML/CSS/JavaScript/Git/terminal code or structured command line-by-line, then connect it to the visible page, file tree, terminal, or commit state.
- **Practice and debugging visual:** Show broken page/editor state → highlighted markup/path/style/console evidence → corrected code → verified browser result.
- **End-of-lesson deliverable visual:** Build a mobile navigation toggle and one small form interaction.
- **Asset handoff:** Starter L017_starter/; solution/review L017_solution/; asset IDs should use L017_intro, L017_concept_01, L017_demo, L017_debug, L017_task.
- **Detailed storyboard:** [L017 scene plan](CODELAUNCH_SCENES.md#l017)

### L018 — Git Fundamentals

- **Concepts that must be illustrated:** repository , working tree , staging , commit , status/log/diff.
- **Primary concept visual:** Source-control graph: working tree → staged diff → commit/branch → review/merge, with files and changes moving between states.
- **Worked-example/code/UI visual:** Animate the relevant HTML/CSS/JavaScript/Git/terminal code or structured command line-by-line, then connect it to the visible page, file tree, terminal, or commit state.
- **Practice and debugging visual:** Show broken page/editor state → highlighted markup/path/style/console evidence → corrected code → verified browser result.
- **End-of-lesson deliverable visual:** Initialise Git, create meaningful commits and inspect project history from the terminal and VS Code.
- **Asset handoff:** Starter L018_starter/; solution/review L018_solution/; asset IDs should use L018_intro, L018_concept_01, L018_demo, L018_debug, L018_task.
- **Detailed storyboard:** [L018 scene plan](CODELAUNCH_SCENES.md#l018)

### L019 — GitHub, Remotes & Deployment

- **Concepts that must be illustrated:** remote repository , push/pull , README , static deployment.
- **Primary concept visual:** Source-control graph: working tree → staged diff → commit/branch → review/merge, with files and changes moving between states.
- **Worked-example/code/UI visual:** Animate the relevant HTML/CSS/JavaScript/Git/terminal code or structured command line-by-line, then connect it to the visible page, file tree, terminal, or commit state.
- **Practice and debugging visual:** Show broken page/editor state → highlighted markup/path/style/console evidence → corrected code → verified browser result.
- **End-of-lesson deliverable visual:** Publish the repository to GitHub and deploy the website to a public URL.
- **Asset handoff:** Starter L019_starter/; solution/review L019_solution/; asset IDs should use L019_intro, L019_concept_01, L019_demo, L019_debug, L019_task.
- **Detailed storyboard:** [L019 scene plan](CODELAUNCH_SCENES.md#l019)

### L020 — Domains, DNS, HTTPS & Course Project Review

- **Concepts that must be illustrated:** domain , DNS records , hosting , HTTPS , production checklist.
- **Primary concept visual:** Code-to-DOM-to-UI animation: a highlighted code line selects a tree node, changes text/classes, and updates the rendered interface.
- **Worked-example/code/UI visual:** Animate the relevant HTML/CSS/JavaScript/Git/terminal code or structured command line-by-line, then connect it to the visible page, file tree, terminal, or commit state.
- **Practice and debugging visual:** Show broken page/editor state → highlighted markup/path/style/console evidence → corrected code → verified browser result.
- **End-of-lesson deliverable visual:** Connect or prepare a custom domain, run a final quality audit and submit the CL01 website project.
- **Asset handoff:** Starter L020_starter/; solution/review L020_solution/; asset IDs should use L020_intro, L020_concept_01, L020_demo, L020_debug, L020_task.
- **Detailed storyboard:** [L020 scene plan](CODELAUNCH_SCENES.md#l020)

## CL02 — JavaScript Programming

Course visual language: Large JavaScript code cards paired with animated values, branches/loops, data structures, console/DOM states, and visible UI output.

### L021 — Variables, Types & Expressions

- **Concepts that must be illustrated:** let/const , primitive types , operators , type coercion.
- **Primary concept visual:** Animated control-flow map with values, branch/loop paths, function call frames, parameters, scope, and returned results.
- **Worked-example/code/UI visual:** Animate JavaScript code line-by-line with input values, execution path, console/DOM state, and final UI/output visible together.
- **Practice and debugging visual:** Show wrong value/branch/loop/data/DOM/event state → console or UI evidence → one targeted fix → verified output.
- **End-of-lesson deliverable visual:** Write small JavaScript programmes that store, transform and display user-related values.
- **Asset handoff:** Starter L021_starter/; solution/review L021_solution/; asset IDs should use L021_intro, L021_concept_01, L021_demo, L021_debug, L021_task.
- **Detailed storyboard:** [L021 scene plan](CODELAUNCH_SCENES.md#l021)

### L022 — Conditions, Comparisons & Truthiness

- **Concepts that must be illustrated:** if/else , comparison operators , logical operators , truthy/falsy.
- **Primary concept visual:** Animated control-flow map with values, branch/loop paths, function call frames, parameters, scope, and returned results.
- **Worked-example/code/UI visual:** Animate JavaScript code line-by-line with input values, execution path, console/DOM state, and final UI/output visible together.
- **Practice and debugging visual:** Show wrong value/branch/loop/data/DOM/event state → console or UI evidence → one targeted fix → verified output.
- **End-of-lesson deliverable visual:** Implement rules that choose different outputs based on user input and application state.
- **Asset handoff:** Starter L022_starter/; solution/review L022_solution/; asset IDs should use L022_intro, L022_concept_01, L022_demo, L022_debug, L022_task.
- **Detailed storyboard:** [L022 scene plan](CODELAUNCH_SCENES.md#l022)

### L023 — Loops & Repetition

- **Concepts that must be illustrated:** for , while , for...of , iteration , loop control.
- **Primary concept visual:** Animated control-flow map with values, branch/loop paths, function call frames, parameters, scope, and returned results.
- **Worked-example/code/UI visual:** Animate JavaScript code line-by-line with input values, execution path, console/DOM state, and final UI/output visible together.
- **Practice and debugging visual:** Show wrong value/branch/loop/data/DOM/event state → console or UI evidence → one targeted fix → verified output.
- **End-of-lesson deliverable visual:** Process collections and generate repeated output without duplicating code.
- **Asset handoff:** Starter L023_starter/; solution/review L023_solution/; asset IDs should use L023_intro, L023_concept_01, L023_demo, L023_debug, L023_task.
- **Detailed storyboard:** [L023 scene plan](CODELAUNCH_SCENES.md#l023)

### L024 — Functions, Parameters, Return Values & Scope

- **Concepts that must be illustrated:** function declarations , parameters , return , scope , pure functions.
- **Primary concept visual:** Animated control-flow map with values, branch/loop paths, function call frames, parameters, scope, and returned results.
- **Worked-example/code/UI visual:** Animate JavaScript code line-by-line with input values, execution path, console/DOM state, and final UI/output visible together.
- **Practice and debugging visual:** Show wrong value/branch/loop/data/DOM/event state → console or UI evidence → one targeted fix → verified output.
- **End-of-lesson deliverable visual:** Refactor repeated logic into reusable functions and explain local versus outer scope.
- **Asset handoff:** Starter L024_starter/; solution/review L024_solution/; asset IDs should use L024_intro, L024_concept_01, L024_demo, L024_debug, L024_task.
- **Detailed storyboard:** [L024 scene plan](CODELAUNCH_SCENES.md#l024)

### L025 — JavaScript Fundamentals Mini-project

- **Concepts that must be illustrated:** problem decomposition , control flow , functions , testing by examples.
- **Primary concept visual:** Animated control-flow map with values, branch/loop paths, function call frames, parameters, scope, and returned results.
- **Worked-example/code/UI visual:** Animate JavaScript code line-by-line with input values, execution path, console/DOM state, and final UI/output visible together.
- **Practice and debugging visual:** Show wrong value/branch/loop/data/DOM/event state → console or UI evidence → one targeted fix → verified output.
- **End-of-lesson deliverable visual:** Build a small logic-driven application from a written specification without step-by-step code.
- **Asset handoff:** Starter L025_starter/; solution/review L025_solution/; asset IDs should use L025_intro, L025_concept_01, L025_demo, L025_debug, L025_task.
- **Detailed storyboard:** [L025 scene plan](CODELAUNCH_SCENES.md#l025)

### L026 — Arrays & Collection Thinking

- **Concepts that must be illustrated:** arrays , indexing , push/pop , iteration , immutability awareness.
- **Primary concept visual:** Data cards/rows changing through indexing, mutation, iteration, mapping/filtering, lookup, nesting, and aggregation.
- **Worked-example/code/UI visual:** Animate JavaScript code line-by-line with input values, execution path, console/DOM state, and final UI/output visible together.
- **Practice and debugging visual:** Show wrong value/branch/loop/data/DOM/event state → console or UI evidence → one targeted fix → verified output.
- **End-of-lesson deliverable visual:** Model a small collection of publications/projects in an array and manipulate it safely.
- **Asset handoff:** Starter L026_starter/; solution/review L026_solution/; asset IDs should use L026_intro, L026_concept_01, L026_demo, L026_debug, L026_task.
- **Detailed storyboard:** [L026 scene plan](CODELAUNCH_SCENES.md#l026)

### L027 — Objects & Structured Data

- **Concepts that must be illustrated:** objects , properties , methods , destructuring , nested data.
- **Primary concept visual:** Data cards/rows changing through indexing, mutation, iteration, mapping/filtering, lookup, nesting, and aggregation.
- **Worked-example/code/UI visual:** Animate JavaScript code line-by-line with input values, execution path, console/DOM state, and final UI/output visible together.
- **Practice and debugging visual:** Show wrong value/branch/loop/data/DOM/event state → console or UI evidence → one targeted fix → verified output.
- **End-of-lesson deliverable visual:** Represent real entities as objects and access/update nested information.
- **Asset handoff:** Starter L027_starter/; solution/review L027_solution/; asset IDs should use L027_intro, L027_concept_01, L027_demo, L027_debug, L027_task.
- **Detailed storyboard:** [L027 scene plan](CODELAUNCH_SCENES.md#l027)

### L028 — Array Methods: map, filter, find & reduce

- **Concepts that must be illustrated:** map , filter , find , some/every , reduce.
- **Primary concept visual:** Data cards/rows changing through indexing, mutation, iteration, mapping/filtering, lookup, nesting, and aggregation.
- **Worked-example/code/UI visual:** Animate JavaScript code line-by-line with input values, execution path, console/DOM state, and final UI/output visible together.
- **Practice and debugging visual:** Show wrong value/branch/loop/data/DOM/event state → console or UI evidence → one targeted fix → verified output.
- **End-of-lesson deliverable visual:** Transform and filter structured data to produce useful derived views.
- **Asset handoff:** Starter L028_starter/; solution/review L028_solution/; asset IDs should use L028_intro, L028_concept_01, L028_demo, L028_debug, L028_task.
- **Detailed storyboard:** [L028 scene plan](CODELAUNCH_SCENES.md#l028)

### L029 — Modules & Code Organisation

- **Concepts that must be illustrated:** export/import , module boundaries , single responsibility , file organisation.
- **Primary concept visual:** Module dependency graph: files expose exports, imports resolve across clear boundaries, and responsibilities move from one tangled file into focused modules.
- **Worked-example/code/UI visual:** Animate JavaScript code line-by-line with input values, execution path, console/DOM state, and final UI/output visible together.
- **Practice and debugging visual:** Show wrong value/branch/loop/data/DOM/event state → console or UI evidence → one targeted fix → verified output.
- **End-of-lesson deliverable visual:** Split application code into modules with clear responsibilities.
- **Asset handoff:** Starter L029_starter/; solution/review L029_solution/; asset IDs should use L029_intro, L029_concept_01, L029_demo, L029_debug, L029_task.
- **Detailed storyboard:** [L029 scene plan](CODELAUNCH_SCENES.md#l029)

### L030 — Debugging JavaScript Systematically

- **Concepts that must be illustrated:** breakpoints , console inspection , stack traces , hypothesis testing.
- **Primary concept visual:** One page morphing across phone, tablet, and desktop frames, with media-query and fluid-sizing decisions visible.
- **Worked-example/code/UI visual:** Animate JavaScript code line-by-line with input values, execution path, console/DOM state, and final UI/output visible together.
- **Practice and debugging visual:** Show wrong value/branch/loop/data/DOM/event state → console or UI evidence → one targeted fix → verified output.
- **End-of-lesson deliverable visual:** Diagnose a deliberately broken application using DevTools rather than random edits.
- **Asset handoff:** Starter L030_starter/; solution/review L030_solution/; asset IDs should use L030_intro, L030_concept_01, L030_demo, L030_debug, L030_task.
- **Detailed storyboard:** [L030 scene plan](CODELAUNCH_SCENES.md#l030)

### L031 — DOM Querying & Dynamic Rendering

- **Concepts that must be illustrated:** querySelectorAll , createElement , append , templates , render functions.
- **Primary concept visual:** Style-rule cards flowing into a page mockup: selectors, values, inheritance/cascade, tokens, type, spacing, and contrast changes.
- **Worked-example/code/UI visual:** Animate JavaScript code line-by-line with input values, execution path, console/DOM state, and final UI/output visible together.
- **Practice and debugging visual:** Show wrong value/branch/loop/data/DOM/event state → console or UI evidence → one targeted fix → verified output.
- **End-of-lesson deliverable visual:** Render structured JavaScript data into the page dynamically.
- **Asset handoff:** Starter L031_starter/; solution/review L031_solution/; asset IDs should use L031_intro, L031_concept_01, L031_demo, L031_debug, L031_task.
- **Detailed storyboard:** [L031 scene plan](CODELAUNCH_SCENES.md#l031)

### L032 — Events & Form Validation

- **Concepts that must be illustrated:** event object , form events , validation rules , error messages.
- **Primary concept visual:** Event flow: user action → listener → prevent/default decision → state change → visible menu/form/UI result.
- **Worked-example/code/UI visual:** Animate JavaScript code line-by-line with input values, execution path, console/DOM state, and final UI/output visible together.
- **Practice and debugging visual:** Show wrong value/branch/loop/data/DOM/event state → console or UI evidence → one targeted fix → verified output.
- **End-of-lesson deliverable visual:** Build a form with JavaScript validation and accessible, specific error feedback.
- **Asset handoff:** Starter L032_starter/; solution/review L032_solution/; asset IDs should use L032_intro, L032_concept_01, L032_demo, L032_debug, L032_task.
- **Detailed storyboard:** [L032 scene plan](CODELAUNCH_SCENES.md#l032)

### L033 — Application State & localStorage

- **Concepts that must be illustrated:** state , serialisation , JSON.stringify/parse , localStorage.
- **Primary concept visual:** Python execution pipeline: command/code input → interpreter or file/data transformation → terminal, table, JSON, CSV, or chart output.
- **Worked-example/code/UI visual:** Animate JavaScript code line-by-line with input values, execution path, console/DOM state, and final UI/output visible together.
- **Practice and debugging visual:** Show wrong value/branch/loop/data/DOM/event state → console or UI evidence → one targeted fix → verified output.
- **End-of-lesson deliverable visual:** Persist user choices locally and restore them when the application reloads.
- **Asset handoff:** Starter L033_starter/; solution/review L033_solution/; asset IDs should use L033_intro, L033_concept_01, L033_demo, L033_debug, L033_task.
- **Detailed storyboard:** [L033 scene plan](CODELAUNCH_SCENES.md#l033)

### L034 — HTTP, JSON & Fetch

- **Concepts that must be illustrated:** request/response , HTTP methods , status codes , JSON , fetch.
- **Primary concept visual:** Python execution pipeline: command/code input → interpreter or file/data transformation → terminal, table, JSON, CSV, or chart output.
- **Worked-example/code/UI visual:** Animate JavaScript code line-by-line with input values, execution path, console/DOM state, and final UI/output visible together.
- **Practice and debugging visual:** Show wrong value/branch/loop/data/DOM/event state → console or UI evidence → one targeted fix → verified output.
- **End-of-lesson deliverable visual:** Request data from an external API and render a successful response.
- **Asset handoff:** Starter L034_starter/; solution/review L034_solution/; asset IDs should use L034_intro, L034_concept_01, L034_demo, L034_debug, L034_task.
- **Detailed storyboard:** [L034 scene plan](CODELAUNCH_SCENES.md#l034)

### L035 — Async/Await & Network Error Handling

- **Concepts that must be illustrated:** promises , async/await , try/catch , loading/error states.
- **Primary concept visual:** Failure/evidence board with traceback, log, metric, or console evidence appearing before the minimal fix and retest.
- **Worked-example/code/UI visual:** Animate JavaScript code line-by-line with input values, execution path, console/DOM state, and final UI/output visible together.
- **Practice and debugging visual:** Show wrong value/branch/loop/data/DOM/event state → console or UI evidence → one targeted fix → verified output.
- **End-of-lesson deliverable visual:** Create clear loading, success and error states for an asynchronous request.
- **Asset handoff:** Starter L035_starter/; solution/review L035_solution/; asset IDs should use L035_intro, L035_concept_01, L035_demo, L035_debug, L035_task.
- **Detailed storyboard:** [L035 scene plan](CODELAUNCH_SCENES.md#l035)

### L036 — Working with External APIs

- **Concepts that must be illustrated:** API documentation , query parameters , API keys , rate limits.
- **Primary concept visual:** API request storyboard: documentation endpoint → query parameters → redacted key/configuration → response, with a rate-limit meter and safe failure state.
- **Worked-example/code/UI visual:** Animate JavaScript code line-by-line with input values, execution path, console/DOM state, and final UI/output visible together.
- **Practice and debugging visual:** Show wrong value/branch/loop/data/DOM/event state → console or UI evidence → one targeted fix → verified output.
- **End-of-lesson deliverable visual:** Integrate a public API from its documentation and protect any configuration that should not be exposed.
- **Asset handoff:** Starter L036_starter/; solution/review L036_solution/; asset IDs should use L036_intro, L036_concept_01, L036_demo, L036_debug, L036_task.
- **Detailed storyboard:** [L036 scene plan](CODELAUNCH_SCENES.md#l036)

### L037 — Search, Filter & Sort Patterns

- **Concepts that must be illustrated:** derived state , search normalisation , sorting comparators , empty states.
- **Primary concept visual:** Component tree and browser-state animation showing props/state/data moving through components and loading, success, empty, and error states.
- **Worked-example/code/UI visual:** Animate JavaScript code line-by-line with input values, execution path, console/DOM state, and final UI/output visible together.
- **Practice and debugging visual:** Show wrong value/branch/loop/data/DOM/event state → console or UI evidence → one targeted fix → verified output.
- **End-of-lesson deliverable visual:** Add search, filter and sort to an API/data-driven interface.
- **Asset handoff:** Starter L037_starter/; solution/review L037_solution/; asset IDs should use L037_intro, L037_concept_01, L037_demo, L037_debug, L037_task.
- **Detailed storyboard:** [L037 scene plan](CODELAUNCH_SCENES.md#l037)

### L038 — Accessibility & Performance in Interactive Apps

- **Concepts that must be illustrated:** keyboard interaction , focus , ARIA restraint , network/performance inspection.
- **Primary concept visual:** Service map with endpoint cards, payloads, health/log/alert states, background work, deployment, and rollback transitions.
- **Worked-example/code/UI visual:** Animate JavaScript code line-by-line with input values, execution path, console/DOM state, and final UI/output visible together.
- **Practice and debugging visual:** Show wrong value/branch/loop/data/DOM/event state → console or UI evidence → one targeted fix → verified output.
- **End-of-lesson deliverable visual:** Audit an interactive application for keyboard use, feedback states and obvious performance problems.
- **Asset handoff:** Starter L038_starter/; solution/review L038_solution/; asset IDs should use L038_intro, L038_concept_01, L038_demo, L038_debug, L038_task.
- **Detailed storyboard:** [L038 scene plan](CODELAUNCH_SCENES.md#l038)

### L039 — Course Project Build Sprint

- **Concepts that must be illustrated:** planning , feature slicing , integration , debugging.
- **Primary concept visual:** Failure/evidence board with traceback, log, metric, or console evidence appearing before the minimal fix and retest.
- **Worked-example/code/UI visual:** Animate JavaScript code line-by-line with input values, execution path, console/DOM state, and final UI/output visible together.
- **Practice and debugging visual:** Show wrong value/branch/loop/data/DOM/event state → console or UI evidence → one targeted fix → verified output.
- **End-of-lesson deliverable visual:** Complete the main CL02 interactive application from the approved project brief.
- **Asset handoff:** Starter L039_starter/; solution/review L039_solution/; asset IDs should use L039_intro, L039_concept_01, L039_demo, L039_debug, L039_task.
- **Detailed storyboard:** [L039 scene plan](CODELAUNCH_SCENES.md#l039)

### L040 — Testing, Documentation & Deployment

- **Concepts that must be illustrated:** manual test cases , basic automated tests , README , deployment.
- **Primary concept visual:** Test-boundary or test-pyramid visual: input → assertion → pass/fail evidence, fixtures/mocks, coverage judgement, and regression protection.
- **Worked-example/code/UI visual:** Animate JavaScript code line-by-line with input values, execution path, console/DOM state, and final UI/output visible together.
- **Practice and debugging visual:** Show wrong value/branch/loop/data/DOM/event state → console or UI evidence → one targeted fix → verified output.
- **End-of-lesson deliverable visual:** Test, document and deploy the CL02 application and complete the course reflection.
- **Asset handoff:** Starter L040_starter/; solution/review L040_solution/; asset IDs should use L040_intro, L040_concept_01, L040_demo, L040_debug, L040_task.
- **Detailed storyboard:** [L040 scene plan](CODELAUNCH_SCENES.md#l040)

## CL03 — Python Programming & Automation

Course visual language: Large Python code cards paired with vector terminal commands, interpreter state, filesystem trees, JSON/CSV/table views, charts, and API output.

### L041 — Python Environment, Terminal & Virtual Environments

- **Concepts that must be illustrated:** python interpreter , venv , pip , project folder , REPL.
- **Primary concept visual:** Python execution pipeline: command/code input → interpreter or file/data transformation → terminal, table, JSON, CSV, or chart output.
- **Worked-example/code/UI visual:** Animate Python code or commands line-by-line with interpreter/file/table/JSON/API output visible beside the active line.
- **Practice and debugging visual:** Show failing run/traceback/file/table/API result → highlighted input or line → defensive fix → rerun and explicit check.
- **End-of-lesson deliverable visual:** Create an isolated Python project, install a package and run a first script from the terminal.
- **Asset handoff:** Starter L041_starter/; solution/review L041_solution/; asset IDs should use L041_intro, L041_concept_01, L041_demo, L041_debug, L041_task.
- **Detailed storyboard:** [L041 scene plan](CODELAUNCH_SCENES.md#l041)

### L042 — Python Variables, Types & Input/Output

- **Concepts that must be illustrated:** variables , strings/numbers/booleans , input , print , type conversion.
- **Primary concept visual:** Python execution pipeline: command/code input → interpreter or file/data transformation → terminal, table, JSON, CSV, or chart output.
- **Worked-example/code/UI visual:** Animate Python code or commands line-by-line with interpreter/file/table/JSON/API output visible beside the active line.
- **Practice and debugging visual:** Show failing run/traceback/file/table/API result → highlighted input or line → defensive fix → rerun and explicit check.
- **End-of-lesson deliverable visual:** Build a small interactive script that validates and transforms user input.
- **Asset handoff:** Starter L042_starter/; solution/review L042_solution/; asset IDs should use L042_intro, L042_concept_01, L042_demo, L042_debug, L042_task.
- **Detailed storyboard:** [L042 scene plan](CODELAUNCH_SCENES.md#l042)

### L043 — Python Conditions & Loops

- **Concepts that must be illustrated:** if/elif/else , for , while , range , loop control.
- **Primary concept visual:** Animated control-flow map with values, branch/loop paths, function call frames, parameters, scope, and returned results.
- **Worked-example/code/UI visual:** Animate Python code or commands line-by-line with interpreter/file/table/JSON/API output visible beside the active line.
- **Practice and debugging visual:** Show failing run/traceback/file/table/API result → highlighted input or line → defensive fix → rerun and explicit check.
- **End-of-lesson deliverable visual:** Solve several control-flow problems and trace execution step by step.
- **Asset handoff:** Starter L043_starter/; solution/review L043_solution/; asset IDs should use L043_intro, L043_concept_01, L043_demo, L043_debug, L043_task.
- **Detailed storyboard:** [L043 scene plan](CODELAUNCH_SCENES.md#l043)

### L044 — Functions, Parameters & Scope in Python

- **Concepts that must be illustrated:** def , parameters , return , scope , docstrings.
- **Primary concept visual:** Animated control-flow map with values, branch/loop paths, function call frames, parameters, scope, and returned results.
- **Worked-example/code/UI visual:** Animate Python code or commands line-by-line with interpreter/file/table/JSON/API output visible beside the active line.
- **Practice and debugging visual:** Show failing run/traceback/file/table/API result → highlighted input or line → defensive fix → rerun and explicit check.
- **End-of-lesson deliverable visual:** Refactor a script into testable functions with clear inputs and outputs.
- **Asset handoff:** Starter L044_starter/; solution/review L044_solution/; asset IDs should use L044_intro, L044_concept_01, L044_demo, L044_debug, L044_task.
- **Detailed storyboard:** [L044 scene plan](CODELAUNCH_SCENES.md#l044)

### L045 — Python Fundamentals Mini-project

- **Concepts that must be illustrated:** problem decomposition , functions , control flow , input/output.
- **Primary concept visual:** Animated control-flow map with values, branch/loop paths, function call frames, parameters, scope, and returned results.
- **Worked-example/code/UI visual:** Animate Python code or commands line-by-line with interpreter/file/table/JSON/API output visible beside the active line.
- **Practice and debugging visual:** Show failing run/traceback/file/table/API result → highlighted input or line → defensive fix → rerun and explicit check.
- **End-of-lesson deliverable visual:** Build a command-line tool from a short specification.
- **Asset handoff:** Starter L045_starter/; solution/review L045_solution/; asset IDs should use L045_intro, L045_concept_01, L045_demo, L045_debug, L045_task.
- **Detailed storyboard:** [L045 scene plan](CODELAUNCH_SCENES.md#l045)

### L046 — Lists & Tuples

- **Concepts that must be illustrated:** lists , slicing , methods , tuples , iteration.
- **Primary concept visual:** Data cards/rows changing through indexing, mutation, iteration, mapping/filtering, lookup, nesting, and aggregation.
- **Worked-example/code/UI visual:** Animate Python code or commands line-by-line with interpreter/file/table/JSON/API output visible beside the active line.
- **Practice and debugging visual:** Show failing run/traceback/file/table/API result → highlighted input or line → defensive fix → rerun and explicit check.
- **End-of-lesson deliverable visual:** Process an ordered dataset and choose appropriately between mutable and immutable sequences.
- **Asset handoff:** Starter L046_starter/; solution/review L046_solution/; asset IDs should use L046_intro, L046_concept_01, L046_demo, L046_debug, L046_task.
- **Detailed storyboard:** [L046 scene plan](CODELAUNCH_SCENES.md#l046)

### L047 — Dictionaries & Sets

- **Concepts that must be illustrated:** dict , key/value , set , membership , frequency counting.
- **Primary concept visual:** Data cards/rows changing through indexing, mutation, iteration, mapping/filtering, lookup, nesting, and aggregation.
- **Worked-example/code/UI visual:** Animate Python code or commands line-by-line with interpreter/file/table/JSON/API output visible beside the active line.
- **Practice and debugging visual:** Show failing run/traceback/file/table/API result → highlighted input or line → defensive fix → rerun and explicit check.
- **End-of-lesson deliverable visual:** Represent structured records and use sets/dictionaries for lookup and aggregation.
- **Asset handoff:** Starter L047_starter/; solution/review L047_solution/; asset IDs should use L047_intro, L047_concept_01, L047_demo, L047_debug, L047_task.
- **Detailed storyboard:** [L047 scene plan](CODELAUNCH_SCENES.md#l047)

### L048 — Strings & Text Processing

- **Concepts that must be illustrated:** string methods , split/join , formatting , regular-expression introduction.
- **Primary concept visual:** ER/schema and table animation: relationships → SQL/API action → result rows, query plan, integrity rule, migration, or index effect.
- **Worked-example/code/UI visual:** Animate Python code or commands line-by-line with interpreter/file/table/JSON/API output visible beside the active line.
- **Practice and debugging visual:** Show failing run/traceback/file/table/API result → highlighted input or line → defensive fix → rerun and explicit check.
- **End-of-lesson deliverable visual:** Clean and transform messy text input into structured output.
- **Asset handoff:** Starter L048_starter/; solution/review L048_solution/; asset IDs should use L048_intro, L048_concept_01, L048_demo, L048_debug, L048_task.
- **Detailed storyboard:** [L048 scene plan](CODELAUNCH_SCENES.md#l048)

### L049 — Files, Paths, CSV & JSON

- **Concepts that must be illustrated:** pathlib , open/read/write , CSV , JSON , encoding.
- **Primary concept visual:** File-tree/path animation: folders, files, href/src tokens, correct resolution, and a visibly broken path that fails.
- **Worked-example/code/UI visual:** Animate Python code or commands line-by-line with interpreter/file/table/JSON/API output visible beside the active line.
- **Practice and debugging visual:** Show failing run/traceback/file/table/API result → highlighted input or line → defensive fix → rerun and explicit check.
- **End-of-lesson deliverable visual:** Read source files, transform their contents and save clean output safely.
- **Asset handoff:** Starter L049_starter/; solution/review L049_solution/; asset IDs should use L049_intro, L049_concept_01, L049_demo, L049_debug, L049_task.
- **Detailed storyboard:** [L049 scene plan](CODELAUNCH_SCENES.md#l049)

### L050 — Modules, Packages & Reuse

- **Concepts that must be illustrated:** imports , modules , packages , __name__ , dependency management.
- **Primary concept visual:** Python package tree and dependency graph: imports resolve, __name__ changes execution behavior, and dependencies are represented in the project structure.
- **Worked-example/code/UI visual:** Animate Python code or commands line-by-line with interpreter/file/table/JSON/API output visible beside the active line.
- **Practice and debugging visual:** Show failing run/traceback/file/table/API result → highlighted input or line → defensive fix → rerun and explicit check.
- **End-of-lesson deliverable visual:** Split a Python application into modules and document its dependencies.
- **Asset handoff:** Starter L050_starter/; solution/review L050_solution/; asset IDs should use L050_intro, L050_concept_01, L050_demo, L050_debug, L050_task.
- **Detailed storyboard:** [L050 scene plan](CODELAUNCH_SCENES.md#l050)

### L051 — Exceptions & Defensive Programming

- **Concepts that must be illustrated:** exceptions , try/except/else/finally , raise , validation.
- **Primary concept visual:** Failure/evidence board with traceback, log, metric, or console evidence appearing before the minimal fix and retest.
- **Worked-example/code/UI visual:** Animate Python code or commands line-by-line with interpreter/file/table/JSON/API output visible beside the active line.
- **Practice and debugging visual:** Show failing run/traceback/file/table/API result → highlighted input or line → defensive fix → rerun and explicit check.
- **End-of-lesson deliverable visual:** Handle predictable failures explicitly and produce useful error messages.
- **Asset handoff:** Starter L051_starter/; solution/review L051_solution/; asset IDs should use L051_intro, L051_concept_01, L051_demo, L051_debug, L051_task.
- **Detailed storyboard:** [L051 scene plan](CODELAUNCH_SCENES.md#l051)

### L052 — Object-oriented Programming

- **Concepts that must be illustrated:** classes , instances , attributes , methods , composition.
- **Primary concept visual:** Data cards/rows changing through indexing, mutation, iteration, mapping/filtering, lookup, nesting, and aggregation.
- **Worked-example/code/UI visual:** Animate Python code or commands line-by-line with interpreter/file/table/JSON/API output visible beside the active line.
- **Practice and debugging visual:** Show failing run/traceback/file/table/API result → highlighted input or line → defensive fix → rerun and explicit check.
- **End-of-lesson deliverable visual:** Model a small domain with classes where objects genuinely improve the design.
- **Asset handoff:** Starter L052_starter/; solution/review L052_solution/; asset IDs should use L052_intro, L052_concept_01, L052_demo, L052_debug, L052_task.
- **Detailed storyboard:** [L052 scene plan](CODELAUNCH_SCENES.md#l052)

### L053 — Testing with pytest

- **Concepts that must be illustrated:** unit tests , assertions , fixtures , test organisation , edge cases.
- **Primary concept visual:** Test-boundary or test-pyramid visual: input → assertion → pass/fail evidence, fixtures/mocks, coverage judgement, and regression protection.
- **Worked-example/code/UI visual:** Animate Python code or commands line-by-line with interpreter/file/table/JSON/API output visible beside the active line.
- **Practice and debugging visual:** Show failing run/traceback/file/table/API result → highlighted input or line → defensive fix → rerun and explicit check.
- **End-of-lesson deliverable visual:** Write automated tests for existing functions and use failing tests to drive a fix.
- **Asset handoff:** Starter L053_starter/; solution/review L053_solution/; asset IDs should use L053_intro, L053_concept_01, L053_demo, L053_debug, L053_task.
- **Detailed storyboard:** [L053 scene plan](CODELAUNCH_SCENES.md#l053)

### L054 — APIs with requests

- **Concepts that must be illustrated:** HTTP client , requests , parameters , headers , JSON.
- **Primary concept visual:** Python execution pipeline: command/code input → interpreter or file/data transformation → terminal, table, JSON, CSV, or chart output.
- **Worked-example/code/UI visual:** Animate Python code or commands line-by-line with interpreter/file/table/JSON/API output visible beside the active line.
- **Practice and debugging visual:** Show failing run/traceback/file/table/API result → highlighted input or line → defensive fix → rerun and explicit check.
- **End-of-lesson deliverable visual:** Consume an API in Python and handle network/API failures.
- **Asset handoff:** Starter L054_starter/; solution/review L054_solution/; asset IDs should use L054_intro, L054_concept_01, L054_demo, L054_debug, L054_task.
- **Detailed storyboard:** [L054 scene plan](CODELAUNCH_SCENES.md#l054)

### L055 — Data Processing with pandas

- **Concepts that must be illustrated:** DataFrame , read_csv , selection , grouping , export.
- **Primary concept visual:** Python execution pipeline: command/code input → interpreter or file/data transformation → terminal, table, JSON, CSV, or chart output.
- **Worked-example/code/UI visual:** Animate Python code or commands line-by-line with interpreter/file/table/JSON/API output visible beside the active line.
- **Practice and debugging visual:** Show failing run/traceback/file/table/API result → highlighted input or line → defensive fix → rerun and explicit check.
- **End-of-lesson deliverable visual:** Load a small tabular dataset, clean selected fields, calculate a summary and export results.
- **Asset handoff:** Starter L055_starter/; solution/review L055_solution/; asset IDs should use L055_intro, L055_concept_01, L055_demo, L055_debug, L055_task.
- **Detailed storyboard:** [L055 scene plan](CODELAUNCH_SCENES.md#l055)

### L056 — Filesystem Automation

- **Concepts that must be illustrated:** pathlib , glob , rename/move/copy , idempotence.
- **Primary concept visual:** Python execution pipeline: command/code input → interpreter or file/data transformation → terminal, table, JSON, CSV, or chart output.
- **Worked-example/code/UI visual:** Animate Python code or commands line-by-line with interpreter/file/table/JSON/API output visible beside the active line.
- **Practice and debugging visual:** Show failing run/traceback/file/table/API result → highlighted input or line → defensive fix → rerun and explicit check.
- **End-of-lesson deliverable visual:** Automate a repetitive file-management task safely on a test folder.
- **Asset handoff:** Starter L056_starter/; solution/review L056_solution/; asset IDs should use L056_intro, L056_concept_01, L056_demo, L056_debug, L056_task.
- **Detailed storyboard:** [L056 scene plan](CODELAUNCH_SCENES.md#l056)

### L057 — API & Web-service Automation

- **Concepts that must be illustrated:** scheduled workflow concepts , API loops , pagination , rate handling.
- **Primary concept visual:** Animated control-flow map with values, branch/loop paths, function call frames, parameters, scope, and returned results.
- **Worked-example/code/UI visual:** Animate Python code or commands line-by-line with interpreter/file/table/JSON/API output visible beside the active line.
- **Practice and debugging visual:** Show failing run/traceback/file/table/API result → highlighted input or line → defensive fix → rerun and explicit check.
- **End-of-lesson deliverable visual:** Automate repeated API retrieval/processing and save reproducible results.
- **Asset handoff:** Starter L057_starter/; solution/review L057_solution/; asset IDs should use L057_intro, L057_concept_01, L057_demo, L057_debug, L057_task.
- **Detailed storyboard:** [L057 scene plan](CODELAUNCH_SCENES.md#l057)

### L058 — Configuration, CLI Arguments & Logging

- **Concepts that must be illustrated:** argparse , configuration , environment variables , logging.
- **Primary concept visual:** Failure/evidence board with traceback, log, metric, or console evidence appearing before the minimal fix and retest.
- **Worked-example/code/UI visual:** Animate Python code or commands line-by-line with interpreter/file/table/JSON/API output visible beside the active line.
- **Practice and debugging visual:** Show failing run/traceback/file/table/API result → highlighted input or line → defensive fix → rerun and explicit check.
- **End-of-lesson deliverable visual:** Turn a script into a reusable command-line tool with configuration and logs.
- **Asset handoff:** Starter L058_starter/; solution/review L058_solution/; asset IDs should use L058_intro, L058_concept_01, L058_demo, L058_debug, L058_task.
- **Detailed storyboard:** [L058 scene plan](CODELAUNCH_SCENES.md#l058)

### L059 — Course Project Build Sprint

- **Concepts that must be illustrated:** project planning , integration , tests , error handling.
- **Primary concept visual:** Failure/evidence board with traceback, log, metric, or console evidence appearing before the minimal fix and retest.
- **Worked-example/code/UI visual:** Animate Python code or commands line-by-line with interpreter/file/table/JSON/API output visible beside the active line.
- **Practice and debugging visual:** Show failing run/traceback/file/table/API result → highlighted input or line → defensive fix → rerun and explicit check.
- **End-of-lesson deliverable visual:** Build the CL03 automation/data application and test it against realistic failure cases.
- **Asset handoff:** Starter L059_starter/; solution/review L059_solution/; asset IDs should use L059_intro, L059_concept_01, L059_demo, L059_debug, L059_task.
- **Detailed storyboard:** [L059 scene plan](CODELAUNCH_SCENES.md#l059)

### L060 — Packaging, Documentation & Handover

- **Concepts that must be illustrated:** requirements , README , usage examples , project structure.
- **Primary concept visual:** Handover package board: project tree → requirements/install step → README usage example → successful run by a new developer.
- **Worked-example/code/UI visual:** Animate Python code or commands line-by-line with interpreter/file/table/JSON/API output visible beside the active line.
- **Practice and debugging visual:** Show failing run/traceback/file/table/API result → highlighted input or line → defensive fix → rerun and explicit check.
- **End-of-lesson deliverable visual:** Prepare the Python project so another person can install, run and understand it.
- **Asset handoff:** Starter L060_starter/; solution/review L060_solution/; asset IDs should use L060_intro, L060_concept_01, L060_demo, L060_debug, L060_task.
- **Detailed storyboard:** [L060 scene plan](CODELAUNCH_SCENES.md#l060)

## CL04 — Databases, APIs & Backend

Course visual language: Request/response timelines, endpoint cards, ER diagrams, SQL result tables, schema/query transitions, authentication flows, and service maps.

### L061 — Backend Architecture, HTTP & FastAPI Setup

- **Concepts that must be illustrated:** client/server , HTTP lifecycle , REST , FastAPI , development server.
- **Primary concept visual:** Request/response swimlane: browser or client → network/HTTP → server/service → response, with URL, payload, status, and local path or API evidence.
- **Worked-example/code/UI visual:** Animate Python/HTTP/SQL code or structured request line-by-line with payload, schema/table, response, and status/result visible together.
- **Practice and debugging visual:** Show failing request/response/schema/query/auth/database state → request/log/table evidence → minimal safe fix → passing response or test.
- **End-of-lesson deliverable visual:** Create a FastAPI project and implement/test first GET and POST endpoints.
- **Asset handoff:** Starter L061_starter/; solution/review L061_solution/; asset IDs should use L061_intro, L061_concept_01, L061_demo, L061_debug, L061_task.
- **Detailed storyboard:** [L061 scene plan](CODELAUNCH_SCENES.md#l061)

### L062 — Requests, Responses & Data Models

- **Concepts that must be illustrated:** path/query/body parameters , Pydantic models , serialization , status codes.
- **Primary concept visual:** Typed request pipeline: path/query/body inputs → Pydantic model → serialized payload → status-coded response, with invalid data rejected visibly.
- **Worked-example/code/UI visual:** Animate Python/HTTP/SQL code or structured request line-by-line with payload, schema/table, response, and status/result visible together.
- **Practice and debugging visual:** Show failing request/response/schema/query/auth/database state → request/log/table evidence → minimal safe fix → passing response or test.
- **End-of-lesson deliverable visual:** Design typed request/response models and validate incoming data.
- **Asset handoff:** Starter L062_starter/; solution/review L062_solution/; asset IDs should use L062_intro, L062_concept_01, L062_demo, L062_debug, L062_task.
- **Detailed storyboard:** [L062 scene plan](CODELAUNCH_SCENES.md#l062)

### L063 — Relational Data Modelling

- **Concepts that must be illustrated:** entities , primary/foreign keys , relationships , normalisation.
- **Primary concept visual:** ER/schema and table animation: relationships → SQL/API action → result rows, query plan, integrity rule, migration, or index effect.
- **Worked-example/code/UI visual:** Animate Python/HTTP/SQL code or structured request line-by-line with payload, schema/table, response, and status/result visible together.
- **Practice and debugging visual:** Show failing request/response/schema/query/auth/database state → request/log/table evidence → minimal safe fix → passing response or test.
- **End-of-lesson deliverable visual:** Design a relational schema for the course backend project before writing database code.
- **Asset handoff:** Starter L063_starter/; solution/review L063_solution/; asset IDs should use L063_intro, L063_concept_01, L063_demo, L063_debug, L063_task.
- **Detailed storyboard:** [L063 scene plan](CODELAUNCH_SCENES.md#l063)

### L064 — SQL Fundamentals

- **Concepts that must be illustrated:** SELECT , INSERT , UPDATE , DELETE , WHERE/ORDER.
- **Primary concept visual:** ER/schema and table animation: relationships → SQL/API action → result rows, query plan, integrity rule, migration, or index effect.
- **Worked-example/code/UI visual:** Animate Python/HTTP/SQL code or structured request line-by-line with payload, schema/table, response, and status/result visible together.
- **Practice and debugging visual:** Show failing request/response/schema/query/auth/database state → request/log/table evidence → minimal safe fix → passing response or test.
- **End-of-lesson deliverable visual:** Create tables and perform correct CRUD queries directly in SQL.
- **Asset handoff:** Starter L064_starter/; solution/review L064_solution/; asset IDs should use L064_intro, L064_concept_01, L064_demo, L064_debug, L064_task.
- **Detailed storyboard:** [L064 scene plan](CODELAUNCH_SCENES.md#l064)

### L065 — Joins, Aggregation & Subqueries

- **Concepts that must be illustrated:** JOIN , GROUP BY , aggregates , subqueries.
- **Primary concept visual:** ER/schema and table animation: relationships → SQL/API action → result rows, query plan, integrity rule, migration, or index effect.
- **Worked-example/code/UI visual:** Animate Python/HTTP/SQL code or structured request line-by-line with payload, schema/table, response, and status/result visible together.
- **Practice and debugging visual:** Show failing request/response/schema/query/auth/database state → request/log/table evidence → minimal safe fix → passing response or test.
- **End-of-lesson deliverable visual:** Answer realistic multi-table questions using SQL rather than application-side workarounds.
- **Asset handoff:** Starter L065_starter/; solution/review L065_solution/; asset IDs should use L065_intro, L065_concept_01, L065_demo, L065_debug, L065_task.
- **Detailed storyboard:** [L065 scene plan](CODELAUNCH_SCENES.md#l065)

### L066 — PostgreSQL Setup & Database Tooling

- **Concepts that must be illustrated:** PostgreSQL , connection strings , roles , database client.
- **Primary concept visual:** Data cards/rows changing through indexing, mutation, iteration, mapping/filtering, lookup, nesting, and aggregation.
- **Worked-example/code/UI visual:** Animate Python/HTTP/SQL code or structured request line-by-line with payload, schema/table, response, and status/result visible together.
- **Practice and debugging visual:** Show failing request/response/schema/query/auth/database state → request/log/table evidence → minimal safe fix → passing response or test.
- **End-of-lesson deliverable visual:** Create the project database and connect to it from a local development environment.
- **Asset handoff:** Starter L066_starter/; solution/review L066_solution/; asset IDs should use L066_intro, L066_concept_01, L066_demo, L066_debug, L066_task.
- **Detailed storyboard:** [L066 scene plan](CODELAUNCH_SCENES.md#l066)

### L067 — FastAPI + SQLAlchemy Integration

- **Concepts that must be illustrated:** ORM , engine/session , models , repositories.
- **Primary concept visual:** ER/schema and table animation: relationships → SQL/API action → result rows, query plan, integrity rule, migration, or index effect.
- **Worked-example/code/UI visual:** Animate Python/HTTP/SQL code or structured request line-by-line with payload, schema/table, response, and status/result visible together.
- **Practice and debugging visual:** Show failing request/response/schema/query/auth/database state → request/log/table evidence → minimal safe fix → passing response or test.
- **End-of-lesson deliverable visual:** Connect FastAPI to PostgreSQL and read/write a first persistent entity.
- **Asset handoff:** Starter L067_starter/; solution/review L067_solution/; asset IDs should use L067_intro, L067_concept_01, L067_demo, L067_debug, L067_task.
- **Detailed storyboard:** [L067 scene plan](CODELAUNCH_SCENES.md#l067)

### L068 — CRUD Service Design

- **Concepts that must be illustrated:** CRUD , service layer , repository pattern , resource design.
- **Primary concept visual:** Source-control graph: working tree → staged diff → commit/branch → review/merge, with files and changes moving between states.
- **Worked-example/code/UI visual:** Animate Python/HTTP/SQL code or structured request line-by-line with payload, schema/table, response, and status/result visible together.
- **Practice and debugging visual:** Show failing request/response/schema/query/auth/database state → request/log/table evidence → minimal safe fix → passing response or test.
- **End-of-lesson deliverable visual:** Implement complete CRUD operations with clear separation between API and persistence logic.
- **Asset handoff:** Starter L068_starter/; solution/review L068_solution/; asset IDs should use L068_intro, L068_concept_01, L068_demo, L068_debug, L068_task.
- **Detailed storyboard:** [L068 scene plan](CODELAUNCH_SCENES.md#l068)

### L069 — Validation, Errors & HTTP Semantics

- **Concepts that must be illustrated:** validation , exceptions , 404/400/409 , error schemas.
- **Primary concept visual:** HTML skeleton and expanding DOM/semantic tree: tags wrap content, parent-child relationships are highlighted, and the rendered page changes with the tree.
- **Worked-example/code/UI visual:** Animate Python/HTTP/SQL code or structured request line-by-line with payload, schema/table, response, and status/result visible together.
- **Practice and debugging visual:** Show failing request/response/schema/query/auth/database state → request/log/table evidence → minimal safe fix → passing response or test.
- **End-of-lesson deliverable visual:** Return consistent, meaningful API errors for invalid or conflicting requests.
- **Asset handoff:** Starter L069_starter/; solution/review L069_solution/; asset IDs should use L069_intro, L069_concept_01, L069_demo, L069_debug, L069_task.
- **Detailed storyboard:** [L069 scene plan](CODELAUNCH_SCENES.md#l069)

### L070 — API Documentation & Testing

- **Concepts that must be illustrated:** OpenAPI , interactive docs , API client , test cases.
- **Primary concept visual:** Test-boundary or test-pyramid visual: input → assertion → pass/fail evidence, fixtures/mocks, coverage judgement, and regression protection.
- **Worked-example/code/UI visual:** Animate Python/HTTP/SQL code or structured request line-by-line with payload, schema/table, response, and status/result visible together.
- **Practice and debugging visual:** Show failing request/response/schema/query/auth/database state → request/log/table evidence → minimal safe fix → passing response or test.
- **End-of-lesson deliverable visual:** Use generated documentation and an API client to verify the backend systematically.
- **Asset handoff:** Starter L070_starter/; solution/review L070_solution/; asset IDs should use L070_intro, L070_concept_01, L070_demo, L070_debug, L070_task.
- **Detailed storyboard:** [L070 scene plan](CODELAUNCH_SCENES.md#l070)

### L071 — Authentication Concepts & Password Security

- **Concepts that must be illustrated:** identity , authentication , authorisation , hashing , tokens/sessions.
- **Primary concept visual:** Actors/resources/trust-boundary diagram with safe and unsafe paths, redacted secrets, permissions, and allow/deny/error states.
- **Worked-example/code/UI visual:** Animate Python/HTTP/SQL code or structured request line-by-line with payload, schema/table, response, and status/result visible together.
- **Practice and debugging visual:** Show failing request/response/schema/query/auth/database state → request/log/table evidence → minimal safe fix → passing response or test.
- **End-of-lesson deliverable visual:** Explain the authentication flow and implement secure password hashing.
- **Asset handoff:** Starter L071_starter/; solution/review L071_solution/; asset IDs should use L071_intro, L071_concept_01, L071_demo, L071_debug, L071_task.
- **Detailed storyboard:** [L071 scene plan](CODELAUNCH_SCENES.md#l071)

### L072 — Implementing Authentication

- **Concepts that must be illustrated:** registration , login , token handling , protected routes.
- **Primary concept visual:** Actors/resources/trust-boundary diagram with safe and unsafe paths, redacted secrets, permissions, and allow/deny/error states.
- **Worked-example/code/UI visual:** Animate Python/HTTP/SQL code or structured request line-by-line with payload, schema/table, response, and status/result visible together.
- **Practice and debugging visual:** Show failing request/response/schema/query/auth/database state → request/log/table evidence → minimal safe fix → passing response or test.
- **End-of-lesson deliverable visual:** Implement registration/login and protect at least one endpoint.
- **Asset handoff:** Starter L072_starter/; solution/review L072_solution/; asset IDs should use L072_intro, L072_concept_01, L072_demo, L072_debug, L072_task.
- **Detailed storyboard:** [L072 scene plan](CODELAUNCH_SCENES.md#l072)

### L073 — Authorisation & Roles

- **Concepts that must be illustrated:** ownership , role checks , permissions , least privilege.
- **Primary concept visual:** Actors/resources/trust-boundary diagram with safe and unsafe paths, redacted secrets, permissions, and allow/deny/error states.
- **Worked-example/code/UI visual:** Animate Python/HTTP/SQL code or structured request line-by-line with payload, schema/table, response, and status/result visible together.
- **Practice and debugging visual:** Show failing request/response/schema/query/auth/database state → request/log/table evidence → minimal safe fix → passing response or test.
- **End-of-lesson deliverable visual:** Enforce access rules so authenticated users cannot access or change data they do not own.
- **Asset handoff:** Starter L073_starter/; solution/review L073_solution/; asset IDs should use L073_intro, L073_concept_01, L073_demo, L073_debug, L073_task.
- **Detailed storyboard:** [L073 scene plan](CODELAUNCH_SCENES.md#l073)

### L074 — Backend Security, CORS, Secrets & Configuration

- **Concepts that must be illustrated:** CORS , environment variables , secret management , input trust boundaries.
- **Primary concept visual:** Actors/resources/trust-boundary diagram with safe and unsafe paths, redacted secrets, permissions, and allow/deny/error states.
- **Worked-example/code/UI visual:** Animate Python/HTTP/SQL code or structured request line-by-line with payload, schema/table, response, and status/result visible together.
- **Practice and debugging visual:** Show failing request/response/schema/query/auth/database state → request/log/table evidence → minimal safe fix → passing response or test.
- **End-of-lesson deliverable visual:** Move secrets/configuration out of source code and configure safe cross-origin access.
- **Asset handoff:** Starter L074_starter/; solution/review L074_solution/; asset IDs should use L074_intro, L074_concept_01, L074_demo, L074_debug, L074_task.
- **Detailed storyboard:** [L074 scene plan](CODELAUNCH_SCENES.md#l074)

### L075 — Transactions, Migrations & Data Integrity

- **Concepts that must be illustrated:** transactions , constraints , migrations , rollback.
- **Primary concept visual:** ER/schema and table animation: relationships → SQL/API action → result rows, query plan, integrity rule, migration, or index effect.
- **Worked-example/code/UI visual:** Animate Python/HTTP/SQL code or structured request line-by-line with payload, schema/table, response, and status/result visible together.
- **Practice and debugging visual:** Show failing request/response/schema/query/auth/database state → request/log/table evidence → minimal safe fix → passing response or test.
- **End-of-lesson deliverable visual:** Introduce a schema change safely and preserve data integrity during multi-step operations.
- **Asset handoff:** Starter L075_starter/; solution/review L075_solution/; asset IDs should use L075_intro, L075_concept_01, L075_demo, L075_debug, L075_task.
- **Detailed storyboard:** [L075 scene plan](CODELAUNCH_SCENES.md#l075)

### L076 — Indexes & Query Performance

- **Concepts that must be illustrated:** indexes , query plans , N+1 awareness , pagination.
- **Primary concept visual:** ER/schema and table animation: relationships → SQL/API action → result rows, query plan, integrity rule, migration, or index effect.
- **Worked-example/code/UI visual:** Animate Python/HTTP/SQL code or structured request line-by-line with payload, schema/table, response, and status/result visible together.
- **Practice and debugging visual:** Show failing request/response/schema/query/auth/database state → request/log/table evidence → minimal safe fix → passing response or test.
- **End-of-lesson deliverable visual:** Measure a slow/query-heavy path and apply an appropriate optimisation.
- **Asset handoff:** Starter L076_starter/; solution/review L076_solution/; asset IDs should use L076_intro, L076_concept_01, L076_demo, L076_debug, L076_task.
- **Detailed storyboard:** [L076 scene plan](CODELAUNCH_SCENES.md#l076)

### L077 — Uploads, Background Work & Operational Patterns

- **Concepts that must be illustrated:** file uploads , background tasks , size/type validation , job boundaries.
- **Primary concept visual:** Service map with endpoint cards, payloads, health/log/alert states, background work, deployment, and rollback transitions.
- **Worked-example/code/UI visual:** Animate Python/HTTP/SQL code or structured request line-by-line with payload, schema/table, response, and status/result visible together.
- **Practice and debugging visual:** Show failing request/response/schema/query/auth/database state → request/log/table evidence → minimal safe fix → passing response or test.
- **End-of-lesson deliverable visual:** Implement one controlled upload or background workflow with explicit validation.
- **Asset handoff:** Starter L077_starter/; solution/review L077_solution/; asset IDs should use L077_intro, L077_concept_01, L077_demo, L077_debug, L077_task.
- **Detailed storyboard:** [L077 scene plan](CODELAUNCH_SCENES.md#l077)

### L078 — Backend Testing

- **Concepts that must be illustrated:** unit/integration tests , test database , fixtures , API tests.
- **Primary concept visual:** ER/schema and table animation: relationships → SQL/API action → result rows, query plan, integrity rule, migration, or index effect.
- **Worked-example/code/UI visual:** Animate Python/HTTP/SQL code or structured request line-by-line with payload, schema/table, response, and status/result visible together.
- **Practice and debugging visual:** Show failing request/response/schema/query/auth/database state → request/log/table evidence → minimal safe fix → passing response or test.
- **End-of-lesson deliverable visual:** Create an automated backend test suite covering happy paths and failure cases.
- **Asset handoff:** Starter L078_starter/; solution/review L078_solution/; asset IDs should use L078_intro, L078_concept_01, L078_demo, L078_debug, L078_task.
- **Detailed storyboard:** [L078 scene plan](CODELAUNCH_SCENES.md#l078)

### L079 — Course Project Build & Security Review

- **Concepts that must be illustrated:** integration , security checklist , data integrity , documentation.
- **Primary concept visual:** Data cards/rows changing through indexing, mutation, iteration, mapping/filtering, lookup, nesting, and aggregation.
- **Worked-example/code/UI visual:** Animate Python/HTTP/SQL code or structured request line-by-line with payload, schema/table, response, and status/result visible together.
- **Practice and debugging visual:** Show failing request/response/schema/query/auth/database state → request/log/table evidence → minimal safe fix → passing response or test.
- **End-of-lesson deliverable visual:** Complete the CL04 API, review permissions/secrets/validation and close defects.
- **Asset handoff:** Starter L079_starter/; solution/review L079_solution/; asset IDs should use L079_intro, L079_concept_01, L079_demo, L079_debug, L079_task.
- **Detailed storyboard:** [L079 scene plan](CODELAUNCH_SCENES.md#l079)

### L080 — Deploying API + Database

- **Concepts that must be illustrated:** production config , managed database , HTTPS , health check , migration run.
- **Primary concept visual:** ER/schema and table animation: relationships → SQL/API action → result rows, query plan, integrity rule, migration, or index effect.
- **Worked-example/code/UI visual:** Animate Python/HTTP/SQL code or structured request line-by-line with payload, schema/table, response, and status/result visible together.
- **Practice and debugging visual:** Show failing request/response/schema/query/auth/database state → request/log/table evidence → minimal safe fix → passing response or test.
- **End-of-lesson deliverable visual:** Deploy the backend and database, verify a production health check and submit API documentation.
- **Asset handoff:** Starter L080_starter/; solution/review L080_solution/; asset IDs should use L080_intro, L080_concept_01, L080_demo, L080_debug, L080_task.
- **Detailed storyboard:** [L080 scene plan](CODELAUNCH_SCENES.md#l080)

## CL05 — Modern Full-Stack

Course visual language: Component trees, neutral browser UI, props/state transitions, forms, loading/error/empty states, API/network cards, and server/client diagrams.

### L081 — TypeScript Essentials for JavaScript Developers

- **Concepts that must be illustrated:** types , interfaces , unions , generics introduction , type inference.
- **Primary concept visual:** Before/after architecture or code cards with dependency arrows, highlighted smell/boundary, targeted change, and preserved behavior.
- **Worked-example/code/UI visual:** Animate TypeScript/React code line-by-line with component tree, props/state/data flow, and browser UI state visible together.
- **Practice and debugging visual:** Show wrong component/prop/state/form/data/loading/error/server-client state → UI/boundary evidence → targeted fix → verified UI/API result.
- **End-of-lesson deliverable visual:** Convert a small JavaScript module to TypeScript and resolve type errors deliberately.
- **Asset handoff:** Starter L081_starter/; solution/review L081_solution/; asset IDs should use L081_intro, L081_concept_01, L081_demo, L081_debug, L081_task.
- **Detailed storyboard:** [L081 scene plan](CODELAUNCH_SCENES.md#l081)

### L082 — React Fundamentals & JSX

- **Concepts that must be illustrated:** components , JSX , rendering , component tree.
- **Primary concept visual:** Component tree and browser-state animation showing props/state/data moving through components and loading, success, empty, and error states.
- **Worked-example/code/UI visual:** Animate TypeScript/React code line-by-line with component tree, props/state/data flow, and browser UI state visible together.
- **Practice and debugging visual:** Show wrong component/prop/state/form/data/loading/error/server-client state → UI/boundary evidence → targeted fix → verified UI/API result.
- **End-of-lesson deliverable visual:** Build a React interface from reusable components.
- **Asset handoff:** Starter L082_starter/; solution/review L082_solution/; asset IDs should use L082_intro, L082_concept_01, L082_demo, L082_debug, L082_task.
- **Detailed storyboard:** [L082 scene plan](CODELAUNCH_SCENES.md#l082)

### L083 — Props, Composition & Reuse

- **Concepts that must be illustrated:** props , children , composition , data flow.
- **Primary concept visual:** Component tree and browser-state animation showing props/state/data moving through components and loading, success, empty, and error states.
- **Worked-example/code/UI visual:** Animate TypeScript/React code line-by-line with component tree, props/state/data flow, and browser UI state visible together.
- **Practice and debugging visual:** Show wrong component/prop/state/form/data/loading/error/server-client state → UI/boundary evidence → targeted fix → verified UI/API result.
- **End-of-lesson deliverable visual:** Refactor a repetitive UI into reusable, configurable components.
- **Asset handoff:** Starter L083_starter/; solution/review L083_solution/; asset IDs should use L083_intro, L083_concept_01, L083_demo, L083_debug, L083_task.
- **Detailed storyboard:** [L083 scene plan](CODELAUNCH_SCENES.md#l083)

### L084 — State & Events in React

- **Concepts that must be illustrated:** useState , event handling , derived state , state updates.
- **Primary concept visual:** Event flow: user action → listener → prevent/default decision → state change → visible menu/form/UI result.
- **Worked-example/code/UI visual:** Animate TypeScript/React code line-by-line with component tree, props/state/data flow, and browser UI state visible together.
- **Practice and debugging visual:** Show wrong component/prop/state/form/data/loading/error/server-client state → UI/boundary evidence → targeted fix → verified UI/API result.
- **End-of-lesson deliverable visual:** Build an interactive component whose UI reflects state correctly.
- **Asset handoff:** Starter L084_starter/; solution/review L084_solution/; asset IDs should use L084_intro, L084_concept_01, L084_demo, L084_debug, L084_task.
- **Detailed storyboard:** [L084 scene plan](CODELAUNCH_SCENES.md#l084)

### L085 — Forms & Controlled Inputs

- **Concepts that must be illustrated:** controlled inputs , validation , submission , form state.
- **Primary concept visual:** Component tree and browser-state animation showing props/state/data moving through components and loading, success, empty, and error states.
- **Worked-example/code/UI visual:** Animate TypeScript/React code line-by-line with component tree, props/state/data flow, and browser UI state visible together.
- **Practice and debugging visual:** Show wrong component/prop/state/form/data/loading/error/server-client state → UI/boundary evidence → targeted fix → verified UI/API result.
- **End-of-lesson deliverable visual:** Build an accessible React form with validation and clear submission states.
- **Asset handoff:** Starter L085_starter/; solution/review L085_solution/; asset IDs should use L085_intro, L085_concept_01, L085_demo, L085_debug, L085_task.
- **Detailed storyboard:** [L085 scene plan](CODELAUNCH_SCENES.md#l085)

### L086 — Effects & Synchronising with External Systems

- **Concepts that must be illustrated:** useEffect , dependencies , cleanup , effect misuse.
- **Primary concept visual:** React effect lifecycle: render → dependency check → effect setup → external synchronization → cleanup, contrasted with unnecessary derived state.
- **Worked-example/code/UI visual:** Animate TypeScript/React code line-by-line with component tree, props/state/data flow, and browser UI state visible together.
- **Practice and debugging visual:** Show wrong component/prop/state/form/data/loading/error/server-client state → UI/boundary evidence → targeted fix → verified UI/API result.
- **End-of-lesson deliverable visual:** Use effects only where required and remove one unnecessary effect by deriving state instead.
- **Asset handoff:** Starter L086_starter/; solution/review L086_solution/; asset IDs should use L086_intro, L086_concept_01, L086_demo, L086_debug, L086_task.
- **Detailed storyboard:** [L086 scene plan](CODELAUNCH_SCENES.md#l086)

### L087 — Fetching Data from APIs

- **Concepts that must be illustrated:** data fetching , loading/error states , abort/cancellation awareness.
- **Primary concept visual:** Failure/evidence board with traceback, log, metric, or console evidence appearing before the minimal fix and retest.
- **Worked-example/code/UI visual:** Animate TypeScript/React code line-by-line with component tree, props/state/data flow, and browser UI state visible together.
- **Practice and debugging visual:** Show wrong component/prop/state/form/data/loading/error/server-client state → UI/boundary evidence → targeted fix → verified UI/API result.
- **End-of-lesson deliverable visual:** Connect the React UI to an API with explicit loading, empty and error states.
- **Asset handoff:** Starter L087_starter/; solution/review L087_solution/; asset IDs should use L087_intro, L087_concept_01, L087_demo, L087_debug, L087_task.
- **Detailed storyboard:** [L087 scene plan](CODELAUNCH_SCENES.md#l087)

### L088 — Routing & Application Structure

- **Concepts that must be illustrated:** routing , layouts , navigation , feature organisation.
- **Primary concept visual:** Route map and layout tree: URL changes select a route, shared layout remains stable, navigation highlights the active page, and features stay organised.
- **Worked-example/code/UI visual:** Animate TypeScript/React code line-by-line with component tree, props/state/data flow, and browser UI state visible together.
- **Practice and debugging visual:** Show wrong component/prop/state/form/data/loading/error/server-client state → UI/boundary evidence → targeted fix → verified UI/API result.
- **End-of-lesson deliverable visual:** Create a multi-route application with consistent layout and navigation.
- **Asset handoff:** Starter L088_starter/; solution/review L088_solution/; asset IDs should use L088_intro, L088_concept_01, L088_demo, L088_debug, L088_task.
- **Detailed storyboard:** [L088 scene plan](CODELAUNCH_SCENES.md#l088)

### L089 — Reusable UI & Design Systems

- **Concepts that must be illustrated:** component API , variants , tokens , composition.
- **Primary concept visual:** Component tree and browser-state animation showing props/state/data moving through components and loading, success, empty, and error states.
- **Worked-example/code/UI visual:** Animate TypeScript/React code line-by-line with component tree, props/state/data flow, and browser UI state visible together.
- **Practice and debugging visual:** Show wrong component/prop/state/form/data/loading/error/server-client state → UI/boundary evidence → targeted fix → verified UI/API result.
- **End-of-lesson deliverable visual:** Create a small reusable component set with consistent visual states.
- **Asset handoff:** Starter L089_starter/; solution/review L089_solution/; asset IDs should use L089_intro, L089_concept_01, L089_demo, L089_debug, L089_task.
- **Detailed storyboard:** [L089 scene plan](CODELAUNCH_SCENES.md#l089)

### L090 — Accessibility, Loading & Error UX

- **Concepts that must be illustrated:** focus , semantic components , error boundaries concepts , skeleton/status feedback.
- **Primary concept visual:** HTML skeleton and expanding DOM/semantic tree: tags wrap content, parent-child relationships are highlighted, and the rendered page changes with the tree.
- **Worked-example/code/UI visual:** Animate TypeScript/React code line-by-line with component tree, props/state/data flow, and browser UI state visible together.
- **Practice and debugging visual:** Show wrong component/prop/state/form/data/loading/error/server-client state → UI/boundary evidence → targeted fix → verified UI/API result.
- **End-of-lesson deliverable visual:** Audit and improve a React flow for accessibility and failure feedback.
- **Asset handoff:** Starter L090_starter/; solution/review L090_solution/; asset IDs should use L090_intro, L090_concept_01, L090_demo, L090_debug, L090_task.
- **Detailed storyboard:** [L090 scene plan](CODELAUNCH_SCENES.md#l090)

### L091 — Next.js Architecture: Server and Client Responsibilities

- **Concepts that must be illustrated:** routing , server/client components concepts , rendering choices , project structure.
- **Primary concept visual:** Component tree and browser-state animation showing props/state/data moving through components and loading, success, empty, and error states.
- **Worked-example/code/UI visual:** Animate TypeScript/React code line-by-line with component tree, props/state/data flow, and browser UI state visible together.
- **Practice and debugging visual:** Show wrong component/prop/state/form/data/loading/error/server-client state → UI/boundary evidence → targeted fix → verified UI/API result.
- **End-of-lesson deliverable visual:** Create a Next.js application and explain which code belongs on the server or client.
- **Asset handoff:** Starter L091_starter/; solution/review L091_solution/; asset IDs should use L091_intro, L091_concept_01, L091_demo, L091_debug, L091_task.
- **Detailed storyboard:** [L091 scene plan](CODELAUNCH_SCENES.md#l091)

### L092 — Data Loading & Rendering Strategies

- **Concepts that must be illustrated:** server data fetching , client fetching , caching concepts , freshness.
- **Primary concept visual:** Component tree and browser-state animation showing props/state/data moving through components and loading, success, empty, and error states.
- **Worked-example/code/UI visual:** Animate TypeScript/React code line-by-line with component tree, props/state/data flow, and browser UI state visible together.
- **Practice and debugging visual:** Show wrong component/prop/state/form/data/loading/error/server-client state → UI/boundary evidence → targeted fix → verified UI/API result.
- **End-of-lesson deliverable visual:** Implement two data-loading patterns and justify which is appropriate for each screen.
- **Asset handoff:** Starter L092_starter/; solution/review L092_solution/; asset IDs should use L092_intro, L092_concept_01, L092_demo, L092_debug, L092_task.
- **Detailed storyboard:** [L092 scene plan](CODELAUNCH_SCENES.md#l092)

### L093 — Forms, Mutations & Validation

- **Concepts that must be illustrated:** form submission , server-side validation , mutations , optimistic UI concepts.
- **Primary concept visual:** Mutation state timeline: form submit → optimistic UI → server validation → success rollback or confirmed update, with the client/server trust boundary marked.
- **Worked-example/code/UI visual:** Animate TypeScript/React code line-by-line with component tree, props/state/data flow, and browser UI state visible together.
- **Practice and debugging visual:** Show wrong component/prop/state/form/data/loading/error/server-client state → UI/boundary evidence → targeted fix → verified UI/API result.
- **End-of-lesson deliverable visual:** Implement a create/update flow with validation on both sides of the trust boundary.
- **Asset handoff:** Starter L093_starter/; solution/review L093_solution/; asset IDs should use L093_intro, L093_concept_01, L093_demo, L093_debug, L093_task.
- **Detailed storyboard:** [L093 scene plan](CODELAUNCH_SCENES.md#l093)

### L094 — Authentication Integration

- **Concepts that must be illustrated:** session/token integration , protected routes , identity state.
- **Primary concept visual:** Actors/resources/trust-boundary diagram with safe and unsafe paths, redacted secrets, permissions, and allow/deny/error states.
- **Worked-example/code/UI visual:** Animate TypeScript/React code line-by-line with component tree, props/state/data flow, and browser UI state visible together.
- **Practice and debugging visual:** Show wrong component/prop/state/form/data/loading/error/server-client state → UI/boundary evidence → targeted fix → verified UI/API result.
- **End-of-lesson deliverable visual:** Connect the frontend to the CL04 authentication backend and protect an application area.
- **Asset handoff:** Starter L094_starter/; solution/review L094_solution/; asset IDs should use L094_intro, L094_concept_01, L094_demo, L094_debug, L094_task.
- **Detailed storyboard:** [L094 scene plan](CODELAUNCH_SCENES.md#l094)

### L095 — Full-stack Data Integration

- **Concepts that must be illustrated:** API client layer , typed data , CRUD UI , error propagation.
- **Primary concept visual:** Failure/evidence board with traceback, log, metric, or console evidence appearing before the minimal fix and retest.
- **Worked-example/code/UI visual:** Animate TypeScript/React code line-by-line with component tree, props/state/data flow, and browser UI state visible together.
- **Practice and debugging visual:** Show wrong component/prop/state/form/data/loading/error/server-client state → UI/boundary evidence → targeted fix → verified UI/API result.
- **End-of-lesson deliverable visual:** Build a complete UI flow that reads and updates persistent backend data.
- **Asset handoff:** Starter L095_starter/; solution/review L095_solution/; asset IDs should use L095_intro, L095_concept_01, L095_demo, L095_debug, L095_task.
- **Detailed storyboard:** [L095 scene plan](CODELAUNCH_SCENES.md#l095)

### L096 — Search, Pagination & Data-heavy Interfaces

- **Concepts that must be illustrated:** query state , pagination , filters , URL state.
- **Primary concept visual:** Component tree and browser-state animation showing props/state/data moving through components and loading, success, empty, and error states.
- **Worked-example/code/UI visual:** Animate TypeScript/React code line-by-line with component tree, props/state/data flow, and browser UI state visible together.
- **Practice and debugging visual:** Show wrong component/prop/state/form/data/loading/error/server-client state → UI/boundary evidence → targeted fix → verified UI/API result.
- **End-of-lesson deliverable visual:** Build a shareable data-browsing interface with search/filter/pagination.
- **Asset handoff:** Starter L096_starter/; solution/review L096_solution/; asset IDs should use L096_intro, L096_concept_01, L096_demo, L096_debug, L096_task.
- **Detailed storyboard:** [L096 scene plan](CODELAUNCH_SCENES.md#l096)

### L097 — Application Performance

- **Concepts that must be illustrated:** bundle awareness , render profiling , image optimisation , caching.
- **Primary concept visual:** Timeline/trace/latency chart showing bottleneck or failure mode, timeout/retry behavior, and improved result.
- **Worked-example/code/UI visual:** Animate TypeScript/React code line-by-line with component tree, props/state/data flow, and browser UI state visible together.
- **Practice and debugging visual:** Show wrong component/prop/state/form/data/loading/error/server-client state → UI/boundary evidence → targeted fix → verified UI/API result.
- **End-of-lesson deliverable visual:** Measure a performance problem and make one evidence-based improvement.
- **Asset handoff:** Starter L097_starter/; solution/review L097_solution/; asset IDs should use L097_intro, L097_concept_01, L097_demo, L097_debug, L097_task.
- **Detailed storyboard:** [L097 scene plan](CODELAUNCH_SCENES.md#l097)

### L098 — Testing React Components

- **Concepts that must be illustrated:** component tests , user-event style tests , mocking boundaries.
- **Primary concept visual:** Event flow: user action → listener → prevent/default decision → state change → visible menu/form/UI result.
- **Worked-example/code/UI visual:** Animate TypeScript/React code line-by-line with component tree, props/state/data flow, and browser UI state visible together.
- **Practice and debugging visual:** Show wrong component/prop/state/form/data/loading/error/server-client state → UI/boundary evidence → targeted fix → verified UI/API result.
- **End-of-lesson deliverable visual:** Write tests around user-visible behaviour instead of implementation details.
- **Asset handoff:** Starter L098_starter/; solution/review L098_solution/; asset IDs should use L098_intro, L098_concept_01, L098_demo, L098_debug, L098_task.
- **Detailed storyboard:** [L098 scene plan](CODELAUNCH_SCENES.md#l098)

### L099 — End-to-end Testing Concepts

- **Concepts that must be illustrated:** critical journeys , browser automation , test data , flakiness.
- **Primary concept visual:** Test-boundary or test-pyramid visual: input → assertion → pass/fail evidence, fixtures/mocks, coverage judgement, and regression protection.
- **Worked-example/code/UI visual:** Animate TypeScript/React code line-by-line with component tree, props/state/data flow, and browser UI state visible together.
- **Practice and debugging visual:** Show wrong component/prop/state/form/data/loading/error/server-client state → UI/boundary evidence → targeted fix → verified UI/API result.
- **End-of-lesson deliverable visual:** Automate one critical user journey through the full application.
- **Asset handoff:** Starter L099_starter/; solution/review L099_solution/; asset IDs should use L099_intro, L099_concept_01, L099_demo, L099_debug, L099_task.
- **Detailed storyboard:** [L099 scene plan](CODELAUNCH_SCENES.md#l099)

### L100 — Deployment & Environment Management

- **Concepts that must be illustrated:** build , environment variables , preview/production , deployment checks.
- **Primary concept visual:** Pipeline animation from commit to checks to artifact to environment, with gates, logs, secrets, deploy, and rollback states.
- **Worked-example/code/UI visual:** Animate TypeScript/React code line-by-line with component tree, props/state/data flow, and browser UI state visible together.
- **Practice and debugging visual:** Show wrong component/prop/state/form/data/loading/error/server-client state → UI/boundary evidence → targeted fix → verified UI/API result.
- **End-of-lesson deliverable visual:** Deploy the full-stack application with separate development/production configuration.
- **Asset handoff:** Starter L100_starter/; solution/review L100_solution/; asset IDs should use L100_intro, L100_concept_01, L100_demo, L100_debug, L100_task.
- **Detailed storyboard:** [L100 scene plan](CODELAUNCH_SCENES.md#l100)

### L101 — Full-stack Project: Scope & Architecture

- **Concepts that must be illustrated:** requirements , user stories , data model , architecture diagram.
- **Primary concept visual:** Animated control-flow map with values, branch/loop paths, function call frames, parameters, scope, and returned results.
- **Worked-example/code/UI visual:** Animate TypeScript/React code line-by-line with component tree, props/state/data flow, and browser UI state visible together.
- **Practice and debugging visual:** Show wrong component/prop/state/form/data/loading/error/server-client state → UI/boundary evidence → targeted fix → verified UI/API result.
- **End-of-lesson deliverable visual:** Freeze a realistic project scope and produce the architecture/data model before implementation.
- **Asset handoff:** Starter L101_starter/; solution/review L101_solution/; asset IDs should use L101_intro, L101_concept_01, L101_demo, L101_debug, L101_task.
- **Detailed storyboard:** [L101 scene plan](CODELAUNCH_SCENES.md#l101)

### L102 — Full-stack Project Build I

- **Concepts that must be illustrated:** vertical slice , authentication , core data flow , incremental integration.
- **Primary concept visual:** Actors/resources/trust-boundary diagram with safe and unsafe paths, redacted secrets, permissions, and allow/deny/error states.
- **Worked-example/code/UI visual:** Animate TypeScript/React code line-by-line with component tree, props/state/data flow, and browser UI state visible together.
- **Practice and debugging visual:** Show wrong component/prop/state/form/data/loading/error/server-client state → UI/boundary evidence → targeted fix → verified UI/API result.
- **End-of-lesson deliverable visual:** Complete the first end-to-end vertical slice from UI through backend to database.
- **Asset handoff:** Starter L102_starter/; solution/review L102_solution/; asset IDs should use L102_intro, L102_concept_01, L102_demo, L102_debug, L102_task.
- **Detailed storyboard:** [L102 scene plan](CODELAUNCH_SCENES.md#l102)

### L103 — Full-stack Project Build II

- **Concepts that must be illustrated:** feature integration , edge cases , state/error handling.
- **Primary concept visual:** Failure/evidence board with traceback, log, metric, or console evidence appearing before the minimal fix and retest.
- **Worked-example/code/UI visual:** Animate TypeScript/React code line-by-line with component tree, props/state/data flow, and browser UI state visible together.
- **Practice and debugging visual:** Show wrong component/prop/state/form/data/loading/error/server-client state → UI/boundary evidence → targeted fix → verified UI/API result.
- **End-of-lesson deliverable visual:** Complete the remaining core features and resolve integration defects.
- **Asset handoff:** Starter L103_starter/; solution/review L103_solution/; asset IDs should use L103_intro, L103_concept_01, L103_demo, L103_debug, L103_task.
- **Detailed storyboard:** [L103 scene plan](CODELAUNCH_SCENES.md#l103)

### L104 — Hardening, Accessibility & Code Review

- **Concepts that must be illustrated:** a11y audit , security checks , peer/self review , refactoring.
- **Primary concept visual:** Actors/resources/trust-boundary diagram with safe and unsafe paths, redacted secrets, permissions, and allow/deny/error states.
- **Worked-example/code/UI visual:** Animate TypeScript/React code line-by-line with component tree, props/state/data flow, and browser UI state visible together.
- **Practice and debugging visual:** Show wrong component/prop/state/form/data/loading/error/server-client state → UI/boundary evidence → targeted fix → verified UI/API result.
- **End-of-lesson deliverable visual:** Run a structured code/UX/security review and fix prioritised issues.
- **Asset handoff:** Starter L104_starter/; solution/review L104_solution/; asset IDs should use L104_intro, L104_concept_01, L104_demo, L104_debug, L104_task.
- **Detailed storyboard:** [L104 scene plan](CODELAUNCH_SCENES.md#l104)

### L105 — Documentation, Demo & Course Assessment

- **Concepts that must be illustrated:** README , architecture note , demo script , deployment evidence.
- **Primary concept visual:** Before/after architecture or code cards with dependency arrows, highlighted smell/boundary, targeted change, and preserved behavior.
- **Worked-example/code/UI visual:** Animate TypeScript/React code line-by-line with component tree, props/state/data flow, and browser UI state visible together.
- **Practice and debugging visual:** Show wrong component/prop/state/form/data/loading/error/server-client state → UI/boundary evidence → targeted fix → verified UI/API result.
- **End-of-lesson deliverable visual:** Submit the deployed CL05 application, technical documentation and a short recorded demonstration.
- **Asset handoff:** Starter L105_starter/; solution/review L105_solution/; asset IDs should use L105_intro, L105_concept_01, L105_demo, L105_debug, L105_task.
- **Detailed storyboard:** [L105 scene plan](CODELAUNCH_SCENES.md#l105)

## CL06 — Professional Software Engineering

Course visual language: Architecture maps, readable code/diff cards, test evidence, threat models, dependency maps, CI/CD pipelines, containers, monitoring dashboards, and AI-review boards.

### L106 — Software Architecture & Separation of Concerns

- **Concepts that must be illustrated:** layers/modules , coupling/cohesion , boundaries , dependency direction.
- **Primary concept visual:** Before/after architecture or code cards with dependency arrows, highlighted smell/boundary, targeted change, and preserved behavior.
- **Worked-example/code/UI visual:** Animate code, YAML, Dockerfile, Git commands, prompts, or architecture text line-by-line with the resulting quality/security/operations state.
- **Practice and debugging visual:** Show engineering failure or risk → diff/test/log/pipeline/security/performance evidence → minimal remediation → quality gate passes.
- **End-of-lesson deliverable visual:** Map an existing application into responsibilities and identify one architecture smell.
- **Asset handoff:** Starter L106_starter/; solution/review L106_solution/; asset IDs should use L106_intro, L106_concept_01, L106_demo, L106_debug, L106_task.
- **Detailed storyboard:** [L106 scene plan](CODELAUNCH_SCENES.md#l106)

### L107 — Refactoring & Technical Debt

- **Concepts that must be illustrated:** code smells , safe refactoring , incremental change , regression protection.
- **Primary concept visual:** Before/after architecture or code cards with dependency arrows, highlighted smell/boundary, targeted change, and preserved behavior.
- **Worked-example/code/UI visual:** Animate code, YAML, Dockerfile, Git commands, prompts, or architecture text line-by-line with the resulting quality/security/operations state.
- **Practice and debugging visual:** Show engineering failure or risk → diff/test/log/pipeline/security/performance evidence → minimal remediation → quality gate passes.
- **End-of-lesson deliverable visual:** Refactor a problematic module without changing externally observable behaviour.
- **Asset handoff:** Starter L107_starter/; solution/review L107_solution/; asset IDs should use L107_intro, L107_concept_01, L107_demo, L107_debug, L107_task.
- **Detailed storyboard:** [L107 scene plan](CODELAUNCH_SCENES.md#l107)

### L108 — Readable Code, Interfaces & Documentation

- **Concepts that must be illustrated:** naming , function/API design , comments vs docs , contracts.
- **Primary concept visual:** Animated control-flow map with values, branch/loop paths, function call frames, parameters, scope, and returned results.
- **Worked-example/code/UI visual:** Animate code, YAML, Dockerfile, Git commands, prompts, or architecture text line-by-line with the resulting quality/security/operations state.
- **Practice and debugging visual:** Show engineering failure or risk → diff/test/log/pipeline/security/performance evidence → minimal remediation → quality gate passes.
- **End-of-lesson deliverable visual:** Improve a confusing interface and document the decisions another developer needs.
- **Asset handoff:** Starter L108_starter/; solution/review L108_solution/; asset IDs should use L108_intro, L108_concept_01, L108_demo, L108_debug, L108_task.
- **Detailed storyboard:** [L108 scene plan](CODELAUNCH_SCENES.md#l108)

### L109 — Testing Strategy

- **Concepts that must be illustrated:** test pyramid concepts , unit/integration/e2e boundaries , risk-based testing.
- **Primary concept visual:** Test-boundary or test-pyramid visual: input → assertion → pass/fail evidence, fixtures/mocks, coverage judgement, and regression protection.
- **Worked-example/code/UI visual:** Animate code, YAML, Dockerfile, Git commands, prompts, or architecture text line-by-line with the resulting quality/security/operations state.
- **Practice and debugging visual:** Show engineering failure or risk → diff/test/log/pipeline/security/performance evidence → minimal remediation → quality gate passes.
- **End-of-lesson deliverable visual:** Design a test strategy for an existing application based on risk and failure cost.
- **Asset handoff:** Starter L109_starter/; solution/review L109_solution/; asset IDs should use L109_intro, L109_concept_01, L109_demo, L109_debug, L109_task.
- **Detailed storyboard:** [L109 scene plan](CODELAUNCH_SCENES.md#l109)

### L110 — Building an Automated Test Suite

- **Concepts that must be illustrated:** coverage judgement , fixtures , mocks , CI-friendly tests.
- **Primary concept visual:** Test-boundary or test-pyramid visual: input → assertion → pass/fail evidence, fixtures/mocks, coverage judgement, and regression protection.
- **Worked-example/code/UI visual:** Animate code, YAML, Dockerfile, Git commands, prompts, or architecture text line-by-line with the resulting quality/security/operations state.
- **Practice and debugging visual:** Show engineering failure or risk → diff/test/log/pipeline/security/performance evidence → minimal remediation → quality gate passes.
- **End-of-lesson deliverable visual:** Implement a balanced automated test set and identify what should remain manually tested.
- **Asset handoff:** Starter L110_starter/; solution/review L110_solution/; asset IDs should use L110_intro, L110_concept_01, L110_demo, L110_debug, L110_task.
- **Detailed storyboard:** [L110 scene plan](CODELAUNCH_SCENES.md#l110)

### L111 — Systematic Debugging, Logging & Observability

- **Concepts that must be illustrated:** reproduction , logs , structured logging , metrics/traces concepts.
- **Primary concept visual:** Failure/evidence board with traceback, log, metric, or console evidence appearing before the minimal fix and retest.
- **Worked-example/code/UI visual:** Animate code, YAML, Dockerfile, Git commands, prompts, or architecture text line-by-line with the resulting quality/security/operations state.
- **Practice and debugging visual:** Show engineering failure or risk → diff/test/log/pipeline/security/performance evidence → minimal remediation → quality gate passes.
- **End-of-lesson deliverable visual:** Diagnose a multi-layer defect using evidence from logs and reproducible steps.
- **Asset handoff:** Starter L111_starter/; solution/review L111_solution/; asset IDs should use L111_intro, L111_concept_01, L111_demo, L111_debug, L111_task.
- **Detailed storyboard:** [L111 scene plan](CODELAUNCH_SCENES.md#l111)

### L112 — Git Branching, Pull Requests & Code Review

- **Concepts that must be illustrated:** branches , PRs , review comments , merge/conflicts.
- **Primary concept visual:** Source-control graph: working tree → staged diff → commit/branch → review/merge, with files and changes moving between states.
- **Worked-example/code/UI visual:** Animate code, YAML, Dockerfile, Git commands, prompts, or architecture text line-by-line with the resulting quality/security/operations state.
- **Practice and debugging visual:** Show engineering failure or risk → diff/test/log/pipeline/security/performance evidence → minimal remediation → quality gate passes.
- **End-of-lesson deliverable visual:** Complete a feature through branch, pull request, review changes and merge.
- **Asset handoff:** Starter L112_starter/; solution/review L112_solution/; asset IDs should use L112_intro, L112_concept_01, L112_demo, L112_debug, L112_task.
- **Detailed storyboard:** [L112 scene plan](CODELAUNCH_SCENES.md#l112)

### L113 — Threat Modelling & Common Web Vulnerabilities

- **Concepts that must be illustrated:** assets/actors , attack surface , injection , XSS/CSRF concepts , OWASP awareness.
- **Primary concept visual:** Data cards/rows changing through indexing, mutation, iteration, mapping/filtering, lookup, nesting, and aggregation.
- **Worked-example/code/UI visual:** Animate code, YAML, Dockerfile, Git commands, prompts, or architecture text line-by-line with the resulting quality/security/operations state.
- **Practice and debugging visual:** Show engineering failure or risk → diff/test/log/pipeline/security/performance evidence → minimal remediation → quality gate passes.
- **End-of-lesson deliverable visual:** Produce a lightweight threat model and fix one intentionally vulnerable pattern.
- **Asset handoff:** Starter L113_starter/; solution/review L113_solution/; asset IDs should use L113_intro, L113_concept_01, L113_demo, L113_debug, L113_task.
- **Detailed storyboard:** [L113 scene plan](CODELAUNCH_SCENES.md#l113)

### L114 — Secrets, Dependencies & Supply-chain Risk

- **Concepts that must be illustrated:** secret scanning , dependency updates , lockfiles , least privilege.
- **Primary concept visual:** Actors/resources/trust-boundary diagram with safe and unsafe paths, redacted secrets, permissions, and allow/deny/error states.
- **Worked-example/code/UI visual:** Animate code, YAML, Dockerfile, Git commands, prompts, or architecture text line-by-line with the resulting quality/security/operations state.
- **Practice and debugging visual:** Show engineering failure or risk → diff/test/log/pipeline/security/performance evidence → minimal remediation → quality gate passes.
- **End-of-lesson deliverable visual:** Audit a repository for exposed secrets and risky dependencies and document remediation.
- **Asset handoff:** Starter L114_starter/; solution/review L114_solution/; asset IDs should use L114_intro, L114_concept_01, L114_demo, L114_debug, L114_task.
- **Detailed storyboard:** [L114 scene plan](CODELAUNCH_SCENES.md#l114)

### L115 — Performance Profiling & Optimisation

- **Concepts that must be illustrated:** measurement , profiling , latency , database/app/frontend bottlenecks.
- **Primary concept visual:** ER/schema and table animation: relationships → SQL/API action → result rows, query plan, integrity rule, migration, or index effect.
- **Worked-example/code/UI visual:** Animate code, YAML, Dockerfile, Git commands, prompts, or architecture text line-by-line with the resulting quality/security/operations state.
- **Practice and debugging visual:** Show engineering failure or risk → diff/test/log/pipeline/security/performance evidence → minimal remediation → quality gate passes.
- **End-of-lesson deliverable visual:** Measure a real bottleneck and verify that an optimisation improves the measured result.
- **Asset handoff:** Starter L115_starter/; solution/review L115_solution/; asset IDs should use L115_intro, L115_concept_01, L115_demo, L115_debug, L115_task.
- **Detailed storyboard:** [L115 scene plan](CODELAUNCH_SCENES.md#l115)

### L116 — Reliability & Failure Design

- **Concepts that must be illustrated:** timeouts , retries , idempotence , graceful degradation.
- **Primary concept visual:** Timeline/trace/latency chart showing bottleneck or failure mode, timeout/retry behavior, and improved result.
- **Worked-example/code/UI visual:** Animate code, YAML, Dockerfile, Git commands, prompts, or architecture text line-by-line with the resulting quality/security/operations state.
- **Practice and debugging visual:** Show engineering failure or risk → diff/test/log/pipeline/security/performance evidence → minimal remediation → quality gate passes.
- **End-of-lesson deliverable visual:** Design a failure path for an external dependency and prevent duplicate or unsafe retries.
- **Asset handoff:** Starter L116_starter/; solution/review L116_solution/; asset IDs should use L116_intro, L116_concept_01, L116_demo, L116_debug, L116_task.
- **Detailed storyboard:** [L116 scene plan](CODELAUNCH_SCENES.md#l116)

### L117 — CI/CD Concepts

- **Concepts that must be illustrated:** pipeline stages , quality gates , artifacts , environments.
- **Primary concept visual:** Python execution pipeline: command/code input → interpreter or file/data transformation → terminal, table, JSON, CSV, or chart output.
- **Worked-example/code/UI visual:** Animate code, YAML, Dockerfile, Git commands, prompts, or architecture text line-by-line with the resulting quality/security/operations state.
- **Practice and debugging visual:** Show engineering failure or risk → diff/test/log/pipeline/security/performance evidence → minimal remediation → quality gate passes.
- **End-of-lesson deliverable visual:** Design a pipeline from commit to production with explicit checks and rollback thinking.
- **Asset handoff:** Starter L117_starter/; solution/review L117_solution/; asset IDs should use L117_intro, L117_concept_01, L117_demo, L117_debug, L117_task.
- **Detailed storyboard:** [L117 scene plan](CODELAUNCH_SCENES.md#l117)

### L118 — GitHub Actions: Automated Quality Pipeline

- **Concepts that must be illustrated:** workflow YAML , test/lint/build jobs , secrets.
- **Primary concept visual:** Source-control graph: working tree → staged diff → commit/branch → review/merge, with files and changes moving between states.
- **Worked-example/code/UI visual:** Animate code, YAML, Dockerfile, Git commands, prompts, or architecture text line-by-line with the resulting quality/security/operations state.
- **Practice and debugging visual:** Show engineering failure or risk → diff/test/log/pipeline/security/performance evidence → minimal remediation → quality gate passes.
- **End-of-lesson deliverable visual:** Implement an automated pipeline that runs the project's quality checks on changes.
- **Asset handoff:** Starter L118_starter/; solution/review L118_solution/; asset IDs should use L118_intro, L118_concept_01, L118_demo, L118_debug, L118_task.
- **Detailed storyboard:** [L118 scene plan](CODELAUNCH_SCENES.md#l118)

### L119 — Containers & Reproducible Runtime

- **Concepts that must be illustrated:** container image , Dockerfile , ports , environment , volumes concepts.
- **Primary concept visual:** Pipeline animation from commit to checks to artifact to environment, with gates, logs, secrets, deploy, and rollback states.
- **Worked-example/code/UI visual:** Animate code, YAML, Dockerfile, Git commands, prompts, or architecture text line-by-line with the resulting quality/security/operations state.
- **Practice and debugging visual:** Show engineering failure or risk → diff/test/log/pipeline/security/performance evidence → minimal remediation → quality gate passes.
- **End-of-lesson deliverable visual:** Containerise an application and run it consistently from a clean environment.
- **Asset handoff:** Starter L119_starter/; solution/review L119_solution/; asset IDs should use L119_intro, L119_concept_01, L119_demo, L119_debug, L119_task.
- **Detailed storyboard:** [L119 scene plan](CODELAUNCH_SCENES.md#l119)

### L120 — Production Deployment & Monitoring

- **Concepts that must be illustrated:** health checks , logs , alerts concepts , runbook.
- **Primary concept visual:** Service map with endpoint cards, payloads, health/log/alert states, background work, deployment, and rollback transitions.
- **Worked-example/code/UI visual:** Animate code, YAML, Dockerfile, Git commands, prompts, or architecture text line-by-line with the resulting quality/security/operations state.
- **Practice and debugging visual:** Show engineering failure or risk → diff/test/log/pipeline/security/performance evidence → minimal remediation → quality gate passes.
- **End-of-lesson deliverable visual:** Deploy the hardened application and create a minimal operational runbook.
- **Asset handoff:** Starter L120_starter/; solution/review L120_solution/; asset IDs should use L120_intro, L120_concept_01, L120_demo, L120_debug, L120_task.
- **Detailed storyboard:** [L120 scene plan](CODELAUNCH_SCENES.md#l120)

### L121 — AI-assisted Development Workflows

- **Concepts that must be illustrated:** AI coding assistant roles , specification quality , context , verification.
- **Primary concept visual:** Human–AI workflow: specification/context → generated proposal/code → verification/review → accepted, revised, or rejected outcome.
- **Worked-example/code/UI visual:** Animate code, YAML, Dockerfile, Git commands, prompts, or architecture text line-by-line with the resulting quality/security/operations state.
- **Practice and debugging visual:** Show engineering failure or risk → diff/test/log/pipeline/security/performance evidence → minimal remediation → quality gate passes.
- **End-of-lesson deliverable visual:** Use AI to accelerate a bounded feature while keeping the human developer responsible for design and acceptance.
- **Asset handoff:** Starter L121_starter/; solution/review L121_solution/; asset IDs should use L121_intro, L121_concept_01, L121_demo, L121_debug, L121_task.
- **Detailed storyboard:** [L121 scene plan](CODELAUNCH_SCENES.md#l121)

### L122 — Prompting AI for Code, Tests & Documentation

- **Concepts that must be illustrated:** task decomposition , constraints , examples , acceptance criteria.
- **Primary concept visual:** Test-boundary or test-pyramid visual: input → assertion → pass/fail evidence, fixtures/mocks, coverage judgement, and regression protection.
- **Worked-example/code/UI visual:** Animate code, YAML, Dockerfile, Git commands, prompts, or architecture text line-by-line with the resulting quality/security/operations state.
- **Practice and debugging visual:** Show engineering failure or risk → diff/test/log/pipeline/security/performance evidence → minimal remediation → quality gate passes.
- **End-of-lesson deliverable visual:** Write a high-quality coding task specification and compare weak versus strong AI output.
- **Asset handoff:** Starter L122_starter/; solution/review L122_solution/; asset IDs should use L122_intro, L122_concept_01, L122_demo, L122_debug, L122_task.
- **Detailed storyboard:** [L122 scene plan](CODELAUNCH_SCENES.md#l122)

### L123 — Reviewing AI-generated Code

- **Concepts that must be illustrated:** hallucinated APIs , security defects , logic errors , licensing/provenance awareness.
- **Primary concept visual:** Failure/evidence board with traceback, log, metric, or console evidence appearing before the minimal fix and retest.
- **Worked-example/code/UI visual:** Animate code, YAML, Dockerfile, Git commands, prompts, or architecture text line-by-line with the resulting quality/security/operations state.
- **Practice and debugging visual:** Show engineering failure or risk → diff/test/log/pipeline/security/performance evidence → minimal remediation → quality gate passes.
- **End-of-lesson deliverable visual:** Audit generated code line by line and reject/fix unsafe or unverifiable output.
- **Asset handoff:** Starter L123_starter/; solution/review L123_solution/; asset IDs should use L123_intro, L123_concept_01, L123_demo, L123_debug, L123_task.
- **Detailed storyboard:** [L123 scene plan](CODELAUNCH_SCENES.md#l123)

### L124 — Production-readiness Audit & Refactor Sprint

- **Concepts that must be illustrated:** checklist , prioritisation , risk , refactoring.
- **Primary concept visual:** Data cards/rows changing through indexing, mutation, iteration, mapping/filtering, lookup, nesting, and aggregation.
- **Worked-example/code/UI visual:** Animate code, YAML, Dockerfile, Git commands, prompts, or architecture text line-by-line with the resulting quality/security/operations state.
- **Practice and debugging visual:** Show engineering failure or risk → diff/test/log/pipeline/security/performance evidence → minimal remediation → quality gate passes.
- **End-of-lesson deliverable visual:** Conduct the formal CL06 audit and implement the highest-priority engineering fixes.
- **Asset handoff:** Starter L124_starter/; solution/review L124_solution/; asset IDs should use L124_intro, L124_concept_01, L124_demo, L124_debug, L124_task.
- **Detailed storyboard:** [L124 scene plan](CODELAUNCH_SCENES.md#l124)

### L125 — Professional Software Engineering Assessment

- **Concepts that must be illustrated:** technical explanation , review defence , handover , reflection.
- **Primary concept visual:** Structured product board connecting problem, scope, evidence, decisions, risks, prototype, deployment, reflection, and portfolio artifacts.
- **Worked-example/code/UI visual:** Animate code, YAML, Dockerfile, Git commands, prompts, or architecture text line-by-line with the resulting quality/security/operations state.
- **Practice and debugging visual:** Show engineering failure or risk → diff/test/log/pipeline/security/performance evidence → minimal remediation → quality gate passes.
- **End-of-lesson deliverable visual:** Submit the audited application, CI evidence, security/testing notes and defend major engineering decisions.
- **Asset handoff:** Starter L125_starter/; solution/review L125_solution/; asset IDs should use L125_intro, L125_concept_01, L125_demo, L125_debug, L125_task.
- **Detailed storyboard:** [L125 scene plan](CODELAUNCH_SCENES.md#l125)

## CAP — CodeLaunch Full-Stack Capstone

Course visual language: Product/specification boards, architecture/data-model diagrams, illustrated prototype UI, test/deployment evidence, demo narrative cards, and portfolio boards.

### L126 — Capstone: Problem Framing & Product Specification

- **Concepts that must be illustrated:** user problem , scope , acceptance criteria , ethical/risk considerations.
- **Primary concept visual:** Animated control-flow map with values, branch/loop paths, function call frames, parameters, scope, and returned results.
- **Worked-example/code/UI visual:** Animate the proposal, architecture, prototype, tests, deployment notes, or defence evidence as structured cards connected to the outcome.
- **Practice and debugging visual:** Show a requirement/prototype/implementation contradiction → acceptance-criterion evidence → decision or change → verified product outcome.
- **End-of-lesson deliverable visual:** Submit an approved capstone proposal with user problem, requirements and measurable acceptance criteria.
- **Asset handoff:** Starter L126_starter/; solution/review L126_solution/; asset IDs should use L126_intro, L126_concept_01, L126_demo, L126_debug, L126_task.
- **Detailed storyboard:** [L126 scene plan](CODELAUNCH_SCENES.md#l126)

### L127 — Capstone: Architecture, Data Model & Prototype

- **Concepts that must be illustrated:** architecture , data model , API/UI boundaries , prototype.
- **Primary concept visual:** Before/after architecture or code cards with dependency arrows, highlighted smell/boundary, targeted change, and preserved behavior.
- **Worked-example/code/UI visual:** Animate the proposal, architecture, prototype, tests, deployment notes, or defence evidence as structured cards connected to the outcome.
- **Practice and debugging visual:** Show a requirement/prototype/implementation contradiction → acceptance-criterion evidence → decision or change → verified product outcome.
- **End-of-lesson deliverable visual:** Produce the architecture diagram, schema/API plan and a working vertical-slice prototype.
- **Asset handoff:** Starter L127_starter/; solution/review L127_solution/; asset IDs should use L127_intro, L127_concept_01, L127_demo, L127_debug, L127_task.
- **Detailed storyboard:** [L127 scene plan](CODELAUNCH_SCENES.md#l127)

### L128 — Capstone: Implementation & Testing Sprint

- **Concepts that must be illustrated:** incremental delivery , tests , integration , issue tracking.
- **Primary concept visual:** Test-boundary or test-pyramid visual: input → assertion → pass/fail evidence, fixtures/mocks, coverage judgement, and regression protection.
- **Worked-example/code/UI visual:** Animate the proposal, architecture, prototype, tests, deployment notes, or defence evidence as structured cards connected to the outcome.
- **Practice and debugging visual:** Show a requirement/prototype/implementation contradiction → acceptance-criterion evidence → decision or change → verified product outcome.
- **End-of-lesson deliverable visual:** Complete the core application and demonstrate passing tests for critical behaviour.
- **Asset handoff:** Starter L128_starter/; solution/review L128_solution/; asset IDs should use L128_intro, L128_concept_01, L128_demo, L128_debug, L128_task.
- **Detailed storyboard:** [L128 scene plan](CODELAUNCH_SCENES.md#l128)

### L129 — Capstone: Deployment, Documentation & Demo

- **Concepts that must be illustrated:** production deployment , README , runbook , demo narrative.
- **Primary concept visual:** Service map with endpoint cards, payloads, health/log/alert states, background work, deployment, and rollback transitions.
- **Worked-example/code/UI visual:** Animate the proposal, architecture, prototype, tests, deployment notes, or defence evidence as structured cards connected to the outcome.
- **Practice and debugging visual:** Show a requirement/prototype/implementation contradiction → acceptance-criterion evidence → decision or change → verified product outcome.
- **End-of-lesson deliverable visual:** Deploy the capstone and prepare technical/user documentation plus a concise demo.
- **Asset handoff:** Starter L129_starter/; solution/review L129_solution/; asset IDs should use L129_intro, L129_concept_01, L129_demo, L129_debug, L129_task.
- **Detailed storyboard:** [L129 scene plan](CODELAUNCH_SCENES.md#l129)

### L130 — Capstone: Defence & Portfolio Review

- **Concepts that must be illustrated:** technical defence , portfolio curation , reflection , next-step plan.
- **Primary concept visual:** Structured product board connecting problem, scope, evidence, decisions, risks, prototype, deployment, reflection, and portfolio artifacts.
- **Worked-example/code/UI visual:** Animate the proposal, architecture, prototype, tests, deployment notes, or defence evidence as structured cards connected to the outcome.
- **Practice and debugging visual:** Show a requirement/prototype/implementation contradiction → acceptance-criterion evidence → decision or change → verified product outcome.
- **End-of-lesson deliverable visual:** Defend the application decisions, complete the portfolio review and satisfy the Plan-level completion rubric.
- **Asset handoff:** Starter L130_starter/; solution/review L130_solution/; asset IDs should use L130_intro, L130_concept_01, L130_demo, L130_debug, L130_task.
- **Detailed storyboard:** [L130 scene plan](CODELAUNCH_SCENES.md#l130)

## Production handoff

Do not start rendering a lesson until its concept visuals, code/spec panel, UI/data state sequence, debugging board, knowledge check, recap, and task card are all listed and checked against the manuscript. If a scene currently says “screen demonstration,” interpret it as an illustrated simulation, never as live capture.
