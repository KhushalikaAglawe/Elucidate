from pydantic import BaseModel

from app.core.config import GROQ_API_KEY, GROQ_MODEL
from app.core.llm_client import LLMClient


class JobTestResponse(BaseModel):
    job_title: str
    required_skills: list[str]


def main():

    print("Groq key loaded:", bool(GROQ_API_KEY))
    print("Model:", GROQ_MODEL)

    client = LLMClient()

    try:
        result = client.generate_structured(
            prompt=(
                "Extract job title and required skills. "
                "Hiring a Python Developer with "
                "Python, SQL and REST API knowledge."
            ),
            schema=JobTestResponse
        )

        print("GROQ CONNECTION SUCCESSFUL")
        print(result.model_dump_json(indent=2))

    finally:
        client.close()


if __name__ == "__main__":
    main()
