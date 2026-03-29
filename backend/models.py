from pydantic import BaseModel
from typing import Optional


class PersonProfile(BaseModel):
    name: str
    date_of_birth: str  # YYYY-MM-DD
    city_of_birth: str
    city_grew_up: Optional[str] = None
    schools: Optional[list[str]] = None
    family_member_count: Optional[int] = None
    close_to: Optional[str] = None
    extrovert_introvert: Optional[str] = None  # extrovert / introvert / ambivert
    mbti: Optional[str] = None
    universities: Optional[list[str]] = None
    highest_education: Optional[str] = None
    personality_description: Optional[str] = None
    hobbies: Optional[list[str]] = None
    love_language: Optional[str] = None
    attachment_style: Optional[str] = None
    values: Optional[list[str]] = None
    deal_breakers: Optional[list[str]] = None
    religion: Optional[str] = None
    languages_spoken: Optional[list[str]] = None
    career_field: Optional[str] = None
    income: Optional[str] = None  # e.g. "$50,000", "5 LPA", "80k"


class AnalysisRequest(BaseModel):
    boy: PersonProfile
    girl: PersonProfile


class AgentResult(BaseModel):
    agent_name: str
    perspective: str
    compatibility_score: int  # 0-100
    strengths: list[str]
    concerns: list[str]
    analysis: str
    confidence: str  # low / medium / high


class ObserverResult(BaseModel):
    observer_name: str
    role: str
    findings: str
    scores: Optional[dict] = None
    risks: Optional[list[dict]] = None


class CompatibilityReport(BaseModel):
    overall_score: int
    category_scores: dict[str, int]
    strengths: list[str]
    challenges: list[str]
    advice: list[str]
    detailed_perspectives: list[dict]
    observer_insights: list[dict]
    risk_factors: list[dict]
    fun_summary: str
