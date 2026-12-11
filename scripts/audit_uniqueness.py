"""Full cross-lesson content uniqueness audit.

Checks:
1. Each scene's content is derived from its lesson (not generic fallback)
2. No two scenes from different lessons share identical text
3. Debug/recap/guided/kc content matches the lesson topic
4. Teacher hints differ across teachers
5. No hardcoded placeholder text leaked through
"""
import sys, os, json, re
from collections import defaultdict
sys.path.insert(0, os.path.dirname(os.path.dirname(__file__)))

from aivideo.desktop_lesson import desktop_steps
from aivideo.models import Scene

ISSUES = []
SEEN_CONTENT = {}   # content fingerprint -> (lesson_id, scene_role)

def issue(lesson, scene_no, role, category, msg):
    ISSUES.append(f"[{lesson} scene {scene_no} {role}] {category}: {msg}")

def fingerprint(text):
    return re.sub(r"\s+", " ", (text or "").strip().lower())[:120]

HARDCODED_FILLERS = [
    "make one change, then re-test",
    "open the terminal or devtools",
    "try the task on your own first",
    "run the original test again",
    "time for a quick knowledge check",
    "record the evidence that helped",
    "this concept concerns",
    "data model defines the entities",
    "placeholder",
    "your content here",
]

TEACHER_IDS = ["guide", "mapper", "challenger", "coach", "storyteller"]

def audit_lesson(pack, lesson_label):
    from aivideo.manuscript_scene_builder import _manuscript_plan
    plan = _manuscript_plan(pack)
    lesson_title = pack.get("title", lesson_label)
    lesson_topic = lesson_title.lower()

    for scene_no, scene in enumerate(plan.scenes, 1):
        role = scene.teaching_role or "?"
        narr = scene.narration or ""
        visual = scene.visual or {}

        # --- 1. No empty narration ---
        if not narr.strip():
            issue(lesson_label, scene_no, role, "EMPTY_NARRATION", f"{scene.title!r}")
            continue

        # --- 2. No hardcoded filler in narration ---
        narr_low = narr.lower()
        for f in HARDCODED_FILLERS:
            if f in narr_low:
                issue(lesson_label, scene_no, role, "FILLER_TEXT", f"Found {f!r} in narration")

        # --- 3. Get actual steps ---
        try:
            steps = desktop_steps(scene)
        except Exception as e:
            issue(lesson_label, scene_no, role, "STEP_ERROR", str(e)[:80])
            continue

        if not steps:
            if role not in ("hook",):
                issue(lesson_label, scene_no, role, "NO_STEPS", f"{scene.title!r}")
            continue

        s0 = steps[0]
        s6_key = next((k for k in ("gp","kc","mis","dbg","recap","how") if k in s0), None)

        # --- 4. Check S6 step content is lesson-specific ---
        if s6_key:
            d = s0[s6_key]
            if s6_key == "gp":
                step_labels = [st.get("label","") for st in d.get("steps",[])]
                # Steps should mention something from the lesson
                combined = " ".join(step_labels).lower()
                if not any(word in combined for word in lesson_topic.split()):
                    # Check if at least the narration was used
                    if not any(word in narr_low for word in lesson_topic.split()[:3]):
                        issue(lesson_label, scene_no, role, "GP_WRONG_TOPIC",
                              f"Steps don't mention lesson topic: {step_labels[:2]}")

                # Check for identical step lists across lessons
                fp = fingerprint(" ".join(step_labels))
                if fp in SEEN_CONTENT:
                    prev = SEEN_CONTENT[fp]
                    if prev[0] != lesson_label:
                        issue(lesson_label, scene_no, role, "DUPLICATE_GP_STEPS",
                              f"Same steps as {prev[0]} scene {prev[1]}")
                else:
                    SEEN_CONTENT[fp] = (lesson_label, scene_no)

            elif s6_key == "kc":
                question = d.get("question","")
                fp = fingerprint(question)
                if fp in SEEN_CONTENT:
                    prev = SEEN_CONTENT[fp]
                    if prev[0] != lesson_label:
                        issue(lesson_label, scene_no, role, "DUPLICATE_KC_QUESTION",
                              f"Same question as {prev[0]} scene {prev[1]}")
                else:
                    SEEN_CONTENT[fp] = (lesson_label, scene_no)
                # Question should reference lesson content
                if question and not any(w in question.lower() for w in narr_low.split()[:5]):
                    issue(lesson_label, scene_no, role, "KC_QUESTION_MISMATCH",
                          f"Question may not match lesson: {question[:60]!r}")

            elif s6_key == "recap":
                items = d.get("items",[])
                texts = [it.get("text","") for it in items]
                fp = fingerprint(" ".join(texts))
                if fp in SEEN_CONTENT:
                    prev = SEEN_CONTENT[fp]
                    if prev[0] != lesson_label:
                        issue(lesson_label, scene_no, role, "DUPLICATE_RECAP",
                              f"Same recap as {prev[0]} scene {prev[1]}")
                else:
                    SEEN_CONTENT[fp] = (lesson_label, scene_no)

            elif s6_key == "mis":
                wrong = d.get("wrong",{}).get("body","")
                fp = fingerprint(wrong)
                if fp in SEEN_CONTENT:
                    prev = SEEN_CONTENT[fp]
                    if prev[0] != lesson_label:
                        issue(lesson_label, scene_no, role, "DUPLICATE_MIS",
                              f"Same misconception as {prev[0]} scene {prev[1]}")
                else:
                    SEEN_CONTENT[fp] = (lesson_label, scene_no)

        # --- 5. Check teacher hints differ ---
        if s6_key == "gp":
            d = s0["gp"]
            for step_data in d.get("steps",[]):
                hints = step_data.get("hints",{})
                if hints:
                    hint_texts = list(hints.values())
                    if len(set(hint_texts)) == 1:
                        issue(lesson_label, scene_no, role, "IDENTICAL_HINTS",
                              f"All teacher hints are the same: {hint_texts[0][:50]!r}")

        # --- 6. Narration uniqueness across lessons ---
        narr_fp = fingerprint(narr[:100])
        if narr_fp in SEEN_CONTENT:
            prev = SEEN_CONTENT[narr_fp]
            if prev[0] != lesson_label:
                issue(lesson_label, scene_no, role, "DUPLICATE_NARRATION",
                      f"Same narration as {prev[0]} scene {prev[1]}: {narr[:60]!r}")
        else:
            SEEN_CONTENT[narr_fp] = (lesson_label, scene_no)

    return plan.scenes


# ── Run across the available lesson packs ──────────────────────────────────
print("=" * 70)
print("CROSS-LESSON CONTENT UNIQUENESS AUDIT")
print("=" * 70)

audited = 0
# Try the available lesson packs from recent jobs
job_dir = os.path.join(os.path.dirname(os.path.dirname(__file__)), "output", "jobs")
packs_found = []
if os.path.isdir(job_dir):
    for jid in sorted(os.listdir(job_dir)):
        pack_path = os.path.join(job_dir, jid, "lesson_pack.json")
        if os.path.exists(pack_path):
            packs_found.append((jid, pack_path))

# Also try curriculum lessons directly
try:
    from aivideo import curriculum
    _, lessons, _ = curriculum.library()
    # Pick a sample of 5 different lessons covering different topics
    sample_ids = ["L001", "L004", "L011", "L018", "L023"]
    for lid in sample_ids:
        if lid in lessons:
            row = lessons[lid]
            if row.get("manuscript_pack") or row.get("_manuscript_pack"):
                continue  # skip manuscript packs, use job packs for those
            # Build a minimal pack from the TSV row
            ts = row.get("teaching_script", {})
            if not ts:
                continue
            pack = {
                "lesson_id": lid,
                "title": row.get("title",""),
                "teaching_script": ts,
                "knowledge_check": row.get("knowledge_check",[]),
                "common_errors": row.get("common_errors",[]),
                "deliverable": row.get("deliverable",""),
            }
            print(f"\nAuditing curriculum lesson {lid}: {row.get('title','')[:50]}")
            scenes = audit_lesson(pack, lid)
            print(f"  → {len(scenes)} scenes audited")
            audited += 1
except Exception as e:
    print(f"Curriculum lessons unavailable: {e}")

# Audit job packs
for jid, pack_path in packs_found[:5]:
    try:
        pack = json.load(open(pack_path))
        lid = pack.get("lesson_id", jid[:8])
        title = pack.get("title","?")[:40]
        print(f"\nAuditing job {lid} ({jid[:8]}): {title}")
        scenes = audit_lesson(pack, f"{lid}@{jid[:8]}")
        print(f"  → {len(scenes)} scenes audited")
        audited += 1
    except Exception as e:
        print(f"  ERROR: {e}")

print(f"\n{'='*70}")
print(f"AUDITED: {audited} lessons   ISSUES: {len(ISSUES)}")
print("="*70)

if not ISSUES:
    print("\n✓ All content is unique and lesson-specific. No issues found.")
else:
    # Group by category
    by_cat = defaultdict(list)
    for iss in ISSUES:
        m = re.search(r"\] (\w+):", iss)
        cat = m.group(1) if m else "OTHER"
        by_cat[cat].append(iss)

    for cat, items in sorted(by_cat.items()):
        print(f"\n── {cat} ({len(items)}) ──")
        for iss in items[:10]:
            print(f"  • {iss}")
        if len(items) > 10:
            print(f"  ... and {len(items)-10} more")
