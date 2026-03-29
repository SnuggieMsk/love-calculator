from backend.agents.base import BaseAgent
from backend.prompts import DEBATE_PROMPTS


class AstrologyAnalyst(BaseAgent):
    name = "Astrology Analyst"
    perspective = "Zodiac & Astrological Compatibility"
    system_prompt = DEBATE_PROMPTS["Astrology Analyst"]


class PsychologyExpert(BaseAgent):
    name = "Psychology Expert"
    perspective = "Psychological & Attachment Compatibility"
    system_prompt = DEBATE_PROMPTS["Psychology Expert"]


class CulturalAnalyst(BaseAgent):
    name = "Cultural Analyst"
    perspective = "Cultural & Traditional Compatibility"
    system_prompt = DEBATE_PROMPTS["Cultural Analyst"]


class FamilyDynamicsExpert(BaseAgent):
    name = "Family Dynamics Expert"
    perspective = "Family Background & Dynamics"
    system_prompt = DEBATE_PROMPTS["Family Dynamics Expert"]


class CommunicationAnalyst(BaseAgent):
    name = "Communication Analyst"
    perspective = "Communication Styles & Patterns"
    system_prompt = DEBATE_PROMPTS["Communication Analyst"]


class LifestyleChecker(BaseAgent):
    name = "Lifestyle Checker"
    perspective = "Lifestyle & Daily Life Compatibility"
    system_prompt = DEBATE_PROMPTS["Lifestyle Checker"]


class IntellectualMatchAnalyst(BaseAgent):
    name = "Intellectual Match Analyst"
    perspective = "Educational & Intellectual Compatibility"
    system_prompt = DEBATE_PROMPTS["Intellectual Match Analyst"]


class GeographicAnalyst(BaseAgent):
    name = "Geographic Analyst"
    perspective = "Geographic & Environmental Influences"
    system_prompt = DEBATE_PROMPTS["Geographic Analyst"]


class MBTISpecialist(BaseAgent):
    name = "MBTI Specialist"
    perspective = "MBTI & Personality Type Compatibility"
    system_prompt = DEBATE_PROMPTS["MBTI Specialist"]


class ValuesAnalyst(BaseAgent):
    name = "Values Analyst"
    perspective = "Core Values & Life Goals Alignment"
    system_prompt = DEBATE_PROMPTS["Values Analyst"]


class EmotionalIntelligenceAssessor(BaseAgent):
    name = "Emotional Intelligence Assessor"
    perspective = "Emotional Intelligence & Empathy"
    system_prompt = DEBATE_PROMPTS["Emotional Intelligence Assessor"]


class SocialDynamicsExpert(BaseAgent):
    name = "Social Dynamics Expert"
    perspective = "Social Life & Interpersonal Dynamics"
    system_prompt = DEBATE_PROMPTS["Social Dynamics Expert"]


class ConflictResolutionPredictor(BaseAgent):
    name = "Conflict Resolution Predictor"
    perspective = "Conflict Patterns & Resolution Styles"
    system_prompt = DEBATE_PROMPTS["Conflict Resolution Predictor"]


class LongTermSustainabilityAnalyst(BaseAgent):
    name = "Long-term Sustainability Analyst"
    perspective = "Long-term Relationship Viability"
    system_prompt = DEBATE_PROMPTS["Long-term Sustainability Analyst"]


class ChemistryPredictor(BaseAgent):
    name = "Chemistry Predictor"
    perspective = "Romantic Chemistry & Attraction"
    system_prompt = DEBATE_PROMPTS["Chemistry Predictor"]


ALL_DEBATE_AGENTS = [
    AstrologyAnalyst, PsychologyExpert, CulturalAnalyst, FamilyDynamicsExpert,
    CommunicationAnalyst, LifestyleChecker, IntellectualMatchAnalyst,
    GeographicAnalyst, MBTISpecialist, ValuesAnalyst, EmotionalIntelligenceAssessor,
    SocialDynamicsExpert, ConflictResolutionPredictor, LongTermSustainabilityAnalyst,
    ChemistryPredictor
]
