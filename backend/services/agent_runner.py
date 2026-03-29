import asyncio
from typing import AsyncGenerator
from backend.models import PersonProfile
from backend.agents.debate import ALL_DEBATE_AGENTS
from backend.agents.observers import ALL_OBSERVERS
from backend.agents.orchestrator import Orchestrator
from backend.config import DEBATE_BATCH_SIZE


async def run_analysis(boy: PersonProfile, girl: PersonProfile) -> AsyncGenerator[dict, None]:
    debate_results = []
    observer_results = []

    # Phase 1: Debate Agents (batched)
    yield {"event": "phase", "data": {"phase": "debate", "total_agents": len(ALL_DEBATE_AGENTS)}}

    agent_instances = [cls() for cls in ALL_DEBATE_AGENTS]

    for batch_start in range(0, len(agent_instances), DEBATE_BATCH_SIZE):
        batch = agent_instances[batch_start:batch_start + DEBATE_BATCH_SIZE]

        for i, agent in enumerate(batch):
            idx = batch_start + i + 1
            yield {"event": "agent_start", "data": {"agent": agent.name, "index": idx, "total": len(ALL_DEBATE_AGENTS)}}

        async def run_debate_agent(agent, index):
            try:
                result = await agent.analyze(boy, girl)
                return index, agent.name, result, None
            except Exception as e:
                return index, agent.name, None, str(e)

        tasks = [
            run_debate_agent(agent, batch_start + i + 1)
            for i, agent in enumerate(batch)
        ]
        completed = await asyncio.gather(*tasks)

        for item in completed:
            idx, name, result, error = item
            if error:
                yield {"event": "agent_error", "data": {"agent": name, "message": error}}
                continue
            debate_results.append(result)
            score = result.get("compatibility_score", "?")
            summary = result.get("analysis", "")[:150] + "..."
            yield {"event": "agent_complete", "data": {
                "agent": name, "index": idx, "score": score, "summary": summary
            }}

    # Phase 2: Observer Agents (all parallel)
    yield {"event": "phase", "data": {"phase": "observation", "total_agents": len(ALL_OBSERVERS)}}

    observer_instances = [cls() for cls in ALL_OBSERVERS]

    for i, obs in enumerate(observer_instances):
        yield {"event": "agent_start", "data": {"agent": obs.name, "index": i + 1, "total": len(ALL_OBSERVERS)}}

    async def run_observer(obs, index):
        try:
            result = await obs.analyze(boy, girl, debate_results)
            return index, obs.name, result, None
        except Exception as e:
            return index, obs.name, None, str(e)

    obs_tasks = [run_observer(obs, i + 1) for i, obs in enumerate(observer_instances)]
    obs_completed = await asyncio.gather(*obs_tasks)

    for item in obs_completed:
        idx, name, result, error = item
        if error:
            yield {"event": "agent_error", "data": {"agent": name, "message": error}}
            continue
        observer_results.append(result)
        yield {"event": "agent_complete", "data": {
            "agent": name, "index": idx,
            "score": result.get("scores", {}).get("overall") if result.get("scores") else None,
            "summary": (result.get("findings", "") or "")[:150] + "..."
        }}

    # Phase 3: Orchestrator
    yield {"event": "phase", "data": {"phase": "orchestration", "total_agents": 1}}
    yield {"event": "agent_start", "data": {"agent": "Orchestrator", "index": 1, "total": 1}}

    orchestrator = Orchestrator()
    report = await orchestrator.compile_report(boy, girl, debate_results, observer_results)

    yield {"event": "agent_complete", "data": {"agent": "Orchestrator", "index": 1, "score": report.get("overall_score"), "summary": "Final report compiled"}}
    yield {"event": "report", "data": report}
    yield {"event": "done", "data": {}}
