# Architecture Decisions

Decisions made during implementation, with reasoning. Append new entries chronologically.

---

## 2026-11-26 — M0 Hygiene

**D001 — SQLite for job persistence (upgrade path to Postgres)**
*Decision:* Use SQLite via SQLAlchemy as the job store, replacing the in-memory dict.
*Reason:* Server restarts were losing all jobs. SQLite requires zero extra infrastructure on a developer machine. SQLAlchemy means swapping to Postgres later is a one-line config change.
*Trade-off:* SQLite has limited concurrent write performance; acceptable for a single-machine Studio. Switch to Postgres before multi-user deployment.

**D002 — Port 8080 as default**
*Decision:* Default server port changed from 8000 to 8080.
*Reason:* Port 8000 is occupied by another service (Aura Care API) on the developer machine.

**D003 — Kokoro as production TTS, never mock in production**
*Decision:* `AIVIDEO_TTS_ENGINE=kokoro` is the production default. The mock/test-tone engine is restricted to `engine="mock"` in test code only.
*Reason:* The mock produces unrecognisable robot clicks. Kokoro-82M (Apache 2.0) produces warm, natural speech suitable for educational video.
*Fallback chain:* Kokoro → eSpeak → abort with clear error. eSpeak is GPL so cannot be shipped in proprietary builds; always try Kokoro first.

**D004 — Slide layout: 55% text left, 45% diagram right, no overlap**
*Decision:* Bullet scenes render text in the left 1040px and diagrams in the right 860px (x=1022). Text bullets are constrained to max 920px wide.
*Reason:* The previous layout clipped text and let the diagram overlap bullet cards. The guide requires "nothing clipped or overlapping".

**D005 — Visual types capped at 14 (from the guide's decision table)**
*Decision:* `visual_chooser.py` maps content shape to exactly one of 14 visual types from the guide. The slides and animator only implement these types.
*Reason:* Unlimited visual types create inconsistency. A fixed vocabulary with trusted renderers is more reliable.

**D006 — One file per commit, push after each**
*Decision:* Follow the guide strictly: create or change one file, run its test/smoke check, commit, push.
*Reason:* Keeps the history bisectable and prevents silent batching of unrelated failures.

---

## To be recorded as implemented

- D007 — LLM wrapper design (M1)
- D008 — Analogy generation strategy (M2)
- D009 — Storyboard validation approach (M3)
- D010 — Caption alignment method (M4)

## Narration and measurement

Production synthesis surfaces speech engine failures. Explicit mock narration is
available with AIVIDEO_ENV=test for offline tests. The final joined MP4 uses
two-pass loudness normalization at -16.5 LUFS and -1.5 dBTP, with the encoded
video copied through. Baseline and reference measurements are stored under
eval/. A non-tonal result is reported as unverified until transcription runs.

Remotion deployment and licence selection remain open.

## Update archive integration

The current local Studio workspace is the integration target. The archive's
older application snapshot and Git metadata are unsuitable for replacing the
existing local renderer, course import, and video library.

Studio preserves completed MP4s for review when a quality check fails. It
records stage results in SQLite and includes the checks in the downloadable
quality report. Strict mode stops on a tracked fallback. Strong offline
speech verification requires an installed faster-whisper model and uses the
configured model directory. Signal analysis alone cannot confirm speech.

Basic and Local planner modes keep analysis offline. Studio selects the
configured local model when it is reachable and otherwise offers Basic.
Hosted planning requires explicit selection, even if a key is configured.
Model failures are reported with their original planner error.

The main generator validates and writes `lesson_spec.json` after lesson and
visual planning. It then builds the editable scene plan and timeline from that
handoff. Scene IDs and exact source references are retained through rendering.
The teaching report distinguishes these mechanical checks from a semantic
grounding review or an LLM judge, which are separate work.

## Teacher pilot

Studio exposes all five teacher profiles. Guide and Challenger remain the
proposed first comparison with a single strong default. The profile supplies
delivery instructions, voice defaults, visual tokens, and recall pauses. A
practice attempt can be saved in the browser and exported as a local file.
Model recall prompts use self-assessment and report it separately from scored
questions. No learning benefit has been measured.

- **OPEN** Pilot scope, participant consent and study protocol.
- **OPEN** Teacher names and wording for a production release.
- **OPEN** Voice licensing and support for languages beyond English.
- **OPEN** Reminder delivery channels and consent.
- **OPEN** Hero illustration model and distribution licence.
- **OPEN** Whether instructors can see learner progress.
