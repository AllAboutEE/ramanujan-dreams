"""The shapes of everything Claude returns."""

from typing import Literal

from pydantic import BaseModel, ConfigDict

Place = Literal["home_madras", "temple", "port_office", "beach", "ship",
                "cambridge_room", "trinity_court"]
TimeOfDay = Literal["dawn", "morning", "afternoon", "evening", "night"]
Weather = Literal["clear", "cloudy", "rain", "fog", "snow"]
Activity = Literal["walk", "slate", "pray", "eat", "talk", "sleep"]


class Shape(BaseModel):
    model_config = ConfigDict(extra="forbid")


class ScenePlan(Shape):
    place: Place
    time: TimeOfDay
    weather: Weather
    activity: Activity
    what_happens: str


class DayPlan(Shape):
    scenes: list[ScenePlan]


class Scene(Shape):
    narrative: str
    speech: str
    stuck_on: str | None


class Vision(Shape):
    formula: str
    appearance: str


class Dream(Shape):
    narrative: str
    shown: list[Vision]


class Parameter(Shape):
    name: str
    kind: Literal["integer", "real"]
    low: float
    high: float


class Claim(Shape):
    title: str
    meaning: str
    link_to_problem: str | None
    lhs: str
    relation: Literal["==", "~=", "<", "<=", ">", ">=", "mod"]
    rhs: str
    parameters: list[Parameter]
    modulus: int | None
    tolerance: float | None


class Waking(Shape):
    waking_note: str
    claims: list[Claim]


class Queries(Shape):
    queries: list[str]


class Finding(Shape):
    claim_number: int
    known: bool
    likely_known: bool
    url: str | None
    note: str


class Literature(Shape):
    findings: list[Finding]


class Diary(Shape):
    entry: str
    motif: str


class ProofAttempt(Shape):
    plan: str
    lemmas: str
    proof: str
    look_up: list[str]
