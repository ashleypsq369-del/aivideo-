"""Deep extraction from v18 — get the template JS registrations and all dz-frame templates."""
import re

with open('C:/Users/User/Downloads/ai_studio_designs_v18.html', encoding='utf-8') as f:
    content = f.read()

lines = content.splitlines()

# 1. Find where the dz-frame templates are registered in the T() / B() / TPL_MAP system
print('=== T() REGISTRATIONS FOR d-XX DESIGNS ===')
for i, line in enumerate(lines):
    # Look for T( or B( calls that reference d01..d66
    if re.search(r'T\("d\d+"|B\("d\d+"|TPL_MAP\["d\d+', line):
        print(f'{i}: {line[:160]}')

# 2. Find the DZ_TEMPLATES section (how dz-frame templates are instantiated at runtime)
print('\n=== DZ / DESIGN TEMPLATE PLAY MECHANISM ===')
for i, line in enumerate(lines):
    if 'dz-frame' in line or 'data-design' in line or 'playDesign' in line or 'design-stage' in line:
        if 'function' in line or 'onclick' in line or '= function' in line:
            print(f'{i}: {line[:160]}')

# 3. Sample 3 consecutive T() calls to understand the pattern
print('\n=== SAMPLE T() / B() REGISTRATION PATTERN ===')
in_tpl_section = False
count = 0
for i, line in enumerate(lines):
    if 'T("http-cycle"' in line or 'T("d01"' in line or 'T("venv"' in line or 'T("join-venn"' in line:
        for j in range(max(0,i-1), min(len(lines),i+8)):
            print(f'{j}: {lines[j][:160]}')
        print('---')
        count += 1
        if count >= 3:
            break

# 4. How does the lesson player render a dz-frame template at lesson play time?
print('\n=== RENDER / INSTANTIATE TEMPLATE AT PLAY TIME ===')
for i, line in enumerate(lines):
    if 'cloneNode' in line or 'importNode' in line or '.content' in line:
        print(f'{i}: {line[:160]}')

# 5. The scene object structure — how does a scene reference a template?
print('\n=== SCENE tpl FIELD USAGE ===')
for i, line in enumerate(lines):
    if '"tpl"' in line or "'tpl'" in line or 'scene.tpl' in line or 's.tpl' in line:
        print(f'{i}: {line[:160]}')

# 6. What lesson JSON looks like for a d-xx scene
print('\n=== SAMPLE CL01/CL02 LESSON JSON STRUCTURE ===')
for i, line in enumerate(lines):
    if 'tpl:"d0' in line or '"tpl":"d' in line or "tpl:'d" in line:
        print(f'{i}: {line[:160]}')
        if i > 10: break
