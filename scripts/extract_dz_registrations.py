"""Extract all DZ.register() calls and build the mapping table."""
import re, json

with open('C:/Users/User/Downloads/ai_studio_designs_v18.html', encoding='utf-8') as f:
    content = f.read()

# Find all DZ.register({...}) blocks
registrations = re.findall(r'DZ\.register\((\{.*?\})\);', content, re.DOTALL)
print(f'Found {len(registrations)} DZ.register() calls\n')

for raw in registrations:
    try:
        data = json.loads(raw)
        print(f'ID: {data["id"]}')
        print(f'  Name: {data.get("name","")}')
        print(f'  Lessons: {data.get("lessons",[])}')
        slots = data.get('slots', {})
        print(f'  Slots: {list(slots.keys())}')
        beats = data.get('beats', [])
        print(f'  Beats: {len(beats)}')
        if beats:
            print(f'  Beat[0] say: {beats[0].get("say","")[:80]}')
        print()
    except Exception as e:
        print(f'  PARSE ERROR: {e}')
        print(f'  Raw (first 100): {raw[:100]}')
        print()
