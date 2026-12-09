import sys
sys.path.insert(0, ".")
from aivideo.dz_designs import DZ_REGISTRY
from aivideo.models import Scene
from aivideo.desktop_lesson import desktop_steps

tests = [
    ("explain",         "VS Code interface",         "VS Code is a code editor with file sidebar, tabbed editing panes, and integrated terminal."),
    ("explain",         "folders and files",          "A folder is a named container. pwd prints working directory. ls lists files."),
    ("explain",         "pwd and ls",                 "pwd prints working directory. ls lists files in folder."),
    ("worked_example",  "Command: mkdir site",        "Run mkdir codelaunch-site in the terminal to create the folder."),
    ("guided_practice", "Step 3: Run the project",    "Main holds stable code. Every feature starts as a branch off main."),
    ("guided_practice", "Step 4: Extend the change",  "Your browser asks what domain IP address. DNS resolver checks records."),
    ("guided_practice", "Step 5: Explain the change", "A grid divides space into columns and rows, called tracks."),
    ("misconception",   "Debugging: show the failure","You type a web address and browser sends request. Server responds."),
    ("knowledge_check", "Check for understanding",    "You type a web address. Browser prepares a request."),
    ("recap",           "Independent task",           "Your browser asks what is this domain IP address."),
]

print("ROUTING AFTER FIXES:")
for role, title, narr in tests:
    s = Scene("teaching", title, narration=narr, teaching_role=role, visual={})
    steps = desktop_steps(s)
    dz_step = next((st for st in steps if st.get("dz")), None)
    actual_dz = dz_step["dz"].get("frag") if dz_step else None
    name = DZ_REGISTRY.get(actual_dz, {}).get("name", "—") if actual_dz else "no DZ (correct for this role)"
    marker = "OK" if (role in ("guided_practice","knowledge_check","recap","misconception") and not actual_dz) else ("OK" if actual_dz else "?")
    print(f"  [{role:<20}] {title:<36} -> {str(actual_dz):<6} ({name})  [{marker}]")
