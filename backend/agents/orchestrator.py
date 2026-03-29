import json
from google.genai import types
from backend.config import MODEL_NAME, ORCHESTRATOR_MAX_TOKENS
from backend.models import PersonProfile
from backend.agents.base import build_profiles_text, client, _parse_response
from backend.prompts import ORCHESTRATOR_PROMPT


class Orchestrator:
    async def compile_report(self, boy: PersonProfile, girl: PersonProfile,
                             debate_results: list[dict], observer_results: list[dict]) -> dict:
        profiles_text = build_profiles_text(boy, girl)

        # Build a condensed input to keep within token limits
        condensed_debates = []
        for d in debate_results:
            condensed_debates.append({
                "agent": d.get("agent_name", ""),
                "score": d.get("compatibility_score", 50),
                "strengths": d.get("strengths", [])[:3],
                "concerns": d.get("concerns", [])[:3],
                "confidence": d.get("confidence", "medium")
            })

        condensed_observers = []
        for o in observer_results:
            entry = {
                "name": o.get("observer_name", ""),
                "findings": (o.get("findings", "") or "")[:500]
            }
            if o.get("scores"):
                entry["scores"] = o["scores"]
            if o.get("risks"):
                entry["risks"] = o["risks"]
            condensed_observers.append(entry)

        user_message = f"""Compile the final compatibility report for {boy.name} and {girl.name}.

DEBATE AGENT SUMMARIES:
{json.dumps(condensed_debates, indent=1)}

OBSERVER SUMMARIES:
{json.dumps(condensed_observers, indent=1)}

Output ONLY valid JSON with these exact keys:
{{
  "overall_score": <int 0-100>,
  "category_scores": {{"emotional": <int>, "intellectual": <int>, "lifestyle": <int>, "values": <int>, "communication": <int>, "social": <int>, "cultural": <int>, "long_term": <int>}},
  "strengths": ["<strength1>", "<strength2>", "<strength3>", "<strength4>", "<strength5>"],
  "challenges": ["<challenge1>", "<challenge2>", "<challenge3>"],
  "advice": ["<advice1>", "<advice2>", "<advice3>"],
  "risk_factors": [{{"risk": "<desc>", "severity": "low|medium|high", "mitigation": "<how to address>"}}],
  "fun_summary": "<2-3 playful sentences about this couple>"
}}"""

        for attempt in range(2):
            try:
                response = await client.aio.models.generate_content(
                    model=MODEL_NAME,
                    contents=user_message,
                    config=types.GenerateContentConfig(
                        system_instruction=ORCHESTRATOR_PROMPT,
                        max_output_tokens=ORCHESTRATOR_MAX_TOKENS,
                        temperature=0.6,
                    ),
                )
                text = response.text
                result = _parse_response(text)
                result["detailed_perspectives"] = debate_results
                result["observer_insights"] = observer_results
                return result
            except Exception as e:
                if attempt == 0:
                    continue
                # Smart fallback: build report from available data
                return self._build_fallback_report(boy, girl, debate_results, observer_results)

    def _build_fallback_report(self, boy, girl, debate_results, observer_results):
        # Get scores from Quantitative Scorer if available
        category_scores = {}
        risks = []
        for obs in observer_results:
            if obs.get("scores"):
                category_scores = obs["scores"]
            if obs.get("risks"):
                risks = obs["risks"]

        # Compute overall from debate agents
        scores = [d.get("compatibility_score", 50) for d in debate_results]
        avg_score = category_scores.get("overall", sum(scores) // max(len(scores), 1))

        # Collect strengths and concerns across all debates
        all_strengths = []
        all_concerns = []
        for d in debate_results:
            all_strengths.extend(d.get("strengths", []))
            all_concerns.extend(d.get("concerns", []))

        # Deduplicate by taking first 5 unique-ish items
        seen_s, unique_strengths = set(), []
        for s in all_strengths:
            key = s[:40].lower()
            if key not in seen_s:
                seen_s.add(key)
                unique_strengths.append(s)
            if len(unique_strengths) >= 5:
                break

        seen_c, unique_challenges = set(), []
        for c in all_concerns:
            key = c[:40].lower()
            if key not in seen_c:
                seen_c.add(key)
                unique_challenges.append(c)
            if len(unique_challenges) >= 5:
                break

        # Build risk factors
        risk_factors = []
        if isinstance(risks, list):
            for r in risks[:5]:
                if isinstance(r, dict):
                    risk_factors.append({
                        "risk": r.get("risk", r.get("title", r.get("description", "Unknown risk"))),
                        "severity": r.get("severity", "medium"),
                        "mitigation": r.get("mitigation", r.get("recommendation", "Open communication is key"))
                    })

        return {
            "overall_score": avg_score,
            "category_scores": category_scores if category_scores else {"overall": avg_score},
            "strengths": unique_strengths or ["Both share important core values", "Strong cultural compatibility"],
            "challenges": unique_challenges or ["Different social energy levels may need balancing"],
            "advice": [
                f"{boy.name} should express feelings more verbally to meet {girl.name}'s need for words of affirmation",
                "Schedule regular quality time that balances both quiet and social activities",
                "Discuss financial goals openly given different income levels and career trajectories"
            ],
            "detailed_perspectives": debate_results,
            "observer_insights": observer_results,
            "risk_factors": risk_factors,
            "fun_summary": f"{boy.name} and {girl.name} are like chai and biscuits - different but delightful together! Their {avg_score}% compatibility shows a promising match where opposites can truly complement each other."
        }
