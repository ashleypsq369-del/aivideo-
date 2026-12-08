"""Preview the fixes: show row lengths and generate a test HTML page."""
import sys, json
sys.stdout.reconfigure(encoding='utf-8', errors='replace')
from pathlib import Path
from aivideo.manuscript_ingest import parse_manuscript_bytes
from aivideo.manuscript_scene_builder import build_full_scene_plan
from aivideo.desktop_lesson import desktop_steps
from aivideo.desktop_stage import pack_lesson

BASE = Path(r'C:\Users\User\Downloads\boame\Mayoba_CodeLaunch_130_Full_Lesson_Manuscripts_v1.0\CL01_Web_Development_Foundations')
pack = parse_manuscript_bytes(next(BASE.glob('L001*.docx')).read_bytes())
plan = build_full_scene_plan(pack)

# Check all guided practice scenes
print("=== Guided Practice Row Lengths (no truncation) ===")
for i, sc in enumerate(plan.scenes):
    if sc.teaching_role != 'guided_practice':
        continue
    steps = desktop_steps(sc)
    lesson = pack_lesson(sc, steps, with_intro=False)
    for b in lesson.get('scenes', []):
        card = b['s'][0].get('card', {})
        if card.get('k') == 'gp':
            title = card.get('t', '')
            print(f"\nS{i+1} '{title}'")
            for j, r in enumerate(card.get('r', [])):
                print(f"  [{j}] {len(str(r))} chars: {str(r)[:100]}")
            break

# Generate a preview HTML showing the fixed gp card
print("\n=== Generating preview_gp.html ===")
sc = plan.scenes[13]  # S14: guided practice step 4
steps = desktop_steps(sc)
lesson = pack_lesson(sc, steps, with_intro=False)

preview_scene = None
for b in lesson.get('scenes', []):
    card = b['s'][0].get('card', {})
    if card.get('k') == 'gp':
        preview_scene = b
        break

lesson_json = json.dumps({"k":"guided_practice","title":sc.title,"scenes":[preview_scene]})

html = open('lesson_studio.html', encoding='utf-8').read()
# Inject auto-play script
inject = f"""
<script>
window.addEventListener('load', function() {{
    var l = {lesson_json};
    setL(l);
    setTimeout(() => play(0), 500);
}});
</script>
"""
html = html.replace('</body>', inject + '</body>')
Path('preview_gp.html').write_text(html, encoding='utf-8')
print("Written preview_gp.html — open in browser to see fixed card")

# Also show TTS pronunciation test
print("\n=== TTS Pronunciation Fix ===")
from aivideo.tts import _apply_pronunciation
tests = [
    "Run touch to create index.html, style.css and script.js",
    "Open index.html in VS Code",
    "Create a file called main.py",
    "The file is named app.ts",
]
for t in tests:
    print(f"  IN:  {t}")
    print(f"  OUT: {_apply_pronunciation(t)}")
    print()
