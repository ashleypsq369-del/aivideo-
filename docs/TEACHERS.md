# Studio teacher integration

Studio offers Guide, Mapper, Challenger, Coach and Storyteller. Each profile
under aivideo/teacher/personas has its own local voice defaults, delivery
preferences, visual tokens and review schedule. The model planners receive
the shared constitution and the selected teacher prompt. Basic mode uses
deterministic lesson rules and a teacher opening. User-selected voice and
visual style take precedence over teacher defaults.

The player presents scored choices when supplied by the lesson and
self-assessed prediction and reveal when the lesson contains a recall scene.
It keeps the first attempt for scoring and offers feedback, retry, replay,
pace controls and delayed review. Progress stays in the browser unless the
learner explicitly exports or imports a handoff file. Handoff evidence can
inform a new teacher's plan. Coach fits scheduled dates to a supplied deadline.

## Video settings verified in the code path

| Setting | Job behavior |
| --- | --- |
| Format and length | Passed into planning. The CPU planner uses distinct outlines for critique and debate. Length controls scene selection, with duration determined by narration. |
| Focus and audience | Passed to model planners and stored in the lesson specification. Basic has limited focus support. |
| Voice and teacher | An explicitly selected Kokoro voice takes precedence. Otherwise the teacher supplies the voice and speaking speed. |
| Visual style | Reaches rendered teaching frames, compositions and procedural cover palettes. Some custom illustrations retain their original colors. |
| Render quality | Draft uses stills, Standard animates and Cinematic adds transitions where supported. |
| Reduced motion | Uses still frames and skips locally generated opening video. |
| Smaller video | Optionally generates a 480p playback copy. |
| Research | Available in explicit Cloud mode only. |
| Captions | English captions are selected when a VTT file is available. |

## Evaluation

Mechanical checks include profile contrast, spoken sentence length and
estimated pace. These are diagnostic alongside the existing lesson and
media checks. Semantic verification of all claims, rendered text metrics,
specialized interactions, measured learner outcomes and a consented
Guide/Challenger comparison with a strong default remain open.
