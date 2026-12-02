"""The authored visual storyboard for CL01 responsive design."""
from dataclasses import asdict, dataclass
import json
from pathlib import Path


@dataclass(frozen=True)
class Chapter:
    title: str
    label: str
    visual: str
    narration: str
    caption: str
    start_width: int = 390
    end_width: int = 390
    rule: str = "correct"
    animation: float = 1.2
    pause: float = 0

    def frame(self, seconds):
        # Sample at 12 fps, except that every encoded frame can start a new scene.
        if seconds >= self.animation:
            return 1
        return round((int(seconds * 12 + 1e-6) / 12) / self.animation, 4)


CHAPTERS = (
    Chapter("One portfolio, many screens", "RESPONSIVE DESIGN", "illustration",
            "Maya built a portfolio. On her phone, the projects should stack. On a larger screen, there is room to put them side by side. Your job is to make one website handle both.",
            "One website. One set of HTML."),
    Chapter("Start with the narrow layout", "01  /  MOBILE FIRST", "blueprint",
            "Start with one column. This is the base layout. The viewport meta tag tells a phone to use its device width when laying out the page. A fluid grid track grows and shrinks with the space available. The boxes here represent the same project cards.",
            "Viewport width → grid tracks → card placement"),
    Chapter("Open responsive mode", "02  /  REPRODUCE THE DEMO", "tools",
            "Open the starter page in Chrome or Edge. On Windows, press Control, Shift, I to open Developer Tools, then Control, Shift, M to turn on device mode. On a Mac, use Command, Option, I, then Command, Shift, M. Choose Responsive and type a width in the toolbar.",
            "Chrome or Edge · responsive device toolbar"),
    Chapter("Predict the breakpoint", "03  /  PREDICT", "browser",
            "The media query says minimum width, seven hundred twenty pixels. At seven hundred nineteen, we have one column. Predict what the cards will do when the width becomes exactly seven hundred twenty.",
            "Pause and predict · 719 → 720 CSS px", 719, 719, pause=4),
    Chapter("Watch the cards reflow", "04  /  TEST", "browser",
            "Watch the same page as its viewport grows. At exactly seven hundred twenty pixels, the media query applies. Repeat two creates two equal tracks. The cards move into two columns while the HTML stays the same.",
            "At 720 CSS px, the second track turns on", 700, 770, animation=4),
    Chapter("Diagnose the reversed rule", "05  /  DEBUG", "browser",
            "Now the phone is using two cramped columns. Read the highlighted line. Max width means the condition matches at small widths. As the browser grows past the breakpoint, the second column goes away. This is the opposite of our goal.",
            "Expected wide screens to get two columns. What changed?", 390, 820, "wrong", 4),
    Chapter("Change one word and retest", "06  /  FIX", "browser",
            "Change max width to min width. Now the phone starts with one column, and the second appears only when there is enough width. Recheck the same widths after the fix. In Developer Tools, use the Elements and Styles panels to see whether the media rule applies.",
            "max-width → min-width", 390, 820, "fix", 5.5),
    Chapter("Make images fit, too", "07  /  FLUID MEDIA", "image",
            "A layout can still overflow if an image is wider than its card. Max width one hundred percent keeps the image within its container. Height auto keeps its proportions. Resize the page and check for horizontal scrolling.",
            "Keep the image inside the card · preserve its proportions", 580, 390, animation=4),
    Chapter("Test, explain, and ship", "08  /  INDEPENDENT BUILD", "verify",
            "Test your version at phone, tablet, and desktop widths. Add a third card in the starter project. Choose your own breakpoint, explain why it fits the content, and test one pixel below it, exactly at it, and one pixel above it. Compare with the solution after you have tested your own version.",
            "Add a card · choose a breakpoint · record what changed"),
)

def scene_document(chapter, demo="", illustration=""):
    layout = Path(__file__).with_name("responsive_motion.html").read_text(encoding="utf-8")
    values = dict(asdict(chapter), demo=demo, illustration=illustration)
    return layout.replace("/*STORYBOARD*/null", json.dumps(values).replace("<", "\\u003c"))
