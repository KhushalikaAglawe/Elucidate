import asyncio
from groq import Groq
from pydantic import BaseModel

from app.core.config import GROQ_API_KEY, GROQ_MODEL


class LLMClient:

    def __init__(self):
        if not GROQ_API_KEY:
            raise ValueError("Groq API key missing in .env")

        self.provider = "groq"
        self.client = Groq(api_key=GROQ_API_KEY)
        self.model = GROQ_MODEL

    def generate_structured(
        self,
        prompt: str,
        schema: type[BaseModel]
    ):

        response = self.client.chat.completions.create(
            model=self.model,
            messages=[
                {
                    "role": "system",
                    "content": "Return JSON matching the schema. Never invent missing information."
                },
                {
                    "role": "user",
                    "content": prompt
                }
            ],
            response_format={
                "type": "json_schema",
                "json_schema": {
                    "name": schema.__name__,
                    "strict": False,
                    "schema": schema.model_json_schema()
                }
            }
        )

        content = response.choices[0].message.content

        if not content:
            raise ValueError("Empty Groq response")

        return schema.model_validate_json(content)

    async def generate_structured_async(
        self,
        prompt: str,
        schema: type[BaseModel]
    ):
        return await asyncio.to_thread(
            self.generate_structured,
            prompt,
            schema
        )

    def close(self):
        self.client.close()
