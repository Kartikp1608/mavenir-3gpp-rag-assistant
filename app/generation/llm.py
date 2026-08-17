import os

from dotenv import load_dotenv
from google import genai
from google.genai import types


load_dotenv()


class LLMProvider:

    def generate(
        self,
        system_prompt: str,
        user_prompt: str
    ) -> str:

        raise NotImplementedError


class GeminiProvider:

    def __init__(self):

        api_key = os.getenv("LLM_API_KEY")
        model = os.getenv("LLM_MODEL")

        if not api_key:
            raise RuntimeError(
                "LLM_API_KEY is not configured"
            )

        if not model:
            raise RuntimeError(
                "LLM_MODEL is not configured"
            )

        self.model = model

        self.client = genai.Client(
            api_key=api_key
        )

    def get_client(self):
        return self.client

    def generate(
        self,
        system_prompt: str,
        user_prompt: str
    ) -> str:

        response = self.client.models.generate_content(
            model=self.model,
            contents=user_prompt,
            config=types.GenerateContentConfig(
                system_instruction=system_prompt,
                temperature=0.1,
                max_output_tokens=1500
            )
        )

        if not response.text:
            raise RuntimeError(
                "Gemini returned an empty response"
            )

        return response.text