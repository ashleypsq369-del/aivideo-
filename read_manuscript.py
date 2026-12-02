"""Print every section of L001 to understand the full content."""
from aivideo.manuscript_ingest import parse_manuscript
import json

pack = parse_manuscript(
    r"C:\Users\User\Downloads\boame\Mayoba_CodeLaunch_130_Full_Lesson_Manuscripts_v1.0"
    r"\CL01_Web_Development_Foundations\L001_How_the_Web_Works_VS_Code_Files_Terminal.docx"
)

print("=== LESSON FLOW (Suggested time allocations) ===")
for seg in pack["lesson_flow"]:
    name = seg["segment"]
    time = seg["suggested_time"]
    ev = seg["evidence"]
    print(f"  {name:40s} {time:12s} | {ev[:70]}")

print()
print("=== PRODUCTION CUES (Section 12 rules) ===")
for k, v in pack["production_cues"].items():
    print(f"  {k}:")
    print(f"    {v}")

print()
print("=== PART A - Opening narration ===")
for p in pack["teaching_script"]["part_a_opening"]:
    print(f"  {p[:120]}")

print()
print("=== PART B - Concepts ===")
for c in pack["teaching_script"]["part_b_concepts"]:
    print(f"  CONCEPT: {c['name']}")
    print(f"    definition: {c['definition'][:120]}")
    print(f"    prompt: {c.get('instructor_prompt','')[:80]}")

print()
print("=== PART C - Demo ===")
demo = pack["teaching_script"]["part_c_demo"]
print(f"  language: {demo['language']}")
print(f"  code:\n{demo['code']}")
print("  context:")
for ctx in demo["context"]:
    print(f"    {ctx[:120]}")

print()
print("=== PART D - Guided practice ===")
for i, s in enumerate(pack["teaching_script"]["part_d_guided"], 1):
    print(f"  {i}. {s[:100]}")

print()
print("=== PART E - Debugging lab ===")
e = pack["teaching_script"]["part_e_debug"]
print(f"  scenario: {e['scenario'][:200]}")
print(f"  record fields: {e['record_fields']}")

print()
print("=== PART F - Check for understanding ===")
print(f"  {pack['teaching_script']['part_f_check'][:200]}")

print()
print("=== KNOWLEDGE CHECK (Section 10) ===")
for q in pack["knowledge_check"]:
    print(f"  Q: {q['question'][:100]}")
    print(f"  A: {q['answer'][:100]}")

print()
print("=== GLOSSARY (Section 11) ===")
for g in pack["glossary"]:
    print(f"  {g['term']}: {g['definition'][:80]}")

print()
print("=== COMMON ERRORS (Section 9) ===")
for e in pack["common_errors"]:
    print(f"  ERR: {e['error'][:80]}")
    print(f"  RSP: {e['response'][:80]}")

print()
print("=== REVIEW CHECKLIST (Section 7) ===")
for item in pack["review_checklist"]:
    print(f"  - {item[:100]}")

print()
print("=== LEARNING OUTCOMES (Section 2) ===")
for o in pack["learning_outcomes"]:
    print(f"  - {o[:100]}")

print()
print("=== LESSON PURPOSE (Section 1) ===")
print(pack["lesson_purpose"][:400])
