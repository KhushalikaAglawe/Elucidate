from pydantic import BaseModel, Field


class SimulationRequest(BaseModel):

    scenario_name: str = Field(
        default="Hiring What-If Scenario",
        min_length=1,
        max_length=120
    )

    proposed_salary_max_inr: int | None = Field(
        default=None,
        ge=0
    )

    proposed_notice_days: int | None = Field(
        default=None,
        ge=0
    )
