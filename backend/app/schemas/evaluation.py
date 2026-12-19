from typing import Literal
from pydantic import BaseModel


class CriterionFinding(BaseModel):

    criterion_id: str

    status: Literal[
        "DEMONSTRATED",
        "MENTIONED",
        "TRANSFERABLE",
        "NOT_EVIDENCED",
        "UNKNOWN"
    ]

    quote: str | None = None
    page_number: int | None = None


class CandidateAnalysis(BaseModel):

    findings: list[CriterionFinding]
