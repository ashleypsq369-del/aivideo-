"""Show exactly what narration the engine currently produces per teacher/learner,
and what it SHOULD say vs what it currently says."""
import sys, copy
sys.path.insert(0, ".")

from aivideo.models import Scene
from aivideo.adaptive.profiles import get_profile
from aivideo.adaptive.scene_adapter import SceneAdapter
from aivideo.dz_designs import DZ_REGISTRY

# Test with d-01 (HTTP) — the first lesson concept every learner encounters
info = DZ_REGISTRY["d-01"]

print("=" * 72)
print("NARRATION GAP AUDIT — d-01 HTTP Request/Response")
print("=" * 72)

print("\n── WHAT THE ENGINE CURRENTLY SAYS (beat 0 narration) ───────────────")
print(f"Base:    '{info['beats'][0]['say']}'")
print(f"         (same for all learners and teachers)")

print("\n── WHAT IT SHOULD SAY — per teacher × learner ───────────────────────")

SHOULD_SAY = {
    ("guide", "visual"):
        "Watch the left side — that is your browser. It is about to send something. "
        "We call that something a request.",

    ("guide", "auditory"):
        "Let me describe what happens step by step. "
        "You type an address. Your browser — that is Chrome or Firefox — "
        "takes that address and turns it into a message. We call that message a request. "
        "Think of it like writing a letter: you write what you want, then post it.",

    ("guide", "kinesthetic"):
        "Open your browser right now. Any browser. "
        "Watch the address bar. When you press Enter after typing an address, "
        "your browser sends a request. "
        "Pause here — predict: what do you think comes back?",

    ("guide", "reading"):
        "Request: a message from your browser asking the server for a resource. "
        "Method: GET — the most common type, meaning 'give me this file'. "
        "URL: the address of the resource. "
        "Watch the annotation on screen for the full definition.",

    ("mapper", "visual"):
        "Before we zoom in, here is the complete picture — five steps. "
        "Browser, request arrow, cloud, server, response arrow, rendered page. "
        "This map covers every network lesson from L001 to L080.",

    ("mapper", "auditory"):
        "Think of this as a map you will use all year. "
        "HTTP is in L001, fetch is in L034, authentication is in L071 — "
        "they all use this same five-step cycle. "
        "Same map, different players.",

    ("challenger", "visual"):
        "Look at the diagram. The browser is on the left. The server is on the right. "
        "I am going to show you beat 1 — the request leaving. "
        "Before beat 2 appears: tell me what the server does next.",

    ("challenger", "auditory"):
        "Before I explain anything — a question. "
        "When you type a web address and press Enter, "
        "what do you think your browser actually does? "
        "Say your answer before the next beat.",

    ("coach", "visual"):
        "Beat 0: browser prepares a request. "
        "Before beat 1: what is the method on a standard page load — GET or POST?",

    ("coach", "kinesthetic"):
        "Open DevTools Network tab. Reload any page. "
        "Find the first row. That is your GET request. "
        "Beat 0 matches that first row. Find it, then continue.",

    ("storyteller", "visual"):
        "A restaurant. You are sitting at the table — that is the browser. "
        "The kitchen is across town — that is the server. "
        "Watch beat 1: the waiter leaves with your order. "
        "That is the request.",

    ("storyteller", "auditory"):
        "Imagine you call a takeaway. You say what you want — that is the GET request. "
        "The shop writes it down. That is the server logging the request. "
        "They prepare your food — that is the server finding the HTML file. "
        "The delivery arrives — that is the response.",
}

for (teacher, learner_style), narration in SHOULD_SAY.items():
    current = info["beats"][0]["say"]
    print(f"\n  [{teacher} + {learner_style}]")
    print(f"  CURRENT: '{current}'")
    print(f"  SHOULD:  '{narration}'")
    print(f"  GAP: {'YES — needs tailoring' if narration != current else 'OK'}")

print("\n── WHAT NEEDS AN LLM vs WHAT IS RULES-BASED ─────────────────────────")
print("""
NEEDS LLM (or pre-written scripts):
  1. Analogies per topic (restaurant=HTTP, blueprint=class, boxes=variables)
     — a different analogy for each of 64 designs × 5 teachers = 320 scripts
  2. Teacher-voice narration: 'we' vs 'you' vs story vs challenge vs coach
     — each teacher rewrites the SAME beat with different structure
  3. Auditory expansion: longer narration with 2x more words, more pauses
  4. Challenger pause questions: "before beat N — what is X?"

RULES-BASED (already implemented):
  1. Structural changes (prefix 'Follow along', append 'Does that make sense?')
  2. TTS speed (0.85×, 1.0×, 1.15×)
  3. Animation level (high/minimal/none)
  4. Pause holds (3s silence for kinesthetic)
  5. Visual hints (adaptive_prefer_diagram etc.)
  6. Quiz insertion for beginners

THE GAP IN NUMBERS:
  64 designs × 5 teacher narration variants = 320 narration scripts
  64 designs × 4 learner expansions = 256 narration scripts
  Total unique narration variants needed = ~576
  Currently generated by rules = ~200 (structural only)
  Genuinely tailored narration = 0
""")
