"""Capture the automatically routed VS Code lesson scene with pack_capture."""

from pathlib import Path

from aivideo.desktop_lesson import desktop_steps
from aivideo.desktop_stage import pack_capture
from aivideo.models import Scene


ROOT = Path(__file__).resolve().parents[1]
OUT = ROOT / "render_samples_v28"


def main() -> None:
    scene = Scene(
        "teaching",
        "VS Code interface",
        narration=(
            "VS Code is a code editor with a file sidebar, tabbed editing panes, "
            "and an integrated terminal. The Explorer lists the files in your project."
        ),
        teaching_role="explain",
    )
    steps = desktop_steps(scene)
    assert steps[0]["tpl"] == "design-vscode", steps
    OUT.mkdir(exist_ok=True)
    with pack_capture(scene, steps, []) as capture:
        for elapsed in (0, 2500, 5000, 7500, 12000):
            (OUT / f"vscode-production-{elapsed}ms.jpg").write_bytes(
                capture.frame([0, elapsed, 0, 9000])
            )
    print(f"Wrote production captures to {OUT}")


if __name__ == "__main__":
    main()
