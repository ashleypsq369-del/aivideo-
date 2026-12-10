import sys; sys.path.insert(0, ".")
from aivideo.desktop_lesson import desktop_steps
from aivideo.models import Scene

tests = [
    ("explain", "W3C validator",        "Open the W3C validator and paste your HTML. The validator shows stray end tags.",
     {"skip_dz": True}),
    ("explain", "GitHub Pages",         "Push to GitHub. Enable Pages to publish your site live at a GitHub URL.",
     {"skip_dz": True}),
    ("explain", "Python for loop",      "A Python for loop repeats a block. Use pip install to add packages.",
     {"skip_dz": True, "language": "python"}),
    ("explain", "PowerShell basics",    "Get-ChildItem lists files. Set-Location changes the working directory.",
     {"skip_dz": True, "language": "powershell"}),
    ("explain", "Lighthouse audit",     "Open Chrome DevTools and run Lighthouse. The score measures performance.",
     {"skip_dz": True}),
    ("explain", "Tab order",            "Tab order determines how keyboard users navigate. Check it in DevTools accessibility.",
     {"skip_dz": True}),
    ("worked_example", "Command: python main.py",
     "Run the script: python main.py. The output appears in the terminal.",
     {"language": "python"}),
    ("worked_example", "Command: Get-ChildItem",
     "Get-ChildItem lists all files in the current directory.",
     {"language": "powershell"}),
]

print(f"{'Title':35s} {'win':6s} {'tm/xw':25s} {'card':6s}")
print("-" * 80)
for role, title, narr, vis in tests:
    s = Scene("teaching", title, narration=narr, teaching_role=role, visual=vis)
    steps = desktop_steps(s)
    s0 = steps[0] if steps else {}
    win  = s0.get("win", "?")
    tm   = s0.get("tm", "")
    tool = s0.get("tool", {})
    tool_t = tool.get("t", "")[:22] if isinstance(tool, dict) else ""
    card = (s0.get("card") or {}).get("k", "")
    dz   = (s0.get("dz") or {}).get("frag", "")
    display = tm or tool_t or dz or card or "?"
    print(f"{title[:35]:35s} {win:6s} {display:25s} {card:6s}")
