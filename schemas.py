from typing import Literal
from pydantic import BaseModel

Goal = Literal["analysis", "argumentation", "reflection"]
Level = Literal["basic", "advanced"]
Tech = Literal["lms", "board", "video"]


class Recommendation(BaseModel):
    method: str
    points: int
    reasons: list[str]


class Stage(BaseModel):
    minutes: int
    activity: str


class Session(BaseModel):
    topic: str
    method: str
    minutes: int
    stages: list[Stage]


class Group(BaseModel):
    n: int
    pre: float
    post: float
    gain: float


class Comparison(BaseModel):
    control: Group
    experimental: Group
    difference: float
    limitation: str
