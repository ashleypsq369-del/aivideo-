# Lesson script audit

Date: 2026-12-10

## Scope

The audit rebuilt every `curriculum/generated_lessons/L*.json` file through the
same manuscript-first path used for production:

`lesson JSON -> authored scene plan -> learner voice -> editable desktop steps -> v18 pack`

It did not inspect a hard-coded sample. It processed all 130 lessons.

## Results

| Check | Result |
|---|---:|
| Lessons read | 130 |
| Scenes rebuilt | 1,216 |
| Scenes with missing narration | 0 |
| Scenes containing teacher/production meta language | 0 |
| Scenes with duplicate sentences | 0 |
| Scenes that failed native packing | 0 |
| Authored narration beats missing from the packed visual payload | 0 |
| Standard lesson-specific knowledge checks | 129 |

Lesson 2 uses its authored HTML workshop checkpoints instead of the generic
knowledge-check card. It still has retrieval, prediction, debugging evidence,
and independent-build checks.

## Teaching quality

The scripts are now learner-facing teaching scripts, not a reading of the
manuscript. Each authored scene keeps its lesson-specific explanation and adds
an appropriate bridge such as “let’s compare”, “let’s test the idea”, or “your
turn”. Worked examples state the action and the observable evidence that proves
the result. Knowledge checks ask lesson-specific questions and supply a useful
answer/evidence bridge in the narration.

Two short scenes are intentional and complete rather than clipped:

- Lesson 3’s 22-word roadmap names the four concepts in order.
- Lesson 68’s 24-word opening states the concrete CRUD deliverable.

The short deployment worked example was expanded to explain the build-time vs
runtime distinction and the smoke-test evidence a learner should inspect.

## Visual/content fixes included

- A CRUD resource example can no longer be routed to the unrelated SQL result
  grid because of connector words such as “from”.
- Lesson 2 no longer renders two duplicate title cards; its prediction hook is
  folded into the single opening scene.
- S6 payloads are materialized into editable v18 cards instead of blank beats.
- Long card rows and objective text are preserved; they are not character-cut
  before rendering.
- Every authored narration sentence is represented by a packed beat, so the
  voice does not continue over a frozen or blank visual.

Existing MP4s are not rewritten by these code changes. Regenerate the lesson
videos to apply the corrected scripts, routing, and composition behavior.
