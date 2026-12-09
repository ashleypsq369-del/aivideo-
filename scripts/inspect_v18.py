"""Inspect v18 HTML — find templates, B() boards, and new designs."""
import re, sys

with open('C:/Users/User/Downloads/ai_studio_designs_v18.html', encoding='utf-8') as f:
    content = f.read()

lines = content.splitlines()
print('Total lines:', len(lines))
print('Total size:', len(content), 'bytes')

# Find all <template id="...">
templates = re.findall(r'<template\s+id=["\']([^"\']+)["\']', content)
print('\nTemplate IDs found:', len(templates))
for t in sorted(templates):
    print(' ', t)

# Find B(...) board definitions
boards = re.findall(r'B\("([^"]+)"', content)
print('\nB() boards found:', len(boards))
for b in sorted(boards):
    print(' ', b)

# Find the new design IDs (d-01 through d-63, add-1, add-2)
new_ids = re.findall(r'data-design=["\']([^"\']+)["\']', content)
print('\ndata-design IDs found:', len(new_ids))
for n in sorted(set(new_ids)):
    print(' ', n)

# Check if the new templates are inside lesson_studio or separate
in_studio = 'B("venv-bubble"' in content or 'add-1' in content or 'add1' in content
print('\nNew ADD-1 template present:', 'add1' in content.lower() or 'venv-bubble' in content)
print('New ADD-2 template present:', 'add2' in content.lower() or 'join-venn' in content)
print('D-45 OWASP radial present:', 'd-45' in content or 'd45' in content.lower())
