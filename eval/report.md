# Lesson video evaluation

This report contains historical measurements from individual renders. These
samples are not a passing regression suite. The current, machine-readable
delivery gates are in `quality_gates.json`; evaluate a completed job with:

```powershell
python scripts/evaluate_jobs.py output/jobs/<job-folder> --output output/jobs/<job-folder>/evaluation.json
```

The command fails if media measurements or authoring QA evidence are missing or
outside the gates. Add representative lesson and non-lesson jobs to the review
set before changing quality thresholds.

## Current design review result

The saved design review at
`output/previews/design_playground/runs/final_engine_expanded/review_report.json`
passes `scripts/evaluate_design_review.py`: 11 rendered examples, 7 distinct
routes, both engine-only and library-guided modes, and no reported compiler,
HTML, stable-ID, missing-frame, or blank-frame failures. This checks technical
completeness and visible output presence; it is not an automated artistic
quality score.

## Existing L002 delivery result

The current media evaluator was run against the saved L002 job. It correctly
fails: QA score 0.80, integrated loudness -13.5 LUFS, true peak +0.1 dBTP,
silence share 0.0022, and speech unverified. The saved result is in that job's
`evaluation.json`. These findings still need correction in the renderer before
that job meets the delivery gates.

The draft uses the existing static renderer and offline Windows speech supplied
by a test harness. The analyzer samples visual change at 2 fps with a
0.02 threshold and measures silence at -45 dB for gaps of at least 0.7 s.

| Metric | Lesson 1 | Lesson 3 | New malaria draft | Evolution reference | History reference | Target |
| --- | ---: | ---: | ---: | ---: | ---: | --- |
| Duration (s) | 34.6 | 43.1 | 56.8 | 348.3 | 456.2 | n/a |
| Integrated loudness (LUFS) | -38.8 | -20.2 | -17.3 | -19.0 | -19.4 | -19 to -16 |
| Loudness range (LU) | 0.6 | 3.0 | 2.8 | 3.7 | 4.0 | 2 to 6 |
| True peak (dBTP) | -22.7 | -5.8 | -1.5 | -0.1 | -1.4 | <= -1 |
| Hard cuts per minute | 1.7 | 1.4 | 0.0 | 2.9 | 1.6 | >= 2 |
| Visual changes per minute | 12.1 | 12.5 | 6.3 | 2.9 | 2.8 | >= 15 meaningful changes |
| Longest still interval (s) | 8.5 | 10.0 | 16.8 | 34.0 | 43.5 | <= 8 |
| Silence (%) | 0.0 | 29.6 | 25.9 | 5.5 | 6.1 | 4 to 12 |
| Dominant tone energy (%) | 66.7 | 10.5 | 1.6 | 23.3 | 7.7 | <= 30 |

Missed numeric targets were hard cut frequency, visual change frequency, longest still interval, silence share.

Lesson 1 was flagged as a tone. The offline draft passed the tone check.
Whisper transcription and word alignment were not run. Kokoro reported
insufficient disk space for its model download. The Remotion toolchain,
animated scene library, and frame bounds acceptance checks remain pending.

## Sampled draft frames

The six frames are sampled at 60% of each selected scene. They cover every
scene type used in this draft, with a second sample from a repeated type.

- [title: Malaria](../output/fix-draft/frames/scene-1.jpg)
- [bullets: Malaria](../output/fix-draft/frames/scene-2.jpg)
- [quiz: Knowledge Check](../output/fix-draft/frames/scene-3.jpg)
- [flashcard: Flashcards](../output/fix-draft/frames/scene-4.jpg)
- [summary: Summary](../output/fix-draft/frames/scene-5.jpg)
- [bullets: Sleeping under insecticide treated bed nets reduces infection](../output/fix-draft/frames/scene-6.jpg)
