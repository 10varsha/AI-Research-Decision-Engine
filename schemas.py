from __future__ import annotations

from typing import List

from pydantic import BaseModel, Field


class AnalysisRequest(BaseModel):
    question: str = Field(..., min_length=10, max_length=2000)
    context: str = Field(default="", max_length=3000)
    decision_goal: str = Field(default="", max_length=500)


class InputSummary(BaseModel):
    question: str
    context: str
    decision_goal: str
    word_count: int


class ResearcherOutput(BaseModel):
    clarified_problem: str
    assumptions: List[str]
    evaluation_criteria: List[str]
    research_framing: List[str]


class AnalystOutput(BaseModel):
    market_attractiveness: List[str]
    feasibility: List[str]
    user_pain_points: List[str]
    risks: List[str]
    opportunity_summary: str


class SkepticOutput(BaseModel):
    strongest_objections: List[str]
    weak_assumptions: List[str]
    missing_evidence: List[str]
    failure_modes: List[str]


class DecisionOutput(BaseModel):
    verdict: str
    confidence_score: int = Field(..., ge=1, le=10)
    rationale: List[str]
    top_next_actions: List[str] = Field(..., min_length=3, max_length=3)
    decision_changing_evidence: List[str]


class AgentRun(BaseModel):
    agent: str
    started_at: str
    completed_at: str
    duration_ms: int


class MetricsOutput(BaseModel):
    word_count: int
    agent_count: int
    estimated_time_saved_minutes: int
    total_runtime_ms: int


class AnalysisResponse(BaseModel):
    input_summary: InputSummary
    researcher: ResearcherOutput
    analyst: AnalystOutput
    skeptic: SkepticOutput
    decision: DecisionOutput
    metrics: MetricsOutput
    steps: List[AgentRun]


class RecentRun(BaseModel):
    id: int
    question: str
    decision_verdict: str
    created_at: str
