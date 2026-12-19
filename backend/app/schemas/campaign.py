from datetime import datetime
from typing import Literal

from pydantic import (
    BaseModel,
    ConfigDict,
    Field,
    model_validator
)


class CampaignCreate(BaseModel):

    job_title: str = Field(min_length=2, max_length=150)
    job_description: str = Field(min_length=10)
    location: str | None = None
    employment_type: str | None = None

    salary_min_inr: int | None = Field(default=None, ge=0)
    salary_max_inr: int | None = Field(default=None, ge=0)
    maximum_notice_days: int | None = Field(default=None, ge=0)

    @model_validator(mode="after")
    def check_salary(self):

        if (
            self.salary_min_inr is not None
            and self.salary_max_inr is not None
            and self.salary_min_inr > self.salary_max_inr
        ):
            raise ValueError("Invalid salary range")

        return self


class CampaignResponse(CampaignCreate):

    model_config = ConfigDict(from_attributes=True)

    id: str
    status: str
    criteria_version: int
    created_at: datetime


class CriterionInput(BaseModel):

    name: str = Field(min_length=1, max_length=150)

    category: Literal[
        "SKILL",
        "EXPERIENCE",
        "EDUCATION",
        "PROJECT",
        "CERTIFICATION",
        "OTHER"
    ]

    description: str | None = None
    source_excerpt: str | None = None
    is_required: bool
    weight: float = Field(default=1.0, gt=0)


class CriterionDraft(CriterionInput):

    source_excerpt: str


class CriterionResponse(CriterionInput):

    model_config = ConfigDict(from_attributes=True)

    id: str
    is_approved: bool
    criteria_version: int


class JDAnalysis(BaseModel):

    job_title: str
    role_summary: str
    criteria: list[CriterionDraft]
    responsibilities: list[str]
    ambiguities: list[str]
    clarification_questions: list[str]


class CriteriaApproval(BaseModel):

    criteria: list[CriterionInput] = Field(min_length=1)
    expected_version: int | None = Field(default=None, ge=1)
