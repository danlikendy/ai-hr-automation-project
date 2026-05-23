from __future__ import annotations

from pydantic import BaseModel, Field


class VacancyOut(BaseModel):
    id: str
    title: str
    department: str
    required_skills: list[str]
    nice_to_have: list[str]
    description: str


class AnalyzeRequest(BaseModel):
    resume_text: str = Field(..., min_length=20)
    vacancy_id: str


class SkillHit(BaseModel):
    skill: str
    normalized: str
    evidence: str | None = None


class ParsedResume(BaseModel):
    emails: list[str]
    phones: list[str]
    detected_skills: list[SkillHit]
    experience_years_estimate: float | None
    summary_bullets: list[str]


class ScoreCriterion(BaseModel):
    code: str
    label: str
    weight: float
    matched: bool
    contribution: float
    detail: str


class MatchResult(BaseModel):
    vacancy_id: str
    total_score: float
    criteria: list[ScoreCriterion]
    missing_required: list[str]
    shortlist_recommendation: bool


class AnalyzeResponse(BaseModel):
    parsed: ParsedResume
    match: MatchResult


class OnboardingRequest(BaseModel):
    vacancy_id: str
    candidate_name: str | None = None
    missing_skills: list[str] = Field(default_factory=list)
    role_focus: str | None = None


class OnboardingStep(BaseModel):
    week: int
    title: str
    description: str
    owner: str
    success_criteria: str


class OnboardingResponse(BaseModel):
    program_title: str
    role_focus: str
    steps: list[OnboardingStep]
    rationale: str
