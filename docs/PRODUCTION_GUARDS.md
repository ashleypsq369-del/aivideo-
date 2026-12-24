# Production safeguards

## Privacy and uploaded content

- Studio document endpoints accept at most 8,000,000 bytes. Reads stop after the
  first byte beyond the limit.
- ZIP-based Office documents and lesson archives are inspected in memory. The
  validator rejects traversal paths, duplicate paths, symbolic links, excessive
  entry counts, entries larger than 32 MB, archives expanding past 256 MB, and
  extreme compression ratios. It does not extract uploaded archives to disk.
- Source files and job requests are retained locally in the configured Studio
  output directory and SQLite database so interrupted jobs can resume. Deleting
  a job removes its job record and job folder.
- Source content is not sent to a hosted planner by default. Hosted planning
  requires an explicit cloud planner selection or `use_claude=true` together
  with a configured provider key. Local planning and render paths remain local.
- Narration text is sent to Microsoft's service only if the operator explicitly
  sets `AIVIDEO_TTS_ENGINE=edge_tts`. Kokoro and eSpeak run locally.
- The Studio does not claim encryption at rest. Protect the Windows account and
  the `output` directory using the machine's normal access controls.

## Runtime and cost controls

| Control | Default | Environment override |
| --- | ---: | --- |
| One hosted LLM request timeout | 90 seconds | `AIVIDEO_LLM_TIMEOUT_SECONDS` (5 to 300) |
| Per-job wall-clock budget | 4 hours | `AIVIDEO_JOB_TIMEOUT_SECONDS` (0 disables) |
| Studio process resident memory ceiling checked at render checkpoints | 8192 MB | `AIVIDEO_JOB_MEMORY_MB` (0 disables) |
| Hosted LLM recorded spend ceiling | USD 2.00 per worker context | `MAX_JOB_COST_USD` |

Runtime and memory checks are cooperative: they run at render checkpoints. A
single blocking native operation can continue until it returns. Hosted provider
calls have their own hard timeout. Memory checks use the Studio process RSS and
therefore account for the one-render-at-a-time worker model, rather than
attributing allocations to an individual Python thread.

## Compatibility

SQLite schema migrations are recorded in `schema_migrations`. New jobs record
the job request and design contract versions. Older rows default to legacy
version 1 and continue through the compatibility parser. Scene checkpoints
retain their own format version and are not discarded during ordinary retries.

## Evaluation

`eval/quality_gates.json` is the machine-readable delivery contract.
`python scripts/evaluate_jobs.py output/jobs/<job-folder>` evaluates a completed
job; it exits nonzero if delivery requirements fail. Use `--allow-degraded` only
to collect a diagnostic report. Current gates require verified speech, media
levels, silence range, minimum resolution and frame rate, plus error-free
generated-scene reports. A gate failure is evidence to review the job, not an
automatic claim that the source lesson itself is wrong.

Design reviews use `eval/design_quality_gates.json` and
`python scripts/evaluate_design_review.py <review_report.json>`. They check route
variety, both engine-only and library-guided examples, stable IDs, HTML output,
and nonblank rendered frames.
