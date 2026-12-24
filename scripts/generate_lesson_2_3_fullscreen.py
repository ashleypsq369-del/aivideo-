"""Generate a full-screen, sentence-synchronised HTML classroom for L002/L003."""
from __future__ import annotations

import importlib.util
import json
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
SOURCE = ROOT / "CODELAUNCH_SCENES.md"
OUTPUT = ROOT / "lesson_2_3_fullscreen_classroom.html"


def load_storyboard_module():
    path = ROOT / "scripts" / "generate_teachable_html_storyboard.py"
    spec = importlib.util.spec_from_file_location("teachable_storyboard", path)
    if spec is None or spec.loader is None:
        raise RuntimeError("Could not load the storyboard parser")
    module = importlib.util.module_from_spec(spec)
    spec.loader.exec_module(module)
    return module


def make_beats(module):
    lessons = module.parse_scenes(SOURCE.read_text(encoding="utf-8"))
    wanted = {"L002", "L003"}
    titles = {
        "L002": "HTML Structure, Elements & Nesting",
        "L003": "Links, File Paths, Images & Navigation",
    }
    output = {}
    for lesson in lessons:
        if lesson["id"] not in wanted:
            continue
        beats = []
        for scene in lesson["scenes"]:
            sentences = module.split_sentences(scene["narration"])
            for number, sentence in enumerate(sentences, 1):
                combined = " ".join((titles[lesson["id"]], scene["title"], scene["role"], sentence))
                family = module.family(combined)
                mode = module.classify(sentence, scene["title"], scene["role"])
                spec = module.RENDER[family]
                words = max(1, len(sentence.split()))
                duration = max(3.0, round(words * 0.34 + (3.0 if mode == "prediction" else 1.0), 1))
                cue = scene["cues"][min(number - 1, len(scene["cues"]) - 1)] if scene["cues"] else scene["visual"]
                beats.append({
                    "id": f"{lesson['id'].lower()}-{scene['number']}-{number:02d}",
                    "lesson": lesson["id"],
                    "title": titles[lesson["id"]],
                    "scene": scene["number"],
                    "sceneTitle": scene["title"],
                    "role": scene["role"],
                    "sentence": sentence,
                    "cue": cue,
                    "family": family,
                    "mode": mode,
                    "duration": duration,
                    "frame": spec["frame"],
                    "seed": spec["seed"],
                    "codeGuide": spec["code"],
                    "animateGuide": spec["animate"],
                    "evidence": spec["evidence"],
                    "learner": spec["learner"],
                })
        output[lesson["id"]] = beats
    if set(output) != wanted:
        raise RuntimeError(f"Expected L002 and L003, found {sorted(output)}")
    return output


HTML = r'''<!doctype html>
<html lang="en">
<head>
  <meta charset="utf-8">
  <meta name="viewport" content="width=device-width, initial-scale=1">
  <title>CodeLaunch L002–L003 · Full-screen classroom</title>
  <style>
    :root {
      --bg: #081321; --panel: #101f31; --panel2: #14283e; --line: #28435d;
      --text: #eef7ff; --muted: #9fb4c8; --teal: #68e2d0; --blue: #77b9ff;
      --amber: #ffd17a; --red: #ff8d97; --green: #8ee6a7; --violet: #c6a5ff;
      font-family: Inter, ui-sans-serif, system-ui, -apple-system, "Segoe UI", sans-serif;
    }
    * { box-sizing: border-box; }
    body { margin: 0; min-height: 100vh; overflow: hidden; background: radial-gradient(circle at 50% -20%, #183b5d, var(--bg) 57%); color: var(--text); }
    button, select { font: inherit; }
    button { border: 1px solid var(--line); border-radius: 8px; color: var(--text); background: #18314a; padding: 9px 12px; cursor: pointer; }
    button:hover { border-color: var(--teal); background: #204563; }
    button:disabled { opacity: .42; cursor: not-allowed; }
    .classroom { height: 100vh; display: grid; grid-template-rows: 68px 42px minmax(0, 1fr) 190px; }
    .topbar { display: flex; align-items: center; justify-content: space-between; gap: 18px; padding: 11px 18px; background: rgba(6, 16, 29, .92); border-bottom: 1px solid var(--line); }
    .brand { display: flex; align-items: center; gap: 11px; min-width: 0; }
    .mark { width: 34px; height: 34px; display: grid; place-items: center; border: 2px solid var(--teal); border-radius: 9px; color: var(--teal); font-weight: 900; }
    .brand h1 { margin: 0; font-size: 15px; white-space: nowrap; }
    .brand p { margin: 2px 0 0; color: var(--muted); font-size: 11px; white-space: nowrap; }
    .top-actions, .lesson-switch { display: flex; gap: 6px; align-items: center; flex-wrap: wrap; }
    .lesson-switch button.active { border-color: var(--teal); color: var(--teal); background: #123e4c; }
    .lesson-switch button { font-size: 11px; padding: 7px 9px; }
    .chapterbar { display: flex; align-items: center; gap: 6px; overflow-x: auto; padding: 6px 16px; background: #0d1b2a; border-bottom: 1px solid var(--line); }
    .chapterbar button { white-space: nowrap; padding: 5px 8px; border-radius: 5px; font: 10px "SFMono-Regular", Consolas, monospace; color: var(--muted); }
    .chapterbar button.active { color: #07131f; background: var(--amber); border-color: var(--amber); }
    .stage { min-height: 0; display: grid; grid-template-columns: 1fr 1fr 1fr; gap: 10px; padding: 10px 14px; }
    .panel { min-width: 0; min-height: 0; display: flex; flex-direction: column; overflow: hidden; background: rgba(16, 31, 49, .94); border: 1px solid var(--line); border-radius: 10px; box-shadow: 0 18px 45px rgba(0,0,0,.18); }
    .panel.focus { border-color: var(--teal); box-shadow: 0 0 0 2px rgba(104,226,208,.15), 0 18px 45px rgba(0,0,0,.18); animation: focus .8s ease both; }
    .panel-head { display: flex; justify-content: space-between; align-items: center; gap: 8px; padding: 10px 12px; background: #162b42; border-bottom: 1px solid var(--line); font-weight: 800; font-size: 12px; }
    .panel-head small { color: var(--muted); font: 10px "SFMono-Regular", Consolas, monospace; text-transform: uppercase; }
    .panel-body { min-height: 0; overflow: auto; padding: 12px; }
    .editor { min-height: 100%; padding: 8px 0; border-radius: 7px; background: #07121e; color: #d9f6f2; font: 12px/1.75 "SFMono-Regular", Consolas, monospace; }
    .code-line { display: grid; grid-template-columns: 34px 1fr; min-width: max-content; opacity: 0; transform: translateX(-7px); transition: opacity .18s ease, transform .18s ease, background .18s ease; padding: 2px 10px; }
    .code-line.show { opacity: 1; transform: translateX(0); }
    .code-line.active { background: rgba(104,226,208,.18); box-shadow: inset 3px 0 var(--teal); }
    .line-no { color: #58738b; text-align: right; padding-right: 10px; user-select: none; }
    .code-text { white-space: pre; }
    .code-text .tag { color: #8bd6ff; }.code-text .attr { color: #ffd477; }.code-text .str { color: #a9eba7; }.code-text .comment { color: #6f8d9e; }
    .tree { font: 12px/1.85 "SFMono-Regular", Consolas, monospace; }
    .tree-row { padding: 3px 8px; border-radius: 5px; color: #bdd0df; white-space: nowrap; transition: background .35s ease, transform .35s ease; }
    .tree-row.active { color: #06151b; background: var(--teal); transform: translateX(5px); }
    .tree-row.wrong { color: #ffd9dc; background: rgba(255,141,151,.2); box-shadow: inset 3px 0 var(--red); }
    .tree-row .kind { color: var(--blue); }.tree-row .text { color: #f4cd80; }.tree-row .root { color: var(--violet); }
    .flow { display: flex; flex-wrap: wrap; align-items: center; gap: 7px; margin: 5px 0 16px; }
    .flow-node { padding: 9px 8px; border-radius: 7px; background: #1e3b56; border: 1px solid #3a6080; font: 11px "SFMono-Regular", Consolas, monospace; opacity: 0; animation: flowIn .55s ease forwards; }
    .flow-node.current { border-color: var(--amber); color: var(--amber); }.flow-node.ok { border-color: var(--green); color: var(--green); }.flow-node.bad { border-color: var(--red); color: var(--red); }
    .arrow { color: var(--teal); font-weight: 900; opacity: 0; animation: flowIn .55s ease forwards; }
    .status, .evidence-card { margin-top: 11px; padding: 10px; border-radius: 7px; border-left: 3px solid var(--blue); background: rgba(119,185,255,.11); color: #c8d9e8; font-size: 12px; line-height: 1.45; }
    .status.ok { border-left-color: var(--green); background: rgba(142,230,167,.11); }.status.bad { border-left-color: var(--red); background: rgba(255,141,151,.11); }.status.ask { border-left-color: var(--amber); background: rgba(255,209,122,.11); }
    .browser { overflow: hidden; min-height: 100%; border: 1px solid #38526b; border-radius: 8px; background: #eef5fb; color: #17283a; }
    .browser-bar { display: flex; gap: 5px; align-items: center; padding: 7px 8px; background: #dce7ef; border-bottom: 1px solid #c5d3de; font-size: 10px; }
    .dot { width: 7px; height: 7px; border-radius: 50%; background: #df7f85; }.dot:nth-child(2) { background: #d5ae5f; }.dot:nth-child(3) { background: #62ad79; }
    .url { flex: 1; overflow: hidden; padding: 4px 7px; border-radius: 4px; background: white; color: #5a7081; white-space: nowrap; text-overflow: ellipsis; }
    .browser-tab { padding: 5px 10px; background: #e8eff4; border-bottom: 1px solid #cedae3; font-size: 10px; color: #5a6d7c; }
    .browser-frame { width: 100%; height: calc(100% - 62px); min-height: 260px; border: 0; background: white; }
    .narration-dock { min-height: 0; display: grid; grid-template-columns: minmax(140px, .25fr) minmax(320px, 1fr) minmax(230px, .4fr); grid-template-rows: 1fr auto; gap: 9px 14px; padding: 12px 15px; background: rgba(6, 16, 29, .96); border-top: 1px solid var(--line); }
    .beat-meta { min-width: 0; grid-row: 1 / 3; padding: 5px 8px; border-left: 3px solid var(--teal); }.beat-meta strong { display: block; font-size: 13px; }.beat-meta span { display: block; margin-top: 6px; color: var(--muted); font-size: 11px; line-height: 1.4; }
    .caption { min-width: 0; align-self: center; font-size: clamp(16px, 1.8vw, 23px); line-height: 1.35; }.caption .word { color: #92aabd; transition: color .1s ease, background .1s ease; border-radius: 3px; padding: 1px 2px; }.caption .spoken { color: #f8fcff; }.caption .now { color: #07131f; background: var(--teal); }
    .prompt { min-width: 0; align-self: center; color: #b9cad8; font-size: 12px; line-height: 1.45; }.prompt strong { color: var(--amber); }
    .evidence { min-width: 0; color: #96adbf; font-size: 11px; line-height: 1.35; }
    .controls { grid-column: 2 / 4; display: flex; gap: 6px; align-items: center; flex-wrap: wrap; }.controls button.primary { background: #1a6871; border-color: #4cc6bc; }.controls button.action { background: #5e4a22; border-color: var(--amber); color: #ffe1a0; }.controls button.reveal { background: #40336a; border-color: var(--violet); }.controls select { padding: 8px; border: 1px solid var(--line); border-radius: 7px; color: var(--text); background: #18314a; }
    .progress { min-width: 100px; flex: 1; height: 6px; overflow: hidden; border-radius: 20px; background: #223a50; }.progress i { display: block; height: 100%; background: linear-gradient(90deg, var(--teal), var(--blue)); transition: width .3s ease; }
    .hidden { display: none !important; }
    @keyframes focus { 0% { transform: translateY(5px); opacity: .65; } 100% { transform: translateY(0); opacity: 1; } }
    @keyframes flowIn { from { opacity: 0; transform: translateX(-8px); } to { opacity: 1; transform: translateX(0); } }
    @media (max-width: 980px) { body { overflow: auto; }.classroom { min-height: 100vh; height: auto; grid-template-rows: auto auto auto auto; }.stage { grid-template-columns: 1fr; }.panel { min-height: 350px; }.narration-dock { grid-template-columns: 1fr; grid-template-rows: auto; }.beat-meta { grid-row: auto; }.controls { grid-column: auto; }.evidence { grid-column: auto; } }
  </style>
</head>
<body>
  <div class="classroom" id="classroom">
    <header class="topbar">
      <div class="brand"><div class="mark">&lt;/&gt;</div><div><h1>CodeLaunch full-screen classroom</h1><p>Exact manuscript sentence → source → mechanism → browser evidence</p></div></div>
      <div class="lesson-switch"><button class="active" data-lesson="L002">Lesson 2 · Structure</button><button data-lesson="L003">Lesson 3 · Links & Paths</button></div>
      <div class="top-actions"><button id="modeBtn">Guided mode</button><button id="fullBtn">Full screen</button></div>
    </header>
    <nav class="chapterbar" id="chapterbar" aria-label="Lesson scenes"></nav>
    <main class="stage">
      <section class="panel" id="sourcePanel"><div class="panel-head"><span>Source / editor</span><small id="sourceKind">HTML</small></div><div class="panel-body" id="sourceBody"></div></section>
      <section class="panel" id="mechanismPanel"><div class="panel-head"><span id="mechanismTitle">DOM / mechanism</span><small id="mechanismKind">STRUCTURE</small></div><div class="panel-body" id="mechanismBody"></div></section>
      <section class="panel" id="resultPanel"><div class="panel-head"><span>Browser / observable result</span><small id="resultKind">EVIDENCE</small></div><div class="panel-body" id="resultBody"></div></section>
    </main>
    <footer class="narration-dock">
      <div class="beat-meta"><strong id="beatLabel">L002 · Scene 01</strong><span id="sceneTitle"></span><span id="roleLabel"></span></div>
      <div class="caption" id="caption" aria-live="polite"></div>
      <div class="prompt" id="prompt"></div>
      <div class="evidence" id="evidence"></div>
      <div class="controls"><button id="prevBtn">← Previous</button><button class="primary" id="playBtn">▶ Play narration</button><button id="nextBtn">Next →</button><button class="reveal hidden" id="revealBtn">Reveal answer</button><button class="action hidden" id="doBtn">Perform guided action</button><button id="replayBtn">Replay</button><select id="speed"><option value="1">1×</option><option value="0.75">0.75×</option><option value="1.25">1.25×</option></select><div class="progress"><i id="progressBar"></i></div><span id="progressText" style="color:var(--muted);font-size:11px"></span></div>
    </footer>
  </div>
  <script>
    const DATA = /*DATA*/;
    const esc = value => String(value).replace(/[&<>"']/g, ch => ({'&':'&amp;','<':'&lt;','>':'&gt;','"':'&quot;',"'":'&#39;'}[ch]));
    const state = { lesson: 'L002', index: 0, playing: false, auto: false, revealed: false, timer: null, wordTimer: null, token: 0, speed: 1 };
    const $ = id => document.getElementById(id);
    const activeBeats = () => DATA[state.lesson];
    const current = () => activeBeats()[state.index];
    const lessonScenes = () => { const seen = new Set(); return activeBeats().filter(beat => { if (seen.has(beat.scene)) return false; seen.add(beat.scene); return true; }); };

    function splitWords(text) { return String(text).split(/(\s+)/); }
    function caption(text, index = 0) {
      let number = 0;
      $('caption').innerHTML = splitWords(text).map(part => /\s+/.test(part) ? part : '<span class="word ' + (number++ < index ? 'spoken' : number - 1 === index ? 'now' : '') + '" data-word="' + (number - 1) + '">' + esc(part) + '</span>').join('');
    }
    function highlightWord(index) { $('caption').querySelectorAll('.word').forEach(word => { const n = Number(word.dataset.word); word.classList.toggle('spoken', n < index); word.classList.toggle('now', n === index); }); }
    function stopTimers() { clearTimeout(state.timer); clearInterval(state.wordTimer); state.timer = null; state.wordTimer = null; }
    function speak(text, duration, token) {
      stopTimers(); caption(text, 0);
      const words = text.split(/\s+/).filter(Boolean), interval = Math.max(150, duration / Math.max(words.length, 1)); let word = 0;
      state.wordTimer = setInterval(() => { if (state.token !== token) return; word += 1; highlightWord(word); }, interval);
      if ('speechSynthesis' in window) {
        window.speechSynthesis.cancel(); const voice = new SpeechSynthesisUtterance(text); voice.rate = .94 * state.speed;
        voice.onboundary = event => { if (state.token !== token || !Number.isFinite(event.charIndex)) return; highlightWord(text.slice(0, event.charIndex).trim().split(/\s+/).filter(Boolean).length); };
        window.speechSynthesis.speak(voice);
      }
    }
    function codeMarkup(text) {
      return esc(text).replace(/(&lt;\/?)([a-z0-9-]+)/gi, '$1<span class="tag">$2</span>').replace(/([a-z-]+)(=)(&quot;[^&]*?&quot;)/gi, '<span class="attr">$1</span>$2<span class="str">$3</span>').replace(/(&lt;!--.*?--&gt;)/g, '<span class="comment">$1</span>');
    }
    function codeFor(beat) {
      const s = beat.sentence.toLowerCase(), wrong = !state.revealed && beat.mode === 'failure';
      if (beat.lesson === 'L002') {
        if (/doctype|declaration|standards mode|no-quirks/.test(s)) return ['<!DOCTYPE html>', '<html lang="en">', '  <head><title>My Portfolio</title></head>', '  <body>...</body>', '</html>'];
        if (/head|body|tab title|root element|language|closing tag/.test(s)) return ['<!doctype html>', '<html lang="en">', '  <head>', '    <title>My Portfolio</title>', '  </head>', '  <body>', '    <h1>My Portfolio</h1>', '  </body>', '</html>'];
        if (/div|h two|h2|heading role|semantic|outline|font size/.test(s)) return ['<div class="fake-heading">Projects</div>', '<h2>Projects</h2>', '<!-- h1: page title · h2: section title -->'];
        if (wrong || /outside|misplaced|wrong place|closes too early/.test(s)) return ['<main>', '  <section>', '    <p>Projects are below.</p>', '  </section>', '  <h2>Projects</h2>', '</main>'];
        if (/nest|parent|child|section|paragraph|header|main|sibling/.test(s)) return ['<body>', '  <header><h1>My Portfolio</h1></header>', '  <main>', '    <section>', '      <h2>Projects</h2>', '      <p>Small projects made while learning.</p>', '    </section>', '  </main>', '</body>'];
        return ['<!doctype html>', '<html lang="en">', '  <head><title>My Portfolio</title></head>', '  <body>', '    <h1>My Portfolio</h1>', '    <h2>Projects</h2>', '    <p>Small projects made while learning.</p>', '  </body>', '</html>'];
      }
      if (/anchor|fragment|#about|#research|id is|same page/.test(s)) return ['<nav>', '  <a href="#about">About</a>', '</nav>', '<section id="about">About the author</section>'];
      if (wrong || /broken|404|cannot load|mismatch|wrong path|not found|capitalization/.test(s)) return ['<img src="../images/team-photo.jpg" alt="Team photo">', '', 'actual file: ../images/team.jpg'];
      if (/alt|alternative text|decorative|portrait/.test(s)) return ['<img', '  src="images/profile.jpg"', '  alt="Portrait of the site owner">'];
      if (/path|folder|directory|current file|\. and \.\.|relative/.test(s)) return ['site/', '  index.html', '  about/', '    index.html', '  images/', '    team.jpg', '', '<img src="../images/team.jpg" alt="Team photo">'];
      return ['<nav>', '  <a href="index.html">Home</a>', '  <a href="about/index.html">About</a>', '</nav>', '<img src="images/profile.jpg" alt="Portrait of the site owner">'];
    }
    function activeLine(text, beat) {
      const s = beat.sentence.toLowerCase();
      return /doctype|declaration/.test(s) ? /doctype/i.test(text) : /href|link|destination/.test(s) ? /href|a href/i.test(text) : /src|image|portrait|alt/.test(s) ? /img|src|alt/i.test(text) : /section|nest|parent|heading|h2|div|paragraph|body|head/.test(s) ? /section|h2|div|p>|head|body/i.test(text) : false;
    }
    function renderSource(beat) {
      const lines = codeFor(beat); $('sourceKind').textContent = beat.family === 'path' ? 'HTML / FILE PATH' : 'HTML';
      $('sourceBody').innerHTML = '<div class="editor">' + lines.map((text, i) => '<div class="code-line ' + (activeLine(text, beat) ? 'active' : '') + '" data-line="' + i + '"><span class="line-no">' + (i + 1) + '</span><span class="code-text">' + codeMarkup(text) + '</span></div>').join('') + '</div>';
      $('sourceBody').querySelectorAll('.code-line').forEach((line, i) => setTimeout(() => line.classList.add('show'), 90 * i));
    }
    function treeRow(text, depth, kind, stateClass = '') { return '<div class="tree-row ' + stateClass + '" style="padding-left:' + (8 + depth * 17) + 'px"><span class="' + kind + '">' + (kind === 'text' ? '·' : '▾') + ' ' + esc(text) + '</span></div>'; }
    function renderMechanism(beat) {
      const s = beat.sentence.toLowerCase(), wrong = !state.revealed && beat.mode === 'failure' && beat.lesson === 'L002';
      if (beat.lesson === 'L002') {
        const rows = wrong ? [['Document',0,'root'],['html',1,'root'],['body',2,'kind'],['main',3,'kind'],['section',4,'kind'],['p: Projects are below.',5,'text'],['h2: Projects (wrong parent)',3,'wrong']] : [['Document',0,'root'],['DOCTYPE',1,'kind'],['html',1,'root'],['head',2,'kind'],['title',3,'text'],['body',2,'kind'],['header',3,'kind'],['h1: My Portfolio',4,'text'],['main',3,'kind'],['section',4,'kind'],['h2: Projects',5,'active'],['p: Small projects made while learning.',5,'text']];
        $('mechanismKind').textContent = 'DOM TREE'; $('mechanismTitle').textContent = wrong ? 'DevTools · wrong parent' : 'DOM / semantic tree';
        $('mechanismBody').innerHTML = '<div class="tree">' + rows.map(row => treeRow(row[0], row[1], row[2], row[2] === 'wrong' ? 'wrong' : row[2] === 'active' ? 'active' : '')).join('') + '</div><div class="status ' + (wrong ? 'bad' : 'ok') + '"><strong>' + (wrong ? 'Evidence:' : 'Mechanism:') + '</strong> ' + esc(wrong ? 'The heading is under main, not section.' : 'Indentation shows which element owns each child.') + '</div>';
        return;
      }
      const broken = !state.revealed && (beat.mode === 'failure' || /broken|404|cannot load|mismatch|not found/.test(s));
      const nodes = /href|link|navigation|destination/.test(s) ? ['index.html', 'href', 'about/index.html'] : ['about/index.html', '..', 'images', broken ? 'team-photo.jpg' : 'team.jpg'];
      $('mechanismKind').textContent = 'REQUEST FLOW'; $('mechanismTitle').textContent = broken ? 'Network · failed request' : 'File tree / browser request';
      $('mechanismBody').innerHTML = '<div class="flow">' + nodes.map((node, i) => (i ? '<span class="arrow" style="animation-delay:' + (i * .18) + 's">→</span>' : '') + '<span class="flow-node ' + (i === nodes.length - 1 ? (broken ? 'bad' : 'ok') : i === 0 ? 'current' : '') + '" style="animation-delay:' + (i * .18) + 's">' + esc(node) + '</span>').join('') + '</div><div class="status ' + (broken ? 'bad' : 'ok') + '"><strong>' + (broken ? '404 Not Found' : '200 OK') + '</strong> ' + esc(broken ? 'Requested name does not match the saved file.' : 'The path resolves from the current document to the resource.') + '</div>';
    }
    function pageFor(beat) {
      const s = beat.sentence.toLowerCase(), wrong = !state.revealed && (beat.mode === 'failure' || /broken|404|cannot load|mismatch|not found/.test(s));
      if (beat.lesson === 'L002') {
        const heading = /div|h two|h2|semantic|outline|heading/.test(s) ? '<div style="font-size:25px;font-weight:800">Projects <small>(generic div)</small></div><h2>Projects <small>(h2 / level 2)</small></h2>' : '<h1>My Portfolio</h1><section><h2>Projects</h2><p>Small projects made while learning.</p></section>';
        const note = /doctype|declaration|standards mode/.test(s) ? '<p class="note ok">Browser parser: standards mode. DOCTYPE is not visible page text.</p>' : wrong ? '<p class="note bad">The page renders, but DevTools shows the heading outside its section.</p>' : '<p class="note">The browser renders the body content; the tree proves the structure.</p>';
        return { url: '/index.html', tab: 'My Portfolio · local page', html: '<main><header><h1>My Portfolio</h1></header>' + heading + note + '</main>' };
      }
      if (wrong) return { url: '/about/index.html', tab: 'About · local page', html: '<main><h1>About</h1><div class="photo error">image not found</div><p class="note bad">GET ../images/team-photo.jpg · 404 Not Found</p></main>' };
      if (/alt|alternative text|decorative/.test(s) && state.revealed) return { url: '/index.html', tab: 'Portfolio · local page', html: '<main><h1>Portfolio</h1><div class="alt">Alternative text: Portrait of the site owner</div><p>The pixels are unavailable, but the purpose remains available.</p></main>' };
      if (/href|link|navigation|about page/.test(s)) return { url: state.revealed ? '/about/index.html' : '/index.html', tab: state.revealed ? 'About · local page' : 'Portfolio · local page', html: state.revealed ? '<main><h1>About</h1><p>This page opened because href resolved to about/index.html.</p><a href="/index.html">Back home</a></main>' : '<main><h1>Home</h1><nav><a href="/about/index.html">About</a></nav><p>Choose a destination.</p></main>' };
      return { url: '/about/index.html', tab: 'About · local page', html: '<main><h1>About</h1><div class="photo">team.jpg · loaded</div><p>Resolved from about/index.html → ../images/team.jpg</p></main>' };
    }
    function renderResult(beat) {
      const page = pageFor(beat); $('resultKind').textContent = beat.mode === 'failure' && !state.revealed ? 'ERROR FIRST' : 'VISIBLE RESULT';
      $('resultBody').innerHTML = '<div class="browser"><div class="browser-bar"><span class="dot"></span><span class="dot"></span><span class="dot"></span><span class="url">' + esc(page.url) + '</span></div><div class="browser-tab">◉ ' + esc(page.tab) + '</div><iframe class="browser-frame" sandbox="allow-same-origin" title="Simulated browser result"></iframe></div>';
      const frame = $('resultBody').querySelector('iframe'); frame.srcdoc = '<!doctype html><html><head><style>body{font:15px system-ui;margin:0;padding:24px;color:#17283a}h1{font-size:28px;margin:0 0 18px}h2{font-size:21px;color:#255b83;border-bottom:1px solid #d9e4ec;padding-bottom:7px}p{line-height:1.5;color:#586b7a}.note{padding:10px;border-left:3px solid #6d9bc5;background:#eef6fc}.note.ok{border-color:#2b9b5f;background:#edf9f0}.note.bad{border-color:#c33b45;background:#fff0f1}.photo{height:100px;display:grid;place-items:center;border-radius:8px;background:linear-gradient(135deg,#8dd3c7,#3d679b);color:white;font-weight:800}.photo.error{background:#ffe5e7;color:#a52c37}.alt{padding:12px;border:1px dashed #148e8c;border-radius:7px;background:#e9fbf8;color:#08706d}a{color:#156bb1}</style></head><body>' + page.html + '</body></html>';
    }
    function focusPanels(beat) {
      [$('sourcePanel'), $('mechanismPanel'), $('resultPanel')].forEach(panel => panel.classList.remove('focus'));
      if (beat.family === 'html') $('sourcePanel').classList.add('focus');
      if (/tree|nest|parent|document|structure|folder|path|request|mechanism/.test((beat.sentence + ' ' + beat.family).toLowerCase())) $('mechanismPanel').classList.add('focus');
      if (/browser|page|tab|visible|display|render|image|link|load|result|title|request/.test(beat.sentence.toLowerCase())) $('resultPanel').classList.add('focus');
    }
    function promptFor(beat) {
      if (beat.mode === 'prediction') return '<strong>Prediction pause:</strong> ' + esc(beat.learner);
      if (beat.mode === 'failure') return '<strong>Failure first:</strong> inspect the evidence, name one cause, then apply one repair.';
      if (beat.mode === 'action') return '<strong>Guided action:</strong> ' + esc(beat.learner);
      if (beat.mode === 'task') return '<strong>Your turn:</strong> attempt the task before revealing the acceptance evidence.';
      return '<strong>Notice:</strong> ' + esc(beat.learner);
    }
    function buildChapters() {
      $('chapterbar').innerHTML = lessonScenes().map(scene => '<button data-scene="' + scene.scene + '">Scene ' + scene.scene + ' · ' + esc(scene.sceneTitle) + '</button>').join('');
      $('chapterbar').querySelectorAll('button').forEach(button => button.addEventListener('click', () => { state.index = activeBeats().findIndex(beat => beat.scene === button.dataset.scene); state.revealed = false; stop(); render(); }));
    }
    function render() {
      const beat = current(); if (!beat) return;
      $('beatLabel').textContent = beat.lesson + ' · Scene ' + beat.scene + ' · sentence ' + beat.id.slice(-2);
      $('sceneTitle').textContent = beat.sceneTitle; $('roleLabel').textContent = beat.role.replace(/_/g, ' ') + ' · ' + beat.mode;
      $('prompt').innerHTML = promptFor(beat); $('evidence').textContent = 'Evidence: ' + beat.evidence;
      renderSource(beat); renderMechanism(beat); renderResult(beat); focusPanels(beat); caption(beat.sentence, 0);
      $('progressText').textContent = (state.index + 1) + ' / ' + activeBeats().length; $('progressBar').style.width = (((state.index + 1) / activeBeats().length) * 100) + '%';
      $('revealBtn').classList.toggle('hidden', beat.mode !== 'prediction' || state.revealed); $('doBtn').classList.toggle('hidden', !['action','failure','task'].includes(beat.mode) || state.revealed);
      $('doBtn').textContent = beat.mode === 'task' ? 'Reveal acceptance evidence' : beat.mode === 'failure' ? 'Apply one-change repair' : 'Perform guided action';
      document.querySelectorAll('#chapterbar button').forEach(button => button.classList.toggle('active', button.dataset.scene === beat.scene));
      document.body.dataset.mode = beat.mode;
    }
    function finishCurrentInteraction() { state.revealed = true; render(); $('prompt').innerHTML = '<strong>Now compare:</strong> the source, mechanism and browser evidence show the result named by the narration.'; if (state.auto) state.timer = setTimeout(next, 1700); }
    function playBeat() {
      const beat = current(); state.playing = true; state.token += 1; const token = state.token; const duration = beat.duration * 1000 / state.speed; render(); $('playBtn').textContent = '⏸ Pause narration'; speak(beat.sentence, duration, token);
      const needsLearner = ['prediction','action','failure','task'].includes(beat.mode);
      if (needsLearner && !state.auto) { state.timer = setTimeout(() => { state.playing = false; $('playBtn').textContent = '▶ Continue'; }, duration); return; }
      if (needsLearner && state.auto) { state.timer = setTimeout(() => { state.revealed = true; render(); state.timer = setTimeout(() => next(true), 1500); }, duration); return; }
      state.timer = setTimeout(() => next(true), duration + 500);
    }
    function play() { if (state.playing) { pause(); return; } playBeat(); }
    function pause() { stopTimers(); window.speechSynthesis?.cancel(); state.playing = false; state.token += 1; $('playBtn').textContent = '▶ Continue'; }
    function stop() { pause(); state.revealed = false; }
    function next(fromPlayback = false) { stopTimers(); window.speechSynthesis?.cancel(); state.playing = false; state.revealed = false; if (state.index < activeBeats().length - 1) state.index += 1; else if (state.lesson === 'L002') { state.lesson = 'L003'; state.index = 0; } else { buildChapters(); render(); $('prompt').innerHTML = '<strong>Lesson complete:</strong> now complete the learner task in your own project.'; $('playBtn').textContent = '▶ Replay lesson'; return; } buildChapters(); render(); $('playBtn').textContent = fromPlayback ? '⏸ Playing' : '▶ Play narration'; if (fromPlayback) playBeat(); }
    function previous() { stop(); if (state.index > 0) state.index -= 1; render(); }
    function replay() { stop(); playBeat(); }
    function switchLesson(id) { stop(); state.lesson = id; state.index = 0; document.querySelectorAll('[data-lesson]').forEach(button => button.classList.toggle('active', button.dataset.lesson === id)); buildChapters(); render(); }
    $('playBtn').addEventListener('click', play); $('nextBtn').addEventListener('click', () => next(false)); $('prevBtn').addEventListener('click', previous); $('replayBtn').addEventListener('click', replay);
    $('revealBtn').addEventListener('click', finishCurrentInteraction); $('doBtn').addEventListener('click', finishCurrentInteraction); $('modeBtn').addEventListener('click', () => { state.auto = !state.auto; $('modeBtn').textContent = state.auto ? 'Auto mode' : 'Guided mode'; });
    $('speed').addEventListener('change', event => { state.speed = Number(event.target.value); }); document.querySelectorAll('[data-lesson]').forEach(button => button.addEventListener('click', () => switchLesson(button.dataset.lesson)));
    $('fullBtn').addEventListener('click', async () => { if (!document.fullscreenElement) { try { await document.documentElement.requestFullscreen(); $('fullBtn').textContent = 'Exit full screen'; } catch { document.body.classList.add('full-window'); $('fullBtn').textContent = 'Full-screen layout'; } } else { await document.exitFullscreen(); $('fullBtn').textContent = 'Full screen'; } });
    document.addEventListener('fullscreenchange', () => { if (!document.fullscreenElement) $('fullBtn').textContent = 'Full screen'; });
    buildChapters(); render();
  </script>
</body>
</html>
'''


def main():
    module = load_storyboard_module()
    data = make_beats(module)
    payload = json.dumps(data, ensure_ascii=False, separators=(",", ":"))
    payload = payload.replace("<", "\\u003c").replace(">", "\\u003e")
    OUTPUT.write_text(HTML.replace("/*DATA*/", payload), encoding="utf-8")
    total = sum(len(items) for items in data.values())
    print(f"Wrote {OUTPUT} ({total} sentence beats; L002={len(data['L002'])}, L003={len(data['L003'])})")


if __name__ == "__main__":
    main()
