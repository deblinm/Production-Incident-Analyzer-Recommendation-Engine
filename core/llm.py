from typing import List
from pathlib import Path
import os
from dotenv import load_dotenv
from openai import AsyncOpenAI

from core.interfaces import AbstractLLMClient
from core.schemas import ActiveIncident, HistoricalIncident, RecommendedMitigation


class OpenAILLMClient(AbstractLLMClient):
    current_dir = Path(__file__).resolve().parent
    parent_dir = current_dir.parent
    env_path = parent_dir / ".env"
    load_dotenv(dotenv_path=env_path)

    async_client = AsyncOpenAI(
        base_url="https://api.groq.com/openai/v1",
        api_key=os.getenv("GROQ_API_KEY")
    )

    async def generate_mitigation(
            self, active_incident: ActiveIncident, context: List[HistoricalIncident]
    ) -> RecommendedMitigation:
        response = await self.async_client.chat.completions.create(
            model="llama-3.3-70b-versatile",
            response_format={"type": "json_object"},
            messages=[
                {
                    "role": "user",
                    "content": (
                        f"Here is my current incident detail: {active_incident}. "
                        f"Here is reference to historic incidents: {context}. "
                        f"Analyze the historical incidents and provide a recommendation. "
                        f"You MUST respond with a valid JSON object matching these exact keys: "
                        f"'predicted_root_cause' (string), 'action_items' (list of strings), "
                        f"'confidence_score' (float between 0 and 1), 'risk_level' (string)."
                    ),
                }
            ],
        )

        raw_json = response.choices[0].message.content
        return RecommendedMitigation.model_validate_json(raw_json)