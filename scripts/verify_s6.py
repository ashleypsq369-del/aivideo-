from aivideo.desktop_lesson import desktop_steps
from aivideo.models import Scene

tests = [
    ("guided_practice", "Step 1: Open VS Code",
     "Open VS Code. Right-click the folder. Create index.html. Save and open in browser.",
     {"_all_steps": ["Open VS Code", "Create the file", "Save and verify"], "_step_num": 1}),
    ("knowledge_check", "Check your understanding",
     "What does pwd print? It prints the current folder path. Use it to verify location.",
     {"labels": ["What does pwd print?", "The working directory path", "Nothing", "An error message", "*The current folder path"]}),
    ("misconception", "CSS not updating",
     "The CSS edit has no effect on the page. Always save with Ctrl+S before reloading. VS Code holds unsaved changes in memory, not on disk.",
     {}),
    ("recap", "What you built today",
     "Browser requests pages; server responds. mkdir creates folders. touch creates files. pwd confirms location.",
     {}),
]

for role, title, narr, vis in tests:
    scene = Scene("teaching", title, narration=narr, teaching_role=role, visual=vis)
    steps = desktop_steps(scene)
    s0 = steps[0] if steps else {}
    key = next((k for k in ("gp","kc","mis","dbg","recap","how") if k in s0), s0.get("win","?"))
    say = (s0.get("say") or "")[:50]
    print(f"[{role}] -> key={key!r}  nsteps={len(steps)}  say={say!r}")
    if key in s0:
        d = s0[key]
        if key == "gp":
            print(f"  gp.step={d.get('step')}  gp.steps={len(d.get('steps',[]))}")
        elif key == "kc":
            print(f"  kc.beat={d.get('beat')}  kc.options={len(d.get('options',[]))}")
        elif key == "mis":
            print(f"  mis.beat={d.get('beat')}  wrong={d.get('wrong',{}).get('body','')[:40]!r}")
        elif key == "recap":
            print(f"  recap.beat={d.get('beat')}  items={len(d.get('items',[]))}")
    print()
