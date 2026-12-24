# Notebook-style learning workspace

The engine now uses one final `ScenePlan` as the source of truth for every
learning artifact. A completed video job automatically receives a
`learning_workspace/` directory. Curriculum lessons can create the same
workspace without rendering a video through:

```text
POST /api/curriculum/{lesson_id}/workspace
POST /api/jobs/{job_id}/workspace
```

The request has only three learning controls:

```json
{
  "learner_mode": "standard | show | listen | do | study",
  "teacher_style": "guide | coach | challenge",
  "difficulty": "easy | standard | hard"
}
```

The workspace contains:

- `index.html` — editable workspace overview;
- `learning_plan.json` — canonical concepts, explanations, checks, source
  references, and design provenance;
- `study_guide.html` and `study_guide.md`;
- `flashcards.html` and `flashcards.json`;
- `quiz.html` and `quiz.json`;
- `audio_script.txt` and, when a speech engine is available, `audio_overview.wav`;
- `visual_summary.json` and `visual_summary.png`;
- `infographic.png`;
- `slides.html` — editable slide-style cards;
- `workspace_manifest.json` — outputs, counts, and design-layer inventory.

The HTML artifacts use `contenteditable` fields and provide a “Save edited
copy” action. The v28 design stage remains available at `/design-stage-v28`.

Design responsibilities remain separate:

```text
v41                    exact authored lesson visual
general_subject_v26   subject-themed reusable lesson scene
general_basic_v26     generic reusable lesson scene
v28                    generated scene, cards, diagrams, slides, and artifacts
```

The video can mix those layers scene by scene. Audio, study guides,
flashcards, quizzes, summaries, and slides use the same canonical concepts;
they do not incorrectly reuse a desktop-player HTML file as a study card.

Non-lesson source jobs use the same system automatically after their job
finishes. This keeps curriculum lessons, uploaded manuscripts, and ordinary
pasted source text on the same artifact contract.
