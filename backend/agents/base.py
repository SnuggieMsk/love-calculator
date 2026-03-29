import json
from google import genai
from google.genai import types
from backend.config import GEMINI_API_KEY, MODEL_NAME
from backend.models import PersonProfile


client = genai.Client(api_key=GEMINI_API_KEY)


def format_profile(label: str, p: PersonProfile) -> str:
    lines = [f"=== {label}: {p.name} ==="]
    lines.append(f"Date of Birth: {p.date_of_birth}")
    lines.append(f"City of Birth: {p.city_of_birth}")
    if p.city_grew_up:
        lines.append(f"City They Grew Up In: {p.city_grew_up}")
    if p.schools:
        lines.append(f"Schools: {', '.join(p.schools)}")
    if p.family_member_count is not None:
        lines.append(f"Number of Family Members: {p.family_member_count}")
    if p.close_to:
        lines.append(f"Close To: {p.close_to}")
    if p.extrovert_introvert:
        lines.append(f"Social Orientation: {p.extrovert_introvert}")
    if p.mbti:
        lines.append(f"MBTI Type: {p.mbti}")
    if p.universities:
        lines.append(f"Universities: {', '.join(p.universities)}")
    if p.highest_education:
        lines.append(f"Highest Education: {p.highest_education}")
    if p.personality_description:
        lines.append(f"Personality Description: {p.personality_description}")
    if p.hobbies:
        lines.append(f"Hobbies: {', '.join(p.hobbies)}")
    if p.love_language:
        lines.append(f"Love Language: {p.love_language}")
    if p.attachment_style:
        lines.append(f"Attachment Style: {p.attachment_style}")
    if p.values:
        lines.append(f"Core Values: {', '.join(p.values)}")
    if p.deal_breakers:
        lines.append(f"Deal Breakers: {', '.join(p.deal_breakers)}")
    if p.religion:
        lines.append(f"Religion: {p.religion}")
    if p.languages_spoken:
        lines.append(f"Languages Spoken: {', '.join(p.languages_spoken)}")
    if p.career_field:
        lines.append(f"Career Field: {p.career_field}")
    if p.income:
        lines.append(f"Income: {p.income}")
    return "\n".join(lines)


def build_profiles_text(boy: PersonProfile, girl: PersonProfile) -> str:
    return format_profile("Boy", boy) + "\n\n" + format_profile("Girl", girl)


AGENT_OUTPUT_SCHEMA = """\
You MUST respond with ONLY valid JSON matching this exact schema (no markdown, no extra text):
{
  "agent_name": "<your agent name>",
  "perspective": "<what angle you analyzed>",
  "compatibility_score": <integer 0-100>,
  "strengths": ["<strength 1>", "<strength 2>", ...],
  "concerns": ["<concern 1>", "<concern 2>", ...],
  "analysis": "<2-3 paragraph detailed analysis>",
  "confidence": "<low|medium|high>"
}"""


def _parse_response(text: str) -> dict:
    text = text.strip()
    if text.startswith("```"):
        text = text.split("\n", 1)[1] if "\n" in text else text[3:]
        if text.endswith("```"):
            text = text[:-3].strip()
    return json.loads(text)


class BaseAgent:
    name: str = "Base Agent"
    perspective: str = "General"
    system_prompt: str = "You are a compatibility analyst."
    max_tokens: int = 1200

    async def analyze(self, boy: PersonProfile, girl: PersonProfile) -> dict:
        profiles_text = build_profiles_text(boy, girl)
        user_message = f"""Analyze the compatibility of this couple from your unique perspective.

{profiles_text}

{AGENT_OUTPUT_SCHEMA}"""

        full_system = f"{self.system_prompt}\n\nYour agent name is \"{self.name}\" and your perspective is \"{self.perspective}\"."

        for attempt in range(2):
            try:
                response = await client.aio.models.generate_content(
                    model=MODEL_NAME,
                    contents=user_message,
                    config=types.GenerateContentConfig(
                        system_instruction=full_system,
                        max_output_tokens=self.max_tokens,
                        temperature=0.8,
                    ),
                )
                text = response.text
                return _parse_response(text)
            except Exception:
                if attempt == 0:
                    continue
                return {
                    "agent_name": self.name,
                    "perspective": self.perspective,
                    "compatibility_score": 50,
                    "strengths": ["Unable to fully assess"],
                    "concerns": ["Analysis could not be completed reliably"],
                    "analysis": "This agent encountered difficulty producing a structured analysis. The score reflects a neutral assessment.",
                    "confidence": "low"
                }
