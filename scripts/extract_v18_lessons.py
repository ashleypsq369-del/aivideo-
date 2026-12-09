"""Extract lesson JSONs and dz template render logic from v18."""
import re, json

with open('C:/Users/User/Downloads/ai_studio_designs_v18.html', encoding='utf-8') as f:
    content = f.read()

lines = content.splitlines()

# 1. Find the CL01..CL06 lesson JSON blocks that use dz templates
print('=== CL01 LESSON JSON SCENES (around line 2330) ===')
for i in range(2328, min(len(lines), 2360)):
    print(f'{i}: {lines[i][:200]}')

print('\n=== CL02 LESSON JSON SCENES ===')
for i in range(3410, min(len(lines), 3470)):
    print(f'{i}: {lines[i][:200]}')

# 2. How the dz template render loop works (around line 3361)
print('\n=== DZ RENDER LOOP (3355-3380) ===')
for i in range(3355, min(len(lines), 3385)):
    print(f'{i}: {lines[i][:200]}')

# 3. Find the play() function to understand scene rendering
print('\n=== play() FUNCTION ===')
for i, line in enumerate(lines):
    if 'function play(' in line:
        for j in range(i, min(len(lines), i+30)):
            print(f'{j}: {lines[j][:200]}')
        break

# 4. Find how dz-frame scenes are rendered vs lb/wb scenes
print('\n=== SCENE RENDER DISPATCH ===')
for i, line in enumerate(lines):
    if 'dz-frame' in line and ('show' in line.lower() or 'render' in line.lower() or 'play' in line.lower()):
        print(f'{i}: {line[:200]}')

# 5. The lesson_studio.html in the engine — how scenes are dispatched
# Look for how the existing studio handles "hero" scenes
print('\n=== HOW ENGINE lesson_studio HANDLES tpl SCENES ===')
for i, line in enumerate(lines):
    if ('setL' in line or 'hero' in line) and 'tpl' in line.lower():
        print(f'{i}: {line[:200]}')
