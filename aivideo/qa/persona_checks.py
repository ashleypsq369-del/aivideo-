"""Mechanical teacher checks. Learning outcomes require learner evidence."""
import re


def contrast_ratio(first, second):
    def luminance(color):
        channels = [int(color[i:i + 2], 16) / 255 for i in (1, 3, 5)]
        rgb = [value / 12.92 if value <= .04045 else ((value + .055) / 1.055) ** 2.4
               for value in channels]
        return sum(value * weight for value, weight in zip(rgb, (.2126, .7152, .0722)))

    low, high = sorted((luminance(first), luminance(second)))
    return (high + .05) / (low + .05)


def persona_checks(teacher, plan, timeline):
    sentences = [part.split() for scene in plan.scenes[1:]
                 if scene.kind not in ("quiz", "flashcard")
                 for part in re.split(r"[.!?]+", scene.narration) if part.strip()]
    average = round(sum(map(len, sentences)) / max(1, len(sentences)), 1)
    seconds = sum(entry["duration"] - (entry.get("recall_pause_seconds") or 0) for entry in timeline)
    words = sum(len(entry["narration"].split()) for entry in timeline)
    wpm = round(words * 60 / seconds) if seconds > 0 else 0
    low, high = teacher.voice.wpm_target
    tokens = teacher.visual.tokens
    ratio = round(contrast_ratio(tokens.text, tokens.background), 2)
    return [
        {"check": "average_sentence_length", "value": average,
         "pass": 0 < average <= teacher.narration.sentence_max_words},
        {"check": "estimated_pace_wpm", "value": wpm, "pass": low <= wpm <= high},
        {"check": "profile_text_contrast", "value": ratio, "pass": ratio >= 4.5},
    ]
