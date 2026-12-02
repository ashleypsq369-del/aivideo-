"""Export compact progress evidence without collecting learner identity."""
from typing import Annotated

from pydantic import BaseModel, Field


class Evidence(BaseModel):
    chunk_id: str = Field(max_length=100)
    correct: bool
    self_assessed: bool = False


class Handoff(BaseModel):
    last_objective: str = Field(max_length=1200)
    mastered: list[Evidence] = Field(default_factory=list, max_length=100)
    shaky: list[Evidence] = Field(default_factory=list, max_length=100)
    pace_preference: float = Field(default=1, ge=.5, le=1.75)
    review_schedule: list[Annotated[str, Field(max_length=10)]] = Field(default_factory=list, max_length=20)
    unanswered_questions: list[Annotated[str, Field(max_length=200)]] = Field(default_factory=list, max_length=20)


def handoff(objective, responses, pace, review_schedule, unanswered=()):
    latest = {response["chunk_id"]: response for response in responses if response.get("chunk_id")}
    return {
        "last_objective": objective,
        "mastered": [entry for entry in latest.values() if entry.get("correct") is True],
        "shaky": [entry for entry in latest.values() if entry.get("correct") is False],
        "pace_preference": pace,
        "unanswered_questions": list(unanswered),
        "review_schedule": list(review_schedule),
    }
