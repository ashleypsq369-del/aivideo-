"""Capture representative automatically routed rich scenes through pack_capture."""

from pathlib import Path

from aivideo.desktop_lesson import desktop_steps
from aivideo.desktop_stage import pack_capture
from aivideo.models import Scene


ROOT = Path(__file__).resolve().parents[1]
OUT = ROOT / "render_samples_v28"
CASES = [
    (
        "paths",
        "Folders and files",
        "A relative path moves from the current folder to another file.",
        "design-paths",
        20000,
    ),
    (
        "browser-server",
        "Browser and server",
        "The browser sends a request to the server, and the server returns a response.",
        "browser-server",
        9000,
    ),
    (
        "split",
        "What the page shows",
        "On the left you see the page, but on the right you see what really happens.",
        "design-split",
        12000,
    ),
    (
        "countdown",
        "Practice",
        "Pause and try this yourself: create the folder, then make the file.",
        "design-countdown",
        32000,
    ),
]

def main() -> None:
    OUT.mkdir(exist_ok=True)
    for name, title, narration, template_id, final_ms in CASES:
        scene = Scene(
            "teaching",
            title,
            narration=narration,
            teaching_role="explain",
            visual={"design_lock": template_id},
        )
        steps = desktop_steps(scene)
        assert steps[0]["tpl"] == template_id, steps
        with pack_capture(scene, steps, []) as capture:
            span = max(final_ms, 9000)
            checkpoints = [0, 1000, 2500, 5000, 8000, final_ms]
            for elapsed in dict.fromkeys(checkpoints):
                (OUT / f"auto-{name}-{elapsed}ms.jpg").write_bytes(
                    capture.frame([0, elapsed, 0, span])
                )
            (OUT / f"auto-{name}-start.jpg").write_bytes(
                (OUT / f"auto-{name}-0ms.jpg").read_bytes()
            )
            (OUT / f"auto-{name}-final.jpg").write_bytes(
                (OUT / f"auto-{name}-{final_ms}ms.jpg").read_bytes()
            )
    print(f"Wrote automatic rich-design captures to {OUT}")


if __name__ == "__main__":
    main()
