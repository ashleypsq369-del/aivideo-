content = open("lesson_studio.html", encoding="utf-8").read()
kick_div = 'id="kick"'
cs_templates = "var CS={def:"
print(f"File size: {len(content):,} chars")
print(f"Has S6 engine (var S6=): {'var S6=' in content}")
print(f"Has DZ.register calls: {'DZ.register' in content}")
print(f"Has design-stage CSS: {'design-stage' in content}")
print(f"Has original setL: {'function setL(l)' in content}")
print(f"Has original kick div: {kick_div in content}")
print(f"Has original CS templates: {cs_templates in content}")
print(f"Has WB.bm definition: {'WB.bm=' in content}")
print()
print("First 300 chars:")
print(content[:300])
