from dataclasses import dataclass


@dataclass(frozen=True)
class TestScore:
    name: str
    score: float


@dataclass(frozen=True)
class Section:
    name: str
    tests: list[TestScore]


@dataclass(frozen=True)
class ChartRequest:
    title: str
    sections: list[Section]
    min_score: float = 0.0
    max_score: float = 20.0