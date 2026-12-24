"""Generate the full-screen classroom for Lessons 1, 4, and 5."""
from __future__ import annotations

import importlib.util
import json
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
SOURCE = ROOT / "CODELAUNCH_SCENES.md"
OUTPUT = ROOT / "lesson_1_4_5_fullscreen_classroom.html"


def load_module():
    path = ROOT / "scripts" / "generate_lesson_2_3_fullscreen.py"
    spec = importlib.util.spec_from_file_location("lesson23", path)
    if spec is None or spec.loader is None:
        raise RuntimeError("Could not load the shared classroom template")
    module = importlib.util.module_from_spec(spec)
    spec.loader.exec_module(module)
    return module


def make_data(story):
    lessons = story.parse_scenes(SOURCE.read_text(encoding="utf-8"))
    wanted = {"L001", "L004", "L005"}
    titles = {
        "L001": "How the Web Works, VS Code, Files & Terminal",
        "L004": "CSS Foundations: Selectors, Properties & the Cascade",
        "L005": "First JavaScript, DevTools & Week 1 Consolidation",
    }
    result = {}
    for lesson in lessons:
        if lesson["id"] not in wanted:
            continue
        beats = []
        for scene in lesson["scenes"]:
            sentences = story.split_sentences(scene["narration"])
            for number, sentence in enumerate(sentences, 1):
                combined = " ".join((titles[lesson["id"]], scene["title"], scene["role"], sentence))
                family = story.family(combined)
                mode = story.classify(sentence, scene["title"], scene["role"])
                spec = story.RENDER[family]
                words = max(1, len(sentence.split()))
                duration = max(3.0, round(words * 0.34 + (3.0 if mode == "prediction" else 1.0), 1))
                cue = scene["cues"][min(number - 1, len(scene["cues"]) - 1)] if scene["cues"] else scene["visual"]
                beats.append({
                    "id": f"{lesson['id'].lower()}-{scene['number']}-{number:02d}",
                    "lesson": lesson["id"], "title": titles[lesson["id"]],
                    "scene": scene["number"], "sceneTitle": scene["title"], "role": scene["role"],
                    "sceneMode": scene_mode(lesson["id"], scene["number"], scene["title"]),
                    "sentence": sentence, "cue": cue, "family": family, "mode": mode,
                    "duration": duration, "frame": spec["frame"], "seed": spec["seed"],
                    "codeGuide": spec["code"], "animateGuide": spec["animate"],
                    "evidence": spec["evidence"], "learner": spec["learner"],
                })
        result[lesson["id"]] = beats
    if set(result) != wanted:
        raise RuntimeError(f"Expected {sorted(wanted)}, found {sorted(result)}")
    return result


def scene_mode(lesson_id: str, number: str, title: str) -> str:
    """Choose the visual teaching template for a manuscript scene."""
    number = str(number).zfill(2)
    if lesson_id == "L001":
        return {
            "01": "intro", "02": "browser-server", "03": "vscode", "04": "folders",
            "05": "terminal-basics", "06": "terminal-command", "07": "terminal-command",
            "08": "terminal-command", "09": "terminal-command", "10": "terminal-command",
            "11": "knowledge", "12": "practice", "13": "terminal-command", "14": "terminal-command",
            "15": "terminal-command", "16": "file-purpose", "17": "debug", "18": "debug",
            "19": "debug", "20": "recap", "21": "task",
        }.get(number, "terminal-basics")
    if lesson_id == "L004":
        return {
            "01": "intro", "02": "selectors", "03": "properties", "04": "inheritance",
            "05": "cascade", "06": "spacing", "07": "css-demo", "08": "css-demo",
            "09": "knowledge", "10": "practice", "11": "practice", "12": "practice",
            "13": "practice", "14": "practice", "15": "debug", "16": "debug",
            "17": "debug", "18": "recap", "19": "task",
        }.get(number, "css-demo")
    return {
        "01": "intro", "02": "script-loading", "03": "console", "04": "devtools",
        "05": "statements", "06": "debugging", "07": "js-demo", "08": "js-demo",
        "09": "knowledge", "10": "practice", "11": "practice", "12": "practice",
        "13": "practice", "14": "practice", "15": "debug", "16": "debug",
        "17": "debug", "18": "recap", "19": "task",
    }.get(number, "js-demo")


def replace_function(html: str, name: str, next_name: str, replacement: str) -> str:
    start = html.index(f"    function {name}")
    end = html.index(f"    function {next_name}", start)
    return html[:start] + replacement + html[end:]


CODE = r'''    function codeFor(beat) {
      const s = beat.sentence.toLowerCase(), wrong = !state.revealed && beat.mode === 'failure', mode = beat.sceneMode;
      if (mode === 'intro') return ['# lesson route', '1  concepts', '2  demonstration', '3  guided practice', '4  debugging', '5  independent task'];
      if (mode === 'browser-server') return ['browser  ── GET /index.html ──>  server', 'browser  <─ HTML / CSS / JS ── server', '# request → response'];
      if (mode === 'vscode') return ['EXPLORER', '  codelaunch-site/', '    index.html', '    style.css', '    script.js', '', 'EDITOR  index.html'];
      if (mode === 'folders') return ['codelaunch-site/', '├─ index.html', '├─ style.css', '└─ script.js'];
      if (mode === 'knowledge') return ['# prediction', 'Which command creates a new folder?', '', 'mkdir   cd   touch   pwd   ls'];
      if (mode === 'practice') return ['# guided practice', 'PS C:\\CodeLaunch>', 'starter project → make one change', 'save → observe → explain'];
      if (mode === 'file-purpose') return ['index.html  → page structure', 'style.css   → visual presentation', 'script.js   → behaviour'];
      if (mode === 'recap') return ['# recap', 'browser ↔ server', 'VS Code ↔ files ↔ terminal', 'observe evidence before editing'];
      if (mode === 'task') return ['# independent task', 'mkdir codelaunch-site', 'touch index.html style.css script.js', 'verify with pwd and ls'];
      if (mode === 'debug') return wrong ? ['PS C:\\CodeLaunch>', 'ls codelaunch_site', 'ERROR: path not found'] : ['PS C:\\CodeLaunch\\codelaunch-site>', 'pwd', 'ls', 'RESULT: working directory and files confirmed'];
      if (mode === 'selectors') return ['p { color: navy; }', 'p.urgent { color: teal; }', '<p>Ordinary notice</p>', '<p class="urgent">Urgent notice</p>'];
      if (mode === 'properties') return ['p.urgent {', '  color: teal;', '}', '/* property: color · value: teal */'];
      if (mode === 'inheritance') return ['main { color: navy; }', 'p { /* inherits color */ }', 'p.urgent { color: teal; }'];
      if (mode === 'cascade') return ['p { color: navy; }', 'p { color: purple; }', 'p.urgent { color: teal; }', '/* winner: .urgent */'];
      if (mode === 'spacing') return ['body {', '  max-width: 900px;', '  margin: 0 auto;', '  padding: 2rem;', '}', 'nav a { margin-right: 1rem; }'];
      if (mode === 'css-demo') return ['body { font-family: Arial; }', 'p { color: navy; }', 'p.urgent { color: teal; }', 'nav a { margin-right: 1rem; }'];
      if (mode === 'statements') return ['const total = 3 + 4;', 'console.log(total);', '// total → 7'];
      if (mode === 'script-loading') return ['<script src="script.js" defer><\\/script>', '/* HTML requests JavaScript */', 'save → reload → run'];
      if (mode === 'console') return ['console.log("CodeLaunch is running");', 'const total = 3 + 4;', 'console.log(total);'];
      if (mode === 'devtools') return ['Network: GET /script.js', 'Status: 200 OK', 'Console: CodeLaunch is running'];
      if (mode === 'debugging') return wrong ? ['const total = 3 + 4;', 'console.log(totl);', 'ReferenceError: totl is not defined'] : ['const total = 3 + 4;', 'console.log(total);', 'Console: 7'];
      if (mode === 'js-demo') return ['<script src="script.js" defer><\\/script>', 'const heading = document.querySelector("h1");', 'console.log(heading.textContent);'];
      if (beat.lesson === 'L001') {
        if (/mkdir|folder|directory/.test(s)) return ['PS C:\\CodeLaunch>', wrong ? 'mkdir codelaunch_site' : 'mkdir codelaunch-site', 'Created folder: codelaunch-site'];
        if (/cd |change into|inside the folder/.test(s)) return ['PS C:\\CodeLaunch>', 'cd codelaunch-site', 'PS C:\\CodeLaunch\\codelaunch-site>'];
        if (/touch|create.*files|index\.html|style\.css|script\.js/.test(s)) return ['PS C:\\CodeLaunch\\codelaunch-site>', 'touch index.html style.css script.js', 'index.html    style.css    script.js'];
        if (/pwd|working directory|where.*am/.test(s)) return ['PS C:\\CodeLaunch\\codelaunch-site>', 'pwd', 'C:\\CodeLaunch\\codelaunch-site'];
        if (/ls|list.*file|file.*list/.test(s)) return ['PS C:\\CodeLaunch\\codelaunch-site>', 'ls', 'index.html    style.css    script.js'];
        if (wrong || /cannot|not found|failed|wrong command|error/.test(s)) return ['PS C:\\CodeLaunch\\codelaunch-site>', 'ls codelaunch_site', 'ls : Cannot find path codelaunch_site'];
        return ['PS C:\\CodeLaunch>', 'mkdir codelaunch-site', 'cd codelaunch-site', 'touch index.html style.css script.js'];
      }
      if (beat.lesson === 'L004') {
        if (/selector|paragraph|urgent|specificity|class/.test(s)) return ['p { color: navy; }', 'p.urgent { color: teal; }', '<p>Ordinary notice</p>', '<p class="urgent">Urgent notice</p>'];
        if (/property|value|font-size|color|teal|purple|declaration/.test(s)) return ['p.urgent {', '  color: ' + (state.revealed ? 'purple' : 'teal') + ';', '}', '/* property: color · value: teal */'];
        if (/inherit|parent|child|ancestor/.test(s)) return ['main { color: navy; }', 'p { /* inherits color */ }', 'p.urgent { color: teal; }'];
        if (/cascade|winning|devtools|computed|crossed/.test(s)) return ['p { color: navy; }', 'p { color: purple; }', 'p.urgent { color: teal; }', '/* winner: .urgent */'];
        if (/spacing|typography|margin|max width|line height|nav/.test(s)) return ['body {', '  max-width: 900px;', '  margin: 0 auto;', '  padding: 2rem;', '}', 'nav a { margin-right: 1rem; }'];
        if (wrong || /missing|failed|does not|kept.*original|wrong selector/.test(s)) return ['<link rel="stylesheet" href="styles.css">', 'p.urgnt { color: teal; }', '/* file is style.css; class is urgent */'];
        return ['body { font-family: Arial, sans-serif; }', 'p { color: navy; }', 'p.urgent { color: teal; }', 'nav a { margin-right: 1rem; }'];
      }
      if (/script.*load|script tag|source address|defer|file.*folder/.test(s)) return ['<script src="script.js" defer><\/script>', '<script src="' + (wrong ? 'scripts.js' : 'script.js') + '" defer><\/script>', '/* HTML requests the JavaScript file */'];
      if (wrong || /referenceerror|missing|no console|fails|error|totl|scripts dot/.test(s)) return ['<script src="scripts.js" defer><\/script>', 'const total = 3 + 4;', 'console.log(totl);', '// file or name does not match'];
      if (/console|log|message|printed|value/.test(s)) return ['const total = 3 + 4;', 'console.log("CodeLaunch is running");', 'console.log(total);'];
      if (/const|statement|addition|operand|quantity|zero|result/.test(s)) return ['const total = 3 + 4;', 'console.log(total);', '// total → 7'];
      if (/network|request|devtools|reload|inspect/.test(s)) return ['Network: GET /script.js', 'Status: 200 OK', 'Console: CodeLaunch is running'];
      return ['<script src="script.js" defer><\/script>', 'const heading = document.querySelector("h1");', 'console.log(heading.textContent);'];
    }
'''

ACTIVE = r'''    function activeLine(text, beat) {
      const s = beat.sentence.toLowerCase();
      if (beat.lesson === 'L001') return /mkdir|cd |touch|pwd|ls|cannot|created|index\.html|style\.css|script\.js/i.test(text);
      if (beat.lesson === 'L004') return /color|urgent|selector|margin|max-width|font|nav|link|inherit|winner/i.test(text);
      return /script|console|total|log|network|status|reference|error|heading/i.test(text);
    }
'''


MECHANISM = r'''    function renderMechanism(beat) {
      const s = beat.sentence.toLowerCase(), wrong = !state.revealed && beat.mode === 'failure', mode = beat.sceneMode;
      if (mode === 'intro' || mode === 'recap') {
        $('mechanismTitle').textContent = mode === 'intro' ? 'Lesson route' : 'What remains in memory'; $('mechanismKind').textContent = 'MAP';
        $('mechanismBody').innerHTML = '<div class="summary-grid"><div><b>Concept</b>name the idea in plain language</div><div><b>Demonstration</b>watch one small change</div><div><b>Practice</b>predict and test</div><div><b>Evidence</b>explain what proves it</div></div><div class="status ok"><strong>Current rule:</strong> one change, one observable result, one explanation.</div>';
        return;
      }
      if (mode === 'browser-server') {
        $('mechanismTitle').textContent = 'Browser / server journey'; $('mechanismKind').textContent = 'REQUEST → RESPONSE';
        $('mechanismBody').innerHTML = '<div class="diagram"><div class="diagram-row"><span class="diagram-node primary">Browser</span><span class="diagram-arrow">→</span><span class="diagram-node">HTTP request</span></div><div class="diagram-row"><span class="diagram-node">Server finds file</span><span class="diagram-arrow">→</span><span class="diagram-node primary">HTML / CSS / JS response</span></div></div><div class="status ok"><strong>Cause and effect:</strong> the browser asks; the server returns a resource; the browser renders it.</div>';
        return;
      }
      if (mode === 'vscode') {
        $('mechanismTitle').textContent = 'VS Code interface'; $('mechanismKind').textContent = 'EDITOR MAP';
        $('mechanismBody').innerHTML = '<div class="vscode"><div class="vscode-activity">files<br>search<br>run</div><div class="vscode-files">EXPLORER<br>codelaunch-site<br> index.html<br> style.css<br> script.js</div><div class="vscode-code">index.html<br><br>&lt;h1&gt;My Portfolio&lt;/h1&gt;<br>&lt;p&gt;Edit, save, reload&lt;/p&gt;</div></div><div class="status ok"><strong>Notice:</strong> Explorer selects files; editor changes code; terminal runs commands.</div>';
        return;
      }
      if (mode === 'folders' || mode === 'terminal-basics' || mode === 'terminal-command' || mode === 'file-purpose') {
        $('mechanismTitle').textContent = mode === 'folders' ? 'Project file tree' : 'Terminal state transition'; $('mechanismKind').textContent = 'FILESYSTEM';
        $('mechanismBody').innerHTML = '<div class="diagram"><div class="diagram-row"><span class="diagram-node current">prompt path</span><span class="diagram-arrow">→</span><span class="diagram-node">command</span><span class="diagram-arrow">→</span><span class="diagram-node ok">file state</span></div></div><div class="tree"><div class="tree-row root">codelaunch-site/</div><div class="tree-row" style="padding-left:25px">index.html</div><div class="tree-row" style="padding-left:25px">style.css</div><div class="tree-row" style="padding-left:25px">script.js</div></div><div class="status ok"><strong>Evidence:</strong> the prompt and file list show where the command acted.</div>';
        return;
      }
      if (mode === 'knowledge') {
        $('mechanismTitle').textContent = 'Prediction checkpoint'; $('mechanismKind').textContent = 'PAUSE';
        $('mechanismBody').innerHTML = '<div class="question-card"><strong>Before revealing the answer</strong><p>Which command creates a new folder?</p><div class="board-grid"><div class="board-card">mkdir</div><div class="board-card">cd</div><div class="board-card">touch</div><div class="board-card">pwd</div></div>' + (state.revealed ? '<div class="answer">Answer: mkdir creates a directory.</div>' : '<div class="answer">Answer hidden until you choose Reveal answer.</div>') + '</div>';
        return;
      }
      if (mode === 'practice' || mode === 'task') {
        $('mechanismTitle').textContent = mode === 'task' ? 'Independent task board' : 'Guided practice board'; $('mechanismKind').textContent = 'LEARNER ACTION';
        $('mechanismBody').innerHTML = '<div class="task-card"><strong>' + (mode === 'task' ? 'Your task' : 'Do this with me') + '</strong><ul><li>Make one bounded change.</li><li>Save or run it.</li><li>Predict the visible result.</li><li>Use evidence to explain whether it worked.</li></ul></div><div class="status ask"><strong>Do not copy the solution first.</strong> Attempt the change, then reveal the acceptance evidence.</div>';
        return;
      }
      if (mode === 'selectors' || mode === 'properties') {
        $('mechanismTitle').textContent = 'Selector → declaration → element'; $('mechanismKind').textContent = 'CSS MAPPING';
        $('mechanismBody').innerHTML = '<div class="diagram"><div class="diagram-row"><span class="diagram-node primary">p.urgent</span><span class="diagram-arrow">→</span><span class="diagram-node">color: teal</span><span class="diagram-arrow">→</span><span class="diagram-node ok">urgent paragraph</span></div></div><div class="swatches"><div class="swatch navy">ordinary</div><div class="swatch teal">urgent</div></div><div class="status ok"><strong>Notice:</strong> the selector chooses the target; the declaration chooses the change.</div>';
        return;
      }
      if (mode === 'inheritance') {
        $('mechanismTitle').textContent = 'Parent value flowing to child'; $('mechanismKind').textContent = 'INHERITANCE';
        $('mechanismBody').innerHTML = '<div class="diagram"><div class="diagram-row"><span class="diagram-node primary">main · navy</span><span class="diagram-arrow">↓</span><span class="diagram-node">p · no color rule</span><span class="diagram-arrow">↓</span><span class="diagram-node ok">computed: navy</span></div></div><div class="status ok"><strong>Boundary:</strong> text color can inherit; margin does not normally pass to children.</div>';
        return;
      }
      if (mode === 'cascade') {
        $('mechanismTitle').textContent = 'Competing declarations'; $('mechanismKind').textContent = 'DEVTOOLS / CASCADE';
        $('mechanismBody').innerHTML = '<div class="devtools-card"><div class="devtools-tabs"><span class="active">Styles</span><span>Computed</span></div><div class="devtools-line crossed">p { color: purple; }</div><div class="devtools-line winner">p.urgent { color: teal; } ← winner</div><div class="devtools-line">specificity + matching target</div></div>';
        return;
      }
      if (mode === 'spacing') {
        $('mechanismTitle').textContent = 'Box model / responsive width'; $('mechanismKind').textContent = 'LAYOUT';
        $('mechanismBody').innerHTML = '<div class="box-model"><div class="border-box">margin / border<div class="content-box">padding<br>content column</div></div></div><div class="status ok"><strong>Resize test:</strong> max-width limits the column; padding creates space inside it.</div>';
        return;
      }
      if (mode === 'debug' && beat.lesson === 'L004') {
        $('mechanismTitle').textContent = 'DevTools · inspect then repair'; $('mechanismKind').textContent = 'CSS ERROR';
        $('mechanismBody').innerHTML = '<div class="devtools-card"><div class="devtools-tabs"><span>Elements</span><span class="active">Styles</span><span>Computed</span></div><div class="devtools-line crossed">p.urgnt { color: teal; }</div><div class="devtools-line winner">class in HTML: urgent</div><div class="devtools-line">' + (state.revealed ? 'repair: p.urgent { color: teal; }' : 'hypothesis: selector spelling mismatch') + '</div></div>';
        return;
      }
      if (mode === 'script-loading') {
        $('mechanismTitle').textContent = 'Script request and execution'; $('mechanismKind').textContent = 'NETWORK';
        $('mechanismBody').innerHTML = '<div class="diagram"><div class="diagram-row"><span class="diagram-node primary">index.html</span><span class="diagram-arrow">→</span><span class="diagram-node">GET script.js</span><span class="diagram-arrow">→</span><span class="diagram-node ok">JavaScript runs</span></div></div><div class="status ok"><strong>Defer:</strong> read the document first, then run the loaded script.</div>';
        return;
      }
      if (mode === 'console') {
        $('mechanismTitle').textContent = 'Console message path'; $('mechanismKind').textContent = 'OUTPUT';
        $('mechanismBody').innerHTML = '<div class="diagram"><div class="diagram-row"><span class="diagram-node primary">console.log()</span><span class="diagram-arrow">→</span><span class="diagram-node ok">Console message</span></div></div><div class="status ok"><strong>Important:</strong> Console output proves execution but does not insert text into the page.</div>';
        return;
      }
      if (mode === 'devtools') {
        $('mechanismTitle').textContent = 'DevTools evidence panels'; $('mechanismKind').textContent = 'INSPECT';
        $('mechanismBody').innerHTML = '<div class="devtools-card"><div class="devtools-tabs"><span>Elements</span><span class="active">Network</span><span>Console</span></div><div class="devtools-line">GET /script.js · 200 OK</div><div class="devtools-line winner">Console: CodeLaunch is running</div><div class="devtools-line">same fix, different evidence</div></div>';
        return;
      }
      if (mode === 'statements') {
        $('mechanismTitle').textContent = 'Expression trace'; $('mechanismKind').textContent = 'RUNTIME VALUE';
        $('mechanismBody').innerHTML = '<div class="diagram"><div class="diagram-row"><span class="diagram-node">3 + 4</span><span class="diagram-arrow">→</span><span class="diagram-node primary">total = 7</span><span class="diagram-arrow">→</span><span class="diagram-node ok">console: 7</span></div></div><div class="status ok"><strong>Order:</strong> evaluate the right side, store the value, then log the name.</div>';
        return;
      }
      if (mode === 'debugging') {
        $('mechanismTitle').textContent = 'Debugging cycle'; $('mechanismKind').textContent = 'OBSERVE → HYPOTHESISE → TEST';
        $('mechanismBody').innerHTML = '<div class="diagram"><div class="diagram-row"><span class="diagram-node bad">ReferenceError</span><span class="diagram-arrow">→</span><span class="diagram-node warn">compare names</span><span class="diagram-arrow">→</span><span class="diagram-node ok">same test passes</span></div></div><div class="status ' + (wrong ? 'bad' : 'ok') + '"><strong>One-change rule:</strong> ' + (wrong ? 'show the failure before correcting totl to total.' : 'run the original input again after the repair.') + '</div>';
        return;
      }
      if (beat.lesson === 'L001') {
        const command = /mkdir/.test(s) ? 'mkdir' : /touch|create.*file/.test(s) ? 'touch' : /pwd|working directory/.test(s) ? 'pwd' : /ls|list.*file/.test(s) ? 'ls' : /cd |change into/.test(s) ? 'cd' : 'browser ↔ server';
        const nodes = command === 'browser ↔ server' ? ['browser', 'request', 'server', 'response'] : ['terminal', command, wrong ? 'error' : 'project state'];
        $('mechanismTitle').textContent = wrong ? 'Terminal · failed command' : 'Command / system state'; $('mechanismKind').textContent = 'TERMINAL FLOW';
        $('mechanismBody').innerHTML = '<div class="flow">' + nodes.map((node, i) => (i ? '<span class="arrow" style="animation-delay:' + (i * .18) + 's">→</span>' : '') + '<span class="flow-node ' + (i === nodes.length - 1 ? (wrong ? 'bad' : 'ok') : i === 0 ? 'current' : '') + '" style="animation-delay:' + (i * .18) + 's">' + esc(node) + '</span>').join('') + '</div><div class="status ' + (wrong ? 'bad' : 'ok') + '"><strong>' + (wrong ? 'Evidence:' : 'Mechanism:') + '</strong> ' + esc(wrong ? 'The command target does not exist.' : 'The command changes or confirms the project state.') + '</div><div class="tree"><div class="tree-row root">📁 codelaunch-site</div><div class="tree-row" style="padding-left:25px">📄 index.html</div><div class="tree-row" style="padding-left:25px">📄 style.css</div><div class="tree-row" style="padding-left:25px">📄 script.js</div></div>';
        return;
      }
      if (beat.lesson === 'L004') {
        const nodes = /inherit/.test(s) ? ['main: navy', 'child paragraph', 'inherited color'] : /cascade|winning|computed|devtools/.test(s) ? ['matching rules', 'specificity', 'source order', 'computed winner'] : ['selector', 'property:value', 'matched element', 'styled result'];
        $('mechanismTitle').textContent = wrong ? 'DevTools · no matching rule' : 'CSS cascade / computed result'; $('mechanismKind').textContent = 'STYLE FLOW';
        $('mechanismBody').innerHTML = '<div class="flow">' + nodes.map((node, i) => (i ? '<span class="arrow" style="animation-delay:' + (i * .18) + 's">→</span>' : '') + '<span class="flow-node ' + (i === nodes.length - 1 ? (wrong ? 'bad' : 'ok') : i === 0 ? 'current' : '') + '" style="animation-delay:' + (i * .18) + 's">' + esc(node) + '</span>').join('') + '</div><div class="status ' + (wrong ? 'bad' : 'ok') + '"><strong>' + (wrong ? 'Evidence:' : 'Computed:') + '</strong> ' + esc(wrong ? 'The selector or stylesheet address matches nothing.' : 'The browser matched the rule and resolved the final style.') + '</div><div class="tree"><div class="tree-row root">Styles</div><div class="tree-row active" style="padding-left:25px">color: ' + (state.revealed ? 'purple' : 'teal') + ';</div><div class="tree-row" style="padding-left:25px">margin / spacing</div></div>';
        return;
      }
      const nodes = /network|request|script.*load|file.*path/.test(s) ? ['index.html', 'GET script.js', wrong ? '404 / failed' : '200 OK'] : /referenceerror|name|statement|operand|addition/.test(s) ? ['source line', 'JavaScript runtime', wrong ? 'ReferenceError' : 'value: 7'] : ['HTML', 'script.js', 'Console'];
      $('mechanismTitle').textContent = wrong ? 'DevTools · error evidence' : 'JavaScript execution flow'; $('mechanismKind').textContent = 'RUNTIME / DEVTOOLS';
      $('mechanismBody').innerHTML = '<div class="flow">' + nodes.map((node, i) => (i ? '<span class="arrow" style="animation-delay:' + (i * .18) + 's">→</span>' : '') + '<span class="flow-node ' + (i === nodes.length - 1 ? (wrong ? 'bad' : 'ok') : i === 0 ? 'current' : '') + '" style="animation-delay:' + (i * .18) + 's">' + esc(node) + '</span>').join('') + '</div><div class="status ' + (wrong ? 'bad' : 'ok') + '"><strong>' + (wrong ? 'Evidence:' : 'Runtime:') + '</strong> ' + esc(wrong ? 'The browser cannot execute a file or name that does not match.' : 'The loaded script runs and leaves evidence in DevTools.') + '</div><div class="tree"><div class="tree-row root">DevTools</div><div class="tree-row" style="padding-left:25px">Network · ' + (wrong ? '404' : '200') + '</div><div class="tree-row" style="padding-left:25px">Console · ' + (wrong ? 'ReferenceError' : '7 / message') + '</div></div>';
    }
'''


PAGE = r'''    function pageFor(beat) {
      const wrong = !state.revealed && beat.mode === 'failure', s = beat.sentence.toLowerCase(), mode = beat.sceneMode;
      if (mode === 'intro' || mode === 'recap') return { url: '/lesson-roadmap', tab: 'Lesson board · route', html: '<main><h1>' + esc(beat.title) + '</h1><div class="note ok">Concept → demonstration → guided practice → debugging → independent task</div><p>Each scene keeps the narration, source, mechanism, result and evidence together.</p></main>' };
      if (mode === 'browser-server') return { url: '/index.html', tab: 'Browser · response received', html: '<main><h1>My Portfolio</h1><p>HTML response received from the server.</p><div class="note ok">The browser parsed the response and rendered this page.</div></main>' };
      if (mode === 'vscode') return { url: 'vscode://codelaunch-site', tab: 'VS Code · index.html', html: '<main><h1>VS Code workbench</h1><p>Explorer: index.html · style.css · script.js</p><div class="note ok">The file is selected in the editor and ready to change.</div></main>' };
      if (mode === 'folders' || mode === 'terminal-basics' || mode === 'terminal-command' || mode === 'file-purpose') return { url: 'file:///codelaunch-site/index.html', tab: 'Local project · browser', html: '<main><h1>My Portfolio</h1><p>Project files are ready.</p><div class="note ok">The terminal state and browser page refer to the same project folder.</div></main>' };
      if (mode === 'knowledge') return { url: '/knowledge-check', tab: 'Lesson checkpoint', html: '<main><h1>Pause and predict</h1><p>Which command creates a new folder?</p><div class="note ' + (state.revealed ? 'ok' : '') + '">' + (state.revealed ? 'mkdir creates a directory.' : 'Answer hidden. Choose Reveal answer after your prediction.') + '</div></main>' };
      if (mode === 'practice' || mode === 'task') return { url: '/learner-task', tab: 'Learner workspace', html: '<main><h1>' + (mode === 'task' ? 'Independent task' : 'Guided practice') + '</h1><p>Attempt the change in your own project.</p><div class="note ' + (state.revealed ? 'ok' : '') + '">' + (state.revealed ? 'Acceptance evidence: save, run, observe, explain.' : 'Starter state shown. Solution remains hidden.') + '</div></main>' };
      if (mode === 'debug') return { url: '/devtools', tab: 'DevTools · inspect evidence', html: '<main><h1>' + (wrong ? 'Failure reproduced' : 'Repair verified') + '</h1><p class="note ' + (wrong ? 'bad' : 'ok') + '">' + (wrong ? 'The requested command or selector does not match the project.' : 'The one-change repair now produces the expected evidence.') + '</p></main>' };
      if (mode === 'selectors' || mode === 'properties') return { url: '/index.html', tab: 'CSS practice · selector result', html: '<main><h1>Notices</h1><p class="ordinary">Ordinary notice</p><p class="urgent">Urgent notice</p><div class="note ok">p selects paragraphs; .urgent selects the urgent class.</div></main>', css: 'body{font-family:Arial;padding:24px;color:#17283a}.ordinary{color:navy}.urgent{color:teal;font-weight:700}.note{padding:10px;background:#edf9f0;border-left:3px solid #2b9b5f}' };
      if (mode === 'inheritance') return { url: '/index.html', tab: 'CSS practice · inherited value', html: '<main><h1>Inheritance</h1><section class="parent"><p>Paragraph inherits navy from main.</p><p class="urgent">Urgent overrides inherited color.</p></section></main>', css: 'body{font-family:Arial;padding:24px;color:#17283a}.parent{color:navy}.urgent{color:teal;font-weight:700}' };
      if (mode === 'cascade') return { url: '/index.html', tab: 'DevTools · computed style', html: '<main><h1>Cascade winner</h1><p class="urgent">Computed color: teal</p><div class="note ok">The more specific class selector wins.</div></main>', css: 'body{font-family:Arial;padding:24px;color:#17283a}.urgent{color:teal;font-weight:700}.note{padding:10px;background:#edf9f0}' };
      if (mode === 'spacing') return { url: '/index.html', tab: 'CSS practice · responsive layout', html: '<main><h1>Spacing and typography</h1><p>Resize the viewport: max-width, margin, padding and line-height shape the reading column.</p><nav><a>Home</a><a>About</a></nav></main>', css: 'body{font-family:Arial;max-width:900px;margin:0 auto;padding:24px;color:#17283a}main{line-height:1.6}nav a{display:inline-block;margin-right:16px;color:#146cae}' };
      if (mode === 'script-loading') return { url: '/index.html', tab: 'JavaScript · loaded script', html: '<main><h1>Script loaded</h1><p>The page can look unchanged while the script runs.</p><div class="console"><b>Network</b><pre>GET /script.js · 200 OK</pre></div></main>' };
      if (mode === 'console') return { url: '/index.html', tab: 'JavaScript · Console', html: '<main><h1>Console output</h1><p>The message appears in DevTools, not inside the page.</p><div class="console"><b>Console</b><pre>&gt; CodeLaunch is running\n&gt; 7</pre></div></main>' };
      if (mode === 'devtools') return { url: '/index.html', tab: 'DevTools · Network + Console', html: '<main><h1>DevTools evidence</h1><div class="console"><b>Network</b><pre>script.js · 200 OK</pre><b>Console</b><pre>CodeLaunch is running</pre></div></main>' };
      if (mode === 'statements') return { url: '/index.html', tab: 'JavaScript · expression result', html: '<main><h1>Simple statements</h1><p>const total = 3 + 4;</p><div class="console"><b>Console</b><pre>&gt; 7</pre></div></main>' };
      if (mode === 'debugging') return { url: '/index.html', tab: 'DevTools · debugging cycle', html: '<main><h1>Debugging cycle</h1><div class="console"><b>Console</b><pre>' + (wrong ? 'ReferenceError: totl is not defined' : '&gt; 7') + '</pre></div><div class="note ' + (wrong ? 'bad' : 'ok') + '">' + (wrong ? 'Observe → hypothesise → change one thing → test again.' : 'The same test now passes after the name was corrected.') + '</div></main>' };
      if (beat.lesson === 'L001') return { url: 'file:///codelaunch-site/index.html', tab: 'Local project · browser', html: '<main><h1>My Portfolio</h1><p>Project files are ready.</p><div class="note ' + (wrong ? 'bad' : 'ok') + '">' + (wrong ? 'Terminal command failed: path not found.' : 'Browser can open index.html from the project folder.') + '</div></main>' };
      if (beat.lesson === 'L004') { const styled = !wrong; return { url: '/index.html', tab: 'CSS practice · local page', html: '<main><h1>Week One Notices</h1><p class="ordinary">Ordinary notice</p><p class="urgent">Urgent notice</p><div class="note ' + (styled ? 'ok' : 'bad') + '">' + (styled ? 'Computed result: urgent is teal; layout rules are applied.' : 'Stylesheet or selector did not match the expected element.') + '</div></main>', css: styled ? 'body{max-width:900px;margin:0 auto;padding:24px;font-family:Arial;color:#17283a}main{line-height:1.6}.ordinary{color:navy}.urgent{color:teal;font-weight:700}.note{padding:10px;border-left:3px solid #2b9b5f;background:#edf9f0}.note.bad{border-color:#c33b45;background:#fff0f1}' : 'body{font-family:Arial}main{padding:24px}' }; }
      const consoleText = wrong ? 'ReferenceError: totl is not defined' : /console|message/.test(s) ? 'CodeLaunch is running' : '7';
      return { url: '/index.html', tab: 'JavaScript practice · local page', html: '<main><h1>JavaScript practice</h1><p>The page itself can look unchanged while the script runs.</p><div class="console"><b>Console</b><pre>&gt; ' + consoleText + '</pre></div><div class="note ' + (wrong ? 'bad' : 'ok') + '">' + (wrong ? 'Inspect the first error and the Network request.' : 'The script loaded and produced observable Console evidence.') + '</div></main>' };
    }
'''


RESULT = r'''    function renderResult(beat) {
      const page = pageFor(beat); $('resultKind').textContent = beat.mode === 'failure' && !state.revealed ? 'ERROR FIRST' : 'VISIBLE RESULT';
      $('resultBody').innerHTML = '<div class="browser"><div class="browser-bar"><span class="dot"></span><span class="dot"></span><span class="dot"></span><span class="url">' + esc(page.url) + '</span></div><div class="browser-tab">◉ ' + esc(page.tab) + '</div><iframe class="browser-frame" sandbox="allow-same-origin" title="Simulated browser result"></iframe></div>';
      const frame = $('resultBody').querySelector('iframe'); frame.srcdoc = '<!doctype html><html><head><style>body{font:15px system-ui;margin:0;padding:24px;color:#17283a}h1{font-size:28px;margin:0 0 18px}p{line-height:1.5}.note{padding:10px;border-left:3px solid #2b9b5f;background:#edf9f0}.note.bad{border-color:#c33b45;background:#fff0f1}.console{margin-top:16px;border-radius:7px;padding:12px;background:#101f31;color:#d5f5ee;font:12px monospace}.console pre{margin:9px 0 0;color:#9fe9aa}</style>' + (page.css || '') + '</style></head><body>' + page.html + '</body></html>';
    }
'''


FOCUS = r'''    function focusPanels(beat) {
      [$('sourcePanel'), $('mechanismPanel'), $('resultPanel')].forEach(panel => panel.classList.remove('focus'));
      $('sourcePanel').classList.add('focus');
      $('mechanismPanel').classList.add('focus');
      $('resultPanel').classList.add('focus');
    }
'''

SOURCE_RENDER = r'''    function renderSource(beat) {
      const lines = codeFor(beat), file = beat.lesson === 'L001' ? (['terminal-command','terminal-basics','folders','knowledge','practice','debug'].includes(beat.sceneMode) ? 'PowerShell' : 'index.html') : beat.lesson === 'L004' ? 'style.css' : 'script.js';
      const files = beat.lesson === 'L001' ? ['index.html','style.css','script.js'] : beat.lesson === 'L004' ? ['index.html','style.css','README.md'] : ['index.html','style.css','script.js'];
      const terminal = beat.lesson === 'L001' ? lines.slice(-3).join('\n') : beat.lesson === 'L004' ? 'PS C:\\CodeLaunch\\codelaunch-site> save\nStylesheet saved · reload browser to verify' : 'PS C:\\CodeLaunch\\codelaunch-site> save\nscript.js saved · reload browser to verify';
      $('sourceKind').textContent = beat.lesson === 'L001' ? 'TERMINAL + EDITOR' : beat.lesson === 'L004' ? 'CSS EDITOR' : 'JAVASCRIPT EDITOR';
      $('sourcePanel').querySelector('.panel-head span').textContent = beat.lesson === 'L001' ? 'Visual Studio Code · integrated terminal' : 'Visual Studio Code · ' + file;
      $('sourceBody').innerHTML = '<div class="ide-window"><div class="ide-titlebar"><span class="vscode-logo">▣</span><span>' + esc(file) + ' — codelaunch-site</span><span class="window-buttons">— □ ×</span></div><div class="ide-main"><div class="ide-activity"><span class="active">▤</span><span>⌕</span><span>⑂</span><span>▶</span></div><aside class="ide-explorer"><div class="ide-explorer-title">EXPLORER</div><div class="ide-folder">▾ CODELAUNCH-SITE</div>' + files.map(name => '<div class="ide-file ' + (name === file ? 'active' : '') + '">' + (name === file ? '● ' : '○ ') + esc(name) + '</div>').join('') + '</aside><div class="ide-editor"><div class="ide-tabs"><span class="ide-tab active">' + esc(file) + ' ×</span><span class="ide-tab">README.md</span></div><div class="ide-code"><div class="editor">' + lines.map((text, i) => '<div class="code-line ' + (activeLine(text, beat) ? 'active' : '') + '" data-line="' + i + '"><span class="line-no">' + (i + 1) + '</span><span class="code-text">' + codeMarkup(text) + '</span></div>').join('') + '</div></div></div></div><div class="ide-terminal"><div class="ide-terminal-tabs"><span class="active">TERMINAL</span><span>PROBLEMS</span><span>OUTPUT</span><span>DEBUG CONSOLE</span></div><pre class="ide-terminal-output">' + esc(terminal) + '</pre></div><div class="ide-status"><span>main*</span><span>UTF-8</span><span>Spaces: 2</span><span>Ln 2, Col 1</span></div></div>';
      $('sourceBody').querySelectorAll('.code-line').forEach((line, i) => setTimeout(() => line.classList.add('show'), 90 * i));
    }
'''

RESULT_RENDER = r'''    function renderResult(beat) {
      const page = pageFor(beat), wrong = !state.revealed && beat.mode === 'failure';
      $('resultKind').textContent = beat.lesson === 'L004' ? 'CHROME + STYLES' : beat.lesson === 'L005' ? 'CHROME + DEVTOOLS' : 'CHROME PREVIEW';
      let dock = '';
      if (beat.lesson === 'L004') dock = '<div class="devtools-dock"><div class="tabs"><span>Elements</span><span class="active">Styles</span><span>Computed</span></div><div class="row ' + (wrong ? 'bad' : 'ok') + '">' + (wrong ? 'p.urgnt { color: teal; } · selector did not match' : '.urgent { color: teal; } · applied') + '</div><div class="row">Computed → color: ' + (state.revealed ? 'purple' : 'teal') + ' · box model visible</div></div>';
      else if (beat.lesson === 'L005') dock = '<div class="devtools-dock"><div class="tabs"><span>Elements</span><span class="active">Console</span><span>Network</span></div><div class="row ' + (wrong ? 'bad' : 'ok') + '">' + (wrong ? 'ReferenceError: totl is not defined' : 'CodeLaunch is running · 7') + '</div><div class="row">GET /' + (wrong ? 'scripts.js · 404' : 'script.js · 200 OK') + '</div></div>';
      else dock = '<div class="devtools-dock"><div class="tabs"><span class="active">Application</span><span>Network</span><span>Console</span></div><div class="row ok">Local project · index.html ready</div><div class="row">Browser result is linked to the VS Code project state</div></div>';
      $('resultPanel').querySelector('.panel-head span').textContent = 'Google Chrome · local preview';
      $('resultBody').innerHTML = '<div class="browser"><div class="browser-bar"><span class="dot"></span><span class="dot"></span><span class="dot"></span><span class="chrome-label">Chrome</span><span class="url">' + esc(page.url) + '</span></div><div class="browser-tab">◉ ' + esc(page.tab) + '</div><iframe class="browser-frame" sandbox="allow-same-origin" title="Simulated browser result"></iframe></div>' + dock;
      const frame = $('resultBody').querySelector('iframe'); frame.srcdoc = '<!doctype html><html><head><style>body{font:15px system-ui;margin:0;padding:24px;color:#17283a}h1{font-size:28px;margin:0 0 18px}p{line-height:1.5}.note{padding:10px;border-left:3px solid #2b9b5f;background:#edf9f0}.note.bad{border-color:#c33b45;background:#fff0f1}.console{margin-top:16px;border-radius:7px;padding:12px;background:#101f31;color:#d5f5ee;font:12px monospace}.console pre{margin:9px 0 0;color:#9fe9aa}</style>' + (page.css || '') + '</style></head><body>' + page.html + '</body></html>';
    }
'''

EXTRA_STYLE = r'''
    .scene-board { display: grid; gap: 10px; }
    .scene-board h3 { margin: 0; color: var(--teal); font-size: 16px; }
    .scene-board p { margin: 0; color: #c4d5e3; font-size: 12px; line-height: 1.45; }
    .board-grid { display: grid; grid-template-columns: repeat(2, minmax(0, 1fr)); gap: 7px; }
    .board-card, .question-card, .task-card, .devtools-card { padding: 11px; border: 1px solid #345672; border-radius: 7px; background: #162f49; color: #cfe1ee; font-size: 12px; line-height: 1.45; }
    .board-card strong, .question-card strong, .task-card strong { display: block; margin-bottom: 4px; color: var(--amber); }
    .diagram { display: grid; gap: 8px; }
    .diagram-row { display: flex; align-items: center; justify-content: center; gap: 8px; flex-wrap: wrap; }
    .diagram-node { padding: 12px 10px; border-radius: 8px; background: #1b3d5b; border: 1px solid #4c7899; color: #dff8f2; font: 12px "SFMono-Regular", Consolas, monospace; }
    .diagram-node.primary { border-color: var(--teal); color: var(--teal); }.diagram-node.warn { border-color: var(--amber); color: var(--amber); }.diagram-node.bad { border-color: var(--red); color: var(--red); }
    .diagram-arrow { color: var(--teal); font-size: 18px; }
    .vscode { display: grid; grid-template-columns: 28px 100px 1fr; min-height: 240px; border: 1px solid #345672; border-radius: 7px; overflow: hidden; background: #111d2b; font: 10px "SFMono-Regular", Consolas, monospace; }
    .vscode-activity { padding-top: 10px; background: #0a1522; text-align: center; color: var(--teal); line-height: 2.5; }.vscode-files { padding: 10px 7px; background: #14283d; color: #b9ccda; line-height: 2; }.vscode-code { padding: 10px; color: #c8f0ec; white-space: pre-wrap; line-height: 1.65; }
    .terminal-large { padding: 12px; border-radius: 7px; background: #06101b; color: #bdf4db; font: 12px/1.7 "SFMono-Regular", Consolas, monospace; white-space: pre-wrap; }
    .terminal-large .command { color: #f8d68a; }.terminal-large .output { color: #9ec3d8; }
    .question-card { border-color: var(--amber); background: rgba(255,209,122,.09); }.question-card .answer { margin-top: 9px; padding-top: 8px; border-top: 1px solid #745e32; color: var(--green); }
    .task-card { border-color: var(--violet); background: rgba(198,165,255,.08); }.task-card li { margin: 5px 0; }
    .css-rule { padding: 10px; border-radius: 7px; background: #07131f; font: 12px/1.6 "SFMono-Regular", Consolas, monospace; color: #d5f4ed; }.css-rule .selector { color: #8bd6ff; }.css-rule .property { color: #ffd477; }.css-rule .value { color: #a9eba7; }
    .swatches { display: flex; gap: 8px; align-items: center; margin-top: 10px; }.swatch { flex: 1; min-height: 45px; display: grid; place-items: center; border-radius: 6px; color: white; font-size: 11px; }.swatch.navy { background: navy; }.swatch.teal { background: teal; }.swatch.purple { background: purple; }
    .box-model { display: grid; place-items: center; min-height: 220px; padding: 15px; background: #6d4b28; border: 1px solid #d1a05b; color: #ffe1a0; text-align: center; }.box-model .border-box { padding: 22px; background: #405f42; border: 1px solid #9dd69d; }.box-model .content-box { padding: 20px; background: #325c80; color: white; }
    .devtools-card { background: #0b1725; font-family: "SFMono-Regular", Consolas, monospace; }.devtools-tabs { display: flex; gap: 5px; margin-bottom: 9px; }.devtools-tabs span { padding: 5px 7px; border-radius: 4px; background: #19334d; color: #a8c1d2; }.devtools-tabs span.active { background: var(--teal); color: #07131f; }.devtools-line { padding: 5px 0; border-bottom: 1px solid #20384e; }.devtools-line.crossed { color: var(--red); text-decoration: line-through; }.devtools-line.winner { color: var(--green); }
    .summary-grid { display: grid; grid-template-columns: repeat(2, 1fr); gap: 7px; }.summary-grid div { padding: 9px; border-radius: 6px; background: #18354f; color: #c6d9e7; font-size: 11px; }.summary-grid b { display: block; color: var(--teal); margin-bottom: 3px; }
'''

REALISTIC_STYLE = r'''
    /* Real desktop composition: VS Code left, Chrome right, live mechanism bridge below. */
    .stage { grid-template-columns: minmax(0, 1.25fr) minmax(360px, .75fr); grid-template-rows: minmax(0, 1fr) 116px; gap: 8px; padding: 8px 12px; }
    #sourcePanel { grid-column: 1; grid-row: 1; }.stage #resultPanel { grid-column: 2; grid-row: 1; }.stage #mechanismPanel { grid-column: 1 / -1; grid-row: 2; }
    .stage > .panel { border-radius: 6px; border-color: #314a62; box-shadow: 0 10px 24px rgba(0,0,0,.25); }
    .stage > .panel > .panel-head { height: 31px; min-height: 31px; padding: 7px 10px; border-radius: 0; background: #182a3d; font: 11px "Segoe UI", sans-serif; }
    .stage > .panel > .panel-head small { font-size: 9px; color: #9bb1c2; }
    .stage > .panel > .panel-body { padding: 0; }
    #mechanismPanel > .panel-body { padding: 8px 12px; overflow: hidden; }
    #mechanismPanel .flow { margin: 0 0 6px; gap: 5px; }.stage #mechanismPanel .flow-node { padding: 5px 8px; font-size: 10px; }.stage #mechanismPanel .status { display: inline-block; margin: 0; padding: 5px 8px; font-size: 10px; }
    .ide-window { height: 100%; display: grid; grid-template-rows: 28px minmax(0, 1fr) 118px 21px; background: #111e2b; color: #c8d9e5; font-family: "Segoe UI", sans-serif; }
    .ide-titlebar { display: flex; align-items: center; gap: 8px; padding: 0 9px; background: #182a3b; color: #d7e5ee; font-size: 10px; border-bottom: 1px solid #0b1722; }.ide-titlebar .vscode-logo { color: #42a5f5; font-weight: 900; }.ide-titlebar .window-buttons { margin-left: auto; color: #86a0b2; letter-spacing: 6px; }
    .ide-main { min-height: 0; display: grid; grid-template-columns: 30px 145px minmax(0, 1fr); }.ide-activity { display: flex; flex-direction: column; align-items: center; padding-top: 8px; gap: 12px; background: #101b27; color: #89a4b7; font-size: 13px; }.ide-activity .active { color: #e8f4ff; border-left: 2px solid #39a9ff; padding-left: 5px; }
    .ide-explorer { min-width: 0; padding: 8px 7px; overflow: hidden; background: #142435; border-right: 1px solid #203b53; font: 10px/1.8 "Segoe UI", sans-serif; }.ide-explorer-title { color: #9bb2c3; font-size: 9px; letter-spacing: .08em; margin-bottom: 5px; }.ide-folder { color: #d8e8f2; white-space: nowrap; }.ide-file { padding-left: 12px; color: #9eb7c7; white-space: nowrap; }.ide-file.active { color: #fff; background: #205070; border-radius: 2px; }
    .ide-editor { min-width: 0; min-height: 0; display: grid; grid-template-rows: 28px minmax(0, 1fr); background: #0e1a27; }.ide-tabs { display: flex; align-items: end; overflow: hidden; background: #142333; }.ide-tab { padding: 8px 12px 6px; border-right: 1px solid #223d53; color: #90a9bb; font: 10px Consolas, monospace; white-space: nowrap; }.ide-tab.active { color: #fff; background: #0e1a27; border-top: 1px solid #3ea7ed; }.ide-code { min-height: 0; overflow: auto; padding: 8px 0; }.ide-code .editor { min-height: 100%; border-radius: 0; padding: 4px 0; }.ide-code .code-line { font-size: 11px; line-height: 1.55; }
    .ide-terminal { min-height: 0; padding: 0 10px 6px; background: #0b1621; border-top: 1px solid #2b475d; overflow: hidden; }.ide-terminal-tabs { height: 24px; display: flex; align-items: center; gap: 14px; color: #9cb4c4; font-size: 9px; text-transform: uppercase; }.ide-terminal-tabs .active { color: #fff; border-bottom: 1px solid #e6c56d; }.ide-terminal-output { margin: 0; white-space: pre-wrap; color: #b6d2de; font: 10px/1.45 Consolas, monospace; }.ide-terminal-output .prompt { color: #d9bd6c; }.ide-status { display: flex; align-items: center; gap: 13px; padding: 0 9px; background: #1677b5; color: #fff; font: 9px Consolas, monospace; }.ide-status span:last-child { margin-left: auto; }
    .browser { height: 100%; min-height: 0; display: grid; grid-template-rows: 28px 24px minmax(0, 1fr); border: 0; border-radius: 0; background: #f5f7fa; }.browser-bar { padding: 5px 8px; background: #e9edf2; }.browser-tab { padding: 5px 9px; background: #dfe5eb; }.browser-frame { height: 100%; min-height: 0; }.chrome-label { color: #64788a; font-size: 9px; margin-left: 4px; }
    #resultPanel > .panel-body { display: grid; grid-template-rows: minmax(0, 1fr) 86px; overflow: hidden; }
    .devtools-dock { height: 86px; padding: 5px 8px; border-top: 1px solid #b7c4cf; background: #1b2a39; color: #d6e6ef; font: 9px/1.4 Consolas, monospace; }.devtools-dock .tabs { display: flex; gap: 13px; margin-bottom: 5px; color: #99b0c0; }.devtools-dock .tabs .active { color: #fff; border-bottom: 2px solid #55c6ff; }.devtools-dock .row { padding: 2px 0; border-bottom: 1px solid #294256; }.devtools-dock .ok { color: #92e4a8; }.devtools-dock .bad { color: #ff9ca5; }
    @media (max-width: 1000px) { .stage { grid-template-columns: 1fr; grid-template-rows: minmax(370px, 1fr) minmax(320px, 1fr) 116px; overflow: auto; } #sourcePanel, .stage #resultPanel, .stage #mechanismPanel { grid-column: 1; }.stage #resultPanel { grid-row: 2; }.stage #mechanismPanel { grid-row: 3; } }
'''


def main():
    base = load_module()
    html = base.HTML
    html = html.replace('</style>', EXTRA_STYLE + REALISTIC_STYLE + '\n  </style>', 1)
    html = html.replace("CodeLaunch L002–L003 · Full-screen classroom", "CodeLaunch L001 · L004 · L005 · Full-screen classroom")
    html = html.replace("<button class=\"active\" data-lesson=\"L002\">Lesson 2 · Structure</button><button data-lesson=\"L003\">Lesson 3 · Links & Paths</button>", "<button class=\"active\" data-lesson=\"L001\">Lesson 1 · Terminal</button><button data-lesson=\"L004\">Lesson 4 · CSS</button><button data-lesson=\"L005\">Lesson 5 · JavaScript</button>")
    html = html.replace("const state = { lesson: 'L002'", "const state = { lesson: 'L001'")
    html = html.replace("$('sourceKind').textContent = beat.family === 'path' ? 'HTML / FILE PATH' : 'HTML';", "$('sourceKind').textContent = beat.lesson === 'L001' ? 'TERMINAL' : beat.lesson === 'L004' ? 'CSS EDITOR' : 'JAVASCRIPT EDITOR';")
    html = replace_function(html, "codeFor", "activeLine", CODE)
    html = replace_function(html, "activeLine", "renderSource", ACTIVE)
    html = replace_function(html, "renderSource", "renderMechanism", SOURCE_RENDER)
    html = replace_function(html, "renderMechanism", "pageFor", MECHANISM)
    html = replace_function(html, "pageFor", "renderResult", PAGE)
    html = replace_function(html, "renderResult", "focusPanels", RESULT_RENDER)
    html = replace_function(html, "focusPanels", "promptFor", FOCUS)
    data = make_data(base.load_storyboard_module())
    payload = json.dumps(data, ensure_ascii=False, separators=(",", ":"))
    payload = payload.replace("<", "\\u003c").replace(">", "\\u003e")
    OUTPUT.write_text(html.replace("/*DATA*/", payload), encoding="utf-8")
    print(f"Wrote {OUTPUT} ({sum(len(v) for v in data.values())} sentence beats; " + ", ".join(f"{key}={len(value)}" for key, value in data.items()) + ")")


if __name__ == "__main__":
    main()
