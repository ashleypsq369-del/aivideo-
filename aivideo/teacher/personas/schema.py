from typing import Annotated, Literal

from pydantic import BaseModel, ConfigDict, Field, model_validator

TeacherId = Literal["guide", "mapper", "challenger", "coach", "storyteller"]
Level = Literal["low", "medium", "high"]
Color = Annotated[str, Field(pattern=r"^#[0-9a-fA-F]{6}$")]
Positive = Annotated[int, Field(gt=0)]


class ProfileModel(BaseModel):
    model_config = ConfigDict(extra="forbid", frozen=True)


class Voice(ProfileModel):
    tts_voice: Literal["af_heart", "bf_emma", "am_michael", "bm_george"]
    speed: float = Field(ge=.75, le=1.25)
    pause_scale: float = Field(gt=0)
    wpm_target: tuple[Positive, Positive]


class Narration(ProfileModel):
    sentence_max_words: Positive
    person: Literal["we", "you", "neutral"]
    vocabulary: Literal["plain", "standard", "technical"]
    readability_max_grade: Positive
    question_rate: Level
    encouragement: Level
    humor: Literal["none", "light"]
    signature_moves: tuple[str, ...]
    never: tuple[str, ...]


class Teaching(ProfileModel):
    step_size: Literal["small", "normal", "large"]
    scaffolding: Literal["full_then_fade", "partial", "problem_first"]
    structure: Literal["bottom_up", "top_down", "map_first", "story_first"]
    recall_every_chunks: Positive
    recall_difficulty: Literal["easy", "medium", "hard"]
    chunk_seconds: tuple[Positive, Positive]
    examples_per_concept: Positive
    diagnostic: Literal["none", "optional", "required"]


class Tokens(ProfileModel):
    palette: tuple[Color, ...] = Field(min_length=2)
    background: Color
    text: Color
    font: str
    corner_radius: Positive
    stroke: Literal["smooth", "clean", "sketch"]
    roughness: float = Field(ge=0, le=1)
    density: Level
    min_text_px: int = Field(ge=28)


class Motion(ProfileModel):
    easing: Literal["ease-out", "ease-in-out"]
    speed_scale: float = Field(gt=0)
    hold_scale: float = Field(gt=0)


class ImagePolicy(ProfileModel):
    labelled_diagrams: Literal["code_drawn"]
    illustrations: Literal["asset_library", "generated_allowed"]
    generative: Literal["off", "hero_only"]


class Visual(ProfileModel):
    tokens: Tokens
    scene_weights: dict[str, Positive]
    motion: Motion
    image_policy: ImagePolicy


class Interaction(ProfileModel):
    types: tuple[str, ...] = Field(min_length=3)
    hint_levels: int = Field(ge=1, le=3)
    feedback_tone: str
    adaptive: dict[str, str]


class Review(ProfileModel):
    style: str
    schedule_days: tuple[Positive, ...] = Field(min_length=1)
    format: Literal["cards", "short_video", "both"]


class TeacherProfile(ProfileModel):
    id: TeacherId
    display_name: str = Field(min_length=1)
    description_for_learner: str = Field(min_length=1)
    recommended_when: tuple[str, ...] = Field(min_length=1)
    opening: str = Field(min_length=1)
    voice: Voice
    narration: Narration
    teaching: Teaching
    visual: Visual
    interaction: Interaction
    review: Review

    @model_validator(mode="after")
    def verify_ranges(self):
        from aivideo.qa.persona_checks import contrast_ratio

        tokens = self.visual.tokens
        if contrast_ratio(tokens.text, tokens.background) < 4.5:
            raise ValueError("Teacher text must have at least 4.5:1 contrast.")
        for start, end in (self.voice.wpm_target, self.teaching.chunk_seconds):
            if start > end:
                raise ValueError("Teacher ranges must be in ascending order.")
        if tuple(sorted(set(self.review.schedule_days))) != self.review.schedule_days:
            raise ValueError("Review days must be unique and in ascending order.")
        return self

    @property
    def speed(self):
        return self.voice.speed

    @property
    def recall_seconds(self):
        return 7 if self.id == "challenger" else round(6 * self.voice.pause_scale)

    @property
    def palette(self):
        tokens = self.visual.tokens
        return (tokens.background, *tokens.palette[:2])
