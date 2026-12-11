"""Extract all template blocks from v18 and find integration points."""
import re

with open('C:/Users/User/Downloads/ai_studio_designs_v18.html', encoding='utf-8') as f:
    content = f.read()

# Find the TEMPLATE_STUDIO section and the existing TPL_MAP / B() code
# Check where new templates should be injected vs where B() boards register
print('=== LOOKING FOR TEMPLATE REGISTRATION SECTION ===')
lines = content.splitlines()
for i, line in enumerate(lines):
    if 'TPL_MAP' in line or 'T(' in line or 'function T(' in line:
        print(f'{i}: {line[:120]}')
        break

print('\n=== LOOKING FOR WHERE TEMPLATES ARE LOADED ===')
for i, line in enumerate(lines):
    if 'tiles' in line.lower() and ('template' in line.lower() or 'load' in line.lower()):
        print(f'{i}: {line[:120]}')

print('\n=== SAMPLE: d-45 OWASP template content ===')
# Extract the d45 template
d45_match = re.search(r'<template id="d45">(.*?)</template>', content, re.DOTALL)
if d45_match:
    d45_text = d45_match.group(1)
    print('d45 template length:', len(d45_text))
    print('First 300 chars:', d45_text[:300])

print('\n=== SAMPLE: d-01 HTTP cycle template ===')
d01_match = re.search(r'<template id="d01">(.*?)</template>', content, re.DOTALL)
if d01_match:
    d01_text = d01_match.group(1)
    print('d01 template length:', len(d01_text))
    print('First 300 chars:', d01_text[:300])

print('\n=== HOW TEMPLATES ARE PLAYED (find the play/render function) ===')
for i, line in enumerate(lines):
    if 'playTemplate' in line or 'renderTemplate' in line or 'setL(' in line:
        print(f'{i}: {line[:120]}')

print('\n=== WHERE THE TEMPLATE LIST IS REGISTERED ===')
for i, line in enumerate(lines):
    if 'TPL_MAP[' in line or 'registerTemplate' in line or 'addTemplate' in line:
        print(f'{i}: {line[:120]}')
        if i > 10: break
