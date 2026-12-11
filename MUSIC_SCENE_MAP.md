# Music scene map

This map describes the scene-role plan for the latest L001 scene plan
(`output/jobs/6fcdb3b463/scene_plan.json`). The job stopped during capture, so
it does not yet contain a completed final mixed audio track. The regenerated
lesson now uses the downloaded, licensed stock library described in
`aivideo/assets/music/stock_manifest.json`.

## Important behavior

The renderer creates one continuous bed assembled from varied licensed tracks,
not 21 unrelated songs and not one short loop repeated everywhere. Each scene
gets a selected section, with crossfades and narration-safe volume. Track
selection is deterministic from the scene role, title, and index, so adjacent
scenes vary without random changes between regenerations.

Default generation (`teacher_id` omitted, auditory learner):

- Stock source: Mixkit artist-created ambient tracks under the Mixkit Stock
  Music License.
- Learner texture: **Auditory** — music is kept below narration.
- Knowledge-check and recall scenes are silent so the learner can think.
- The old three-note procedural motif is not layered over the stock tracks.
- The narration remains dominant; music is mixed underneath it.

## L001 — scene-by-scene plan

| Scene | Role | Title | Selected stock track |
|---:|---|---|---|
| 1 | hook | How the Web Works, VS Code, Files & Terminal | Forest Mist Whispers |
| 2 | explain | browser/server mental model | Nature Meditation |
| 3 | explain | VS Code interface | Meditation |
| 4 | explain | folders and files | Nature Meditation |
| 5 | explain | pwd and ls | Meditation |
| 6 | worked_example | Instructor demonstration: overview | Sonor #2 |
| 7 | worked_example | Command: mkdir codelaunch-site | Smooth Meditation |
| 8 | worked_example | Command: cd codelaunch-site | Sonor #2 |
| 9 | worked_example | Command: touch index.html style.css script.js | Smooth Meditation |
| 10 | worked_example | Command: pwd | Nature Meditation |
| 11 | worked_example | Command: ls | Sonor #2 |
| 12 | guided_practice | Step 1: Open the starter project | Nature Meditation |
| 13 | guided_practice | Step 2: Implement a smaller parallel change | Smooth Meditation |
| 14 | guided_practice | Step 3: Run or render the project | Forest Mist Whispers |
| 15 | guided_practice | Step 4: Extend the change | Smooth Meditation |
| 16 | guided_practice | Step 5: Explain the completed change | Nature Meditation |
| 17 | misconception | Debugging: show the failure | Relaxation 07 |
| 18 | misconception | Debugging: inspect evidence | Feedback Dreams |
| 19 | misconception | Debugging: fix and verify | Relaxation 07 |
| 20 | knowledge_check | Part F — Check for understanding | **Silence** |
| 21 | recap | Independent task — attempt before solution | Relaxation 07 |

## Transition motifs

These are short plucked cues layered on top of the continuous bed:

1. **Opening cue:** at 0 seconds — D, F-sharp, A, C-sharp.
2. **Practice cue:** at the first guided-practice start — A, C-sharp, D.
3. **Closing cue:** 1.8 seconds before the lesson ends — A, F-sharp, D.

## Other teacher variants

| Teacher | Musical character |
|---|---|
| Guide | Warm C-major pad, 60 BPM |
| Mapper | Structured D-minor arpeggios, 72 BPM |
| Challenger | Open-fifth tension pad, 66 BPM |
| Coach | Bright A-major pentatonic pulse, 90 BPM |
| Storyteller | Unhurried Dorian modal melody, 56 BPM |

The same scene-role energy map is applied to each teacher variant. Learner
style then changes texture density: visual sparse, auditory lush, kinesthetic
rhythmic, and reading minimal.
