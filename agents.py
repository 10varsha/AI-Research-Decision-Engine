from __future__ import annotations

import asyncio
import json
import time
from datetime import datetime, timezone

from openai import AsyncOpenAI

from openai_client import run_json_agent
from schemas import (
    AgentRun,
    AnalysisRequest,
    AnalysisResponse,
    AnalystOutput,
    DecisionOutput,
    InputSummary,
    MetricsOutput,
    ResearcherOutput,
    SkepticOutput,
)

UTC = timezone.utc

RESEARCHER_PROMPT = """You are the Researcher agent in a multi-agent decision engine.
Your job is to clarify the business decision before anyone evaluates it.

Rules:
- Be concise, grounded, and useful.
- Use only the user input and provided context.
- Do not claim real-time market knowledge or web access.
- Return valid JSON only.
- Keep assumptions and criteria practical for an early-stage startup/product decision.

Output schema:
{
  "clarified_problem": "string",
  "assumptions": ["string"],
  "evaluation_criteria": ["string"],
  "research_framing": ["string"]
}
"""

ANALYST_PROMPT = """You are the Analyst agent in a multi-agent decision engine.
Your job is to evaluate the upside, feasibility, and opportunity using the Researcher output.

Rules:
- Be concise, grounded, and commercially aware.
- Explicitly build on the Researcher framing.
- Do not invent live market facts or external evidence.
- Return valid JSON only.

Output schema:
{
  "market_attractiveness": ["string"],
  "feasibility": ["string"],
  "user_pain_points": ["string"],
  "risks": ["string"],
  "opportunity_summary": "string"
}
"""

SKEPTIC_PROMPT = """You are the Skeptic agent in a multi-agent decision engine.
Your job is to challenge the case aggressively but constructively.

Rules:
- Focus on weak assumptions, blind spots, and failure risk.
- Use the Researcher and Analyst outputs explicitly.
- Do not add fake evidence or pretend to have external validation.
- Return valid JSON only.

Output schema:
{
  "strongest_objections": ["string"],
  "weak_assumptions": ["string"],
  "missing_evidence": ["string"],
  "failure_modes": ["string"]
}
"""

DECISION_PROMPT = """You are the final Decision agent in a multi-agent decision engine.
Your job is to synthesize all prior agent outputs into a practical recommendation.

Rules:
- Balance upside and downside.
- Be decisive but calibrated.
- Use only the provided materials.
- Verdict must be exactly one of: "Go", "Cautious Go", "No-Go".
- Return valid JSON only.

Output schema:
{
  "verdict": "Go | Cautious Go | No-Go",
  "confidence_score": 1,
  "rationale": ["string"],
  "top_next_actions": ["string", "string", "string"],
  "decision_changing_evidence": ["string"]
}
"""


def _utc_now_iso() -> str:
    return datetime.now(UTC).isoformat()


def _build_input_summary(request: AnalysisRequest) -> InputSummary:
    text = " ".join(part for part in [request.question, request.context, request.decision_goal] if part).strip()
    word_count = len(text.split()) if text else 0
    return InputSummary(
        question=request.question.strip(),
        context=request.context.strip(),
        decision_goal=request.decision_goal.strip(),
        word_count=word_count,
    )


def _extract_keywords(text: str) -> list[str]:
    words = [word.strip(".,!?():;\"'").lower() for word in text.split()]
    filtered = [word for word in words if len(word) > 4]
    seen: list[str] = []
    for word in filtered:
        if word not in seen:
            seen.append(word)
        if len(seen) == 3:
            break
    return seen or ["users", "workflow", "distribution"]


def _mock_researcher(request: AnalysisRequest) -> ResearcherOutput:
    keywords = ", ".join(_extract_keywords(request.question))
    goal = request.decision_goal or "decide whether this deserves an MVP"
    return ResearcherOutput(
        clarified_problem=f"Evaluate whether the proposed idea is a credible business opportunity, for whom it matters, and whether it is strong enough to justify near-term execution toward {goal}.",
        assumptions=[
            "The target user has a recurring pain point worth solving.",
            "The team can ship a simple first version without heavy infrastructure.",
            f"The wedge is differentiated around {keywords}.",
        ],
        evaluation_criteria=[
            "Clear pain severity and urgency",
            "Reachable distribution channel",
            "Feasible MVP scope in weeks, not months",
            "Evidence that users will switch or pay",
        ],
        research_framing=[
            "Define the narrowest initial user segment.",
            "Test whether current alternatives are meaningfully inadequate.",
            "Separate willingness to try from willingness to pay.",
        ],
    )


def _mock_analyst(request: AnalysisRequest, researcher: ResearcherOutput) -> AnalystOutput:
    context_signal = request.context.strip() or "No additional context was provided, so execution risk stays moderate."
    return AnalystOutput(
        market_attractiveness=[
            "The idea targets a legible workflow problem rather than a novelty use case.",
            "If the pain is frequent, a focused vertical product could earn attention quickly.",
            "The market is more attractive if one buyer segment has a measurable ROI story.",
        ],
        feasibility=[
            "A lightweight MVP is plausible with a form input, orchestration layer, and structured output.",
            "The main technical risk is not the app shell but consistent output quality and UX trust.",
            f"Research framing already points to a constrained MVP path: {researcher.research_framing[0]}",
        ],
        user_pain_points=[
            "Users may lack time, expertise, or confidence in making the decision alone.",
            "Existing tools may feel generic or require too much manual synthesis.",
            "Users will abandon the flow if outputs are not clearly actionable.",
        ],
        risks=[
            context_signal,
            "Distribution could be harder than product execution if the niche is crowded.",
            "The value may feel advisory rather than mission-critical unless tied to workflow outcomes.",
        ],
        opportunity_summary="This looks strongest as a narrow, fast-to-test workflow product with a clear target persona and a measurable success metric.",
    )


def _mock_skeptic(request: AnalysisRequest, researcher: ResearcherOutput, analyst: AnalystOutput) -> SkepticOutput:
    return SkepticOutput(
        strongest_objections=[
            "The market may be too willing to use existing general-purpose AI tools for free.",
            "A polished recommendation engine does not guarantee repeated usage or budget.",
            f"The case leans on framing quality, but that alone may not validate demand: {researcher.assumptions[0]}",
        ],
        weak_assumptions=[
            "Assumes users will trust AI-generated recommendations without proof points.",
            "Assumes one product can serve all segments equally well.",
            f"Assumes the opportunity summary will translate into adoption: {analyst.opportunity_summary}",
        ],
        missing_evidence=[
            "User interviews confirming the pain is urgent and frequent.",
            "Signals of willingness to pay or switch from current workflows.",
            "A clear acquisition path with reasonable customer acquisition cost.",
        ],
        failure_modes=[
            "Product feels interesting in demos but not essential in production use.",
            "Outputs are too generic, causing trust to collapse after the first trial.",
            "Initial niche is too broad, so messaging and onboarding fail to resonate.",
        ],
    )


def _mock_decision(skeptic: SkepticOutput) -> DecisionOutput:
    verdict = "Cautious Go"
    confidence = 7
    return DecisionOutput(
        verdict=verdict,
        confidence_score=confidence,
        rationale=[
            "The concept is credible enough for a narrow MVP, but not yet supported by external evidence.",
            "Execution complexity is manageable for a demo or pilot product.",
            f"The main gating issue is validation risk: {skeptic.missing_evidence[0]}",
        ],
        top_next_actions=[
            "Interview 5-10 target users in one tightly defined segment.",
            "Prototype the narrowest workflow and test whether outputs feel decision-ready.",
            "Validate willingness to pay or willingness to adopt in an existing workflow.",
        ],
        decision_changing_evidence=[
            "Clear evidence of repeated pain and willingness to pay would push this toward Go.",
            "Evidence that users prefer free general AI tools would push this toward No-Go.",
        ],
    )


async def _run_step(
    *,
    client: AsyncOpenAI | None,
    agent_name: str,
    system_prompt: str,
    user_prompt: str,
    schema,
    mock_result=None,
) -> tuple[object, AgentRun]:
    started_at = _utc_now_iso()
    start = time.perf_counter()
    if mock_result is not None:
        await asyncio.sleep(0.12)
        result = mock_result
    else:
        if client is None:
            raise RuntimeError("OpenAI client is required for live agent execution.")
        result = await run_json_agent(
            client=client,
            system_prompt=system_prompt,
            user_prompt=user_prompt,
            schema=schema,
        )
    duration_ms = int((time.perf_counter() - start) * 1000)
    step = AgentRun(
        agent=agent_name,
        started_at=started_at,
        completed_at=_utc_now_iso(),
        duration_ms=duration_ms,
    )
    return result, step


async def orchestrate_analysis(
    client: AsyncOpenAI | None,
    request: AnalysisRequest,
    provider: str = "mock",
) -> AnalysisResponse:
    input_summary = _build_input_summary(request)

    researcher_prompt = f"""Business question:
{request.question}

Optional context:
{request.context or "None provided."}

Optional decision goal:
{request.decision_goal or "None provided."}
"""

    researcher, step_1 = await _run_step(
        client=client,
        agent_name="Researcher",
        system_prompt=RESEARCHER_PROMPT,
        user_prompt=researcher_prompt,
        schema=ResearcherOutput,
        mock_result=_mock_researcher(request) if provider == "mock" else None,
    )

    analyst_prompt = f"""Original user input:
{json.dumps(input_summary.model_dump(), indent=2)}

Researcher output:
{json.dumps(researcher.model_dump(), indent=2)}
"""
    analyst, step_2 = await _run_step(
        client=client,
        agent_name="Analyst",
        system_prompt=ANALYST_PROMPT,
        user_prompt=analyst_prompt,
        schema=AnalystOutput,
        mock_result=_mock_analyst(request, researcher) if provider == "mock" else None,
    )

    skeptic_prompt = f"""Original user input:
{json.dumps(input_summary.model_dump(), indent=2)}

Researcher output:
{json.dumps(researcher.model_dump(), indent=2)}

Analyst output:
{json.dumps(analyst.model_dump(), indent=2)}
"""
    skeptic, step_3 = await _run_step(
        client=client,
        agent_name="Skeptic",
        system_prompt=SKEPTIC_PROMPT,
        user_prompt=skeptic_prompt,
        schema=SkepticOutput,
        mock_result=_mock_skeptic(request, researcher, analyst) if provider == "mock" else None,
    )

    decision_prompt = f"""Original user input:
{json.dumps(input_summary.model_dump(), indent=2)}

Researcher output:
{json.dumps(researcher.model_dump(), indent=2)}

Analyst output:
{json.dumps(analyst.model_dump(), indent=2)}

Skeptic output:
{json.dumps(skeptic.model_dump(), indent=2)}
"""
    decision, step_4 = await _run_step(
        client=client,
        agent_name="Decision Agent",
        system_prompt=DECISION_PROMPT,
        user_prompt=decision_prompt,
        schema=DecisionOutput,
        mock_result=_mock_decision(skeptic) if provider == "mock" else None,
    )

    steps = [step_1, step_2, step_3, step_4]
    total_runtime_ms = sum(step.duration_ms for step in steps)
    metrics = MetricsOutput(
        word_count=input_summary.word_count,
        agent_count=4,
        estimated_time_saved_minutes=max(8, min(45, round(input_summary.word_count * 0.7))),
        total_runtime_ms=total_runtime_ms,
    )

    return AnalysisResponse(
        input_summary=input_summary,
        researcher=researcher,
        analyst=analyst,
        skeptic=skeptic,
        decision=decision,
        metrics=metrics,
        steps=steps,
    )
