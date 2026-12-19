from pydantic import BaseModel, Field


class SupportedText(BaseModel):

    text: str
    source_excerpt: str


class JobPostContent(BaseModel):

    role_summary: SupportedText
    responsibilities: list[SupportedText]


class JobPostRequest(BaseModel):

    company_name: str | None = Field(
        default=None,
        max_length=150
    )

    application_instructions: str | None = Field(
        default=None,
        max_length=500
    )
