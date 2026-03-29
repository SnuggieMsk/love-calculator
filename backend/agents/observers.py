import json
from google.genai import types
from backend.config import MODEL_NAME, OBSERVER_MAX_TOKENS
from backend.models import PersonProfile
from backend.agents.base import build_profiles_text, client, _parse_response
from backend.prompts import OBSERVER_PROMPTS


OBSERVER_OUTPUT_SCHEMA = '''\
Respond with ONLY valid JSON (no markdown, no extra text):
{
  "observer_name": "<your name>",
  "role": "<your role>",
  "findings": "<detailed findings - multiple paragraphs>",
  "scores": <optional dict of category scores, only if you are the Quantitative Scorer>,
  "risks": <optional list of risk objects, only if you are the Risk Assessor>
}'''


class BaseObserver:
    name: str = "Observer"
    role: str = "Observer"
    system_prompt: str = ""
    max_tokens: int = OBSERVER_MAX_TOKENS

    async def analyze(self, boy: PersonProfile, girl: PersonProfile, debate_results: list[dict]) -> dict:
        profiles_text = build_profiles_text(boy, girl)
        debate_summary = json.dumps(debate_results, indent=2)

        user_message = f"""Here are the profiles of the couple:

{profiles_text}

Here are the analyses from 15 debate agents:

{debate_summary}

Now provide your observer analysis.

{OBSERVER_OUTPUT_SCHEMA}"""

        full_system = f"{self.system_prompt}\n\nYour observer name is \"{self.name}\" and your role is \"{self.role}\"."

        for attempt in range(2):
            try:
                response = await client.aio.models.generate_content(
                    model=MODEL_NAME,
                    contents=user_message,
                    config=types.GenerateContentConfig(
                        system_instruction=full_system,
                        max_output_tokens=self.max_tokens,
                        temperature=0.7,
                    ),
                )
                text = response.text
                return _parse_response(text)
            except Exception:
                if attempt == 0:
                    continue
                return {
                    "observer_name": self.name,
                    "role": self.role,
                    "findings": "This observer could not complete its analysis reliably.",
                    "scores": None,
                    "risks": None
                }


class PatternSynthesizer(BaseObserver):
    name = "Pattern Synthesizer"
    role = "Pattern Synthesis"
    system_prompt = OBSERVER_PROMPTS["Pattern Synthesizer"]


class DevilsAdvocate(BaseObserver):
    name = "Devil's Advocate"
    role = "Critical Challenge"
    system_prompt = OBSERVER_PROMPTS["Devil's Advocate"]


class BlindSpotDetector(BaseObserver):
    name = "Blind Spot Detector"
    role = "Blind Spot Detection"
    system_prompt = OBSERVER_PROMPTS["Blind Spot Detector"]


class QuantitativeScorer(BaseObserver):
    name = "Quantitative Scorer"
    role = "Quantitative Scoring"
    system_prompt = OBSERVER_PROMPTS["Quantitative Scorer"]
    max_tokens = 1200


class RiskAssessor(BaseObserver):
    name = "Risk Assessor"
    role = "Risk Assessment"
    system_prompt = OBSERVER_PROMPTS["Risk Assessor"]


ALL_OBSERVERS = [
    PatternSynthesizer,
    DevilsAdvocate,
    BlindSpotDetector,
    QuantitativeScorer,
    RiskAssessor,
]
