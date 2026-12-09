import json, sys
job = sys.argv[1] if len(sys.argv) > 1 else "output/jobs/703b67ec55"
pack = json.load(open(f"{job}/lesson_pack.json"))
ts = pack.get("teaching_script", {})

print("LESSON:", pack.get("lesson_id"), pack.get("title"))
print("COURSE:", pack.get("course"))
print()

for key, val in ts.items():
    if isinstance(val, list):
        print(f"[{key}] ({len(val)} items):")
        for item in val[:3]:
            if isinstance(item, dict):
                n = item.get("name", "?")
                d = str(item.get("definition", ""))[:80]
                print(f"  {n!r}: {d!r}")
    elif isinstance(val, dict):
        code = str(val.get("code", ""))[:80]
        language = val.get("language", "")
        print(f"[{key}] language={language!r} code={code!r}")
    else:
        print(f"[{key}]: {str(val)[:80]!r}")
    print()

# Also check common_errors and knowledge_check
for key in ("common_errors", "knowledge_check", "independent_task"):
    val = pack.get(key, [])
    if isinstance(val, list):
        print(f"[{key}] ({len(val)} items)")
        for item in val[:2]:
            if isinstance(item, dict):
                print(f"  {str(item)[:100]!r}")
    elif val:
        print(f"[{key}]: {str(val)[:100]!r}")
