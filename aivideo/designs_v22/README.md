# CodeLaunch v22 design modules

The complete Studio library contains 186 selectable templates. The engine-facing inventory is `studio_library.json`, and the readable list is `STUDIO_LIBRARY.md`.

- 64 CodeLaunch scene designs are actual standalone HTML fragments in `templates/`, with matching CSS in `styles/`.
- 122 Studio templates are runtime generators. They are intentionally kept in the shared browser runtime `aivideo/design_stage_modular.html` because their HTML is produced by `make(data)` functions and shared animation helpers, rather than stored as static `<template>` elements.

Use a template's canonical `id` with `TPL_MAP[id]` in the browser runtime. For the 64 scene designs, use `DesignRuntime.mount(id, fills)` when the lesson uses the visual-design route. `legacy_id` values such as `d-01` are compatibility aliases only.

The original Studio HTML remains unchanged at `C:\Users\User\Downloads\ai_studio_designs_v22.html`.
