from pydantic import BaseModel, ConfigDict, Field


class CandidateResponse(BaseModel):

    model_config = ConfigDict(from_attributes=True)

    id: str
    campaign_id: str
    name: str | None = None
    email: str | None = None
    expected_salary_inr: int | None = None
    notice_period_days: int | None = None
    intake_status: str
    analysis_status: str


class CandidateIntakeUpdate(BaseModel):

    name: str | None = None

    expected_salary_inr: int | None = Field(
        default=None,
        ge=0
    )

    notice_period_days: int | None = Field(
        default=None,
        ge=0
    )
