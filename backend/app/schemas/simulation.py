from pydantic import BaseModel, ConfigDict, Field


class SimulationRequest(BaseModel):
    model_config = ConfigDict(extra="forbid")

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
