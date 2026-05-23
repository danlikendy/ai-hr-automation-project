from __future__ import annotations

from fastapi import FastAPI, HTTPException
from fastapi.middleware.cors import CORSMiddleware

from app.data import VACANCIES, get_vacancy
from app.models import AnalyzeRequest, AnalyzeResponse, OnboardingRequest, OnboardingResponse, VacancyOut
from app.services.onboarding import build_onboarding_plan
from app.services.resume_parser import parse_resume
from app.services.scoring import score_candidate

app = FastAPI(title="HR Automation Prototype API", version="0.1.0")

app.add_middleware(
    CORSMiddleware,
    allow_origins=[
        "http://localhost:5173",
        "http://localhost:5174",
        "http://localhost:5180",
        "http://127.0.0.1:5173",
        "http://127.0.0.1:5174",
        "http://127.0.0.1:5180",
    ],
    allow_credentials=True,
    allow_methods=["*"],
    allow_headers=["*"],
)


@app.get("/api/health")
def health():
    return {"status": "ok"}


@app.get("/api/vacancies", response_model=list[VacancyOut])
def list_vacancies():
    return [VacancyOut(**v) for v in VACANCIES]


@app.get("/api/vacancies/{vacancy_id}", response_model=VacancyOut)
def one_vacancy(vacancy_id: str):
    v = get_vacancy(vacancy_id)
    if not v:
        raise HTTPException(status_code=404, detail="Vacancy not found")
    return VacancyOut(**v)


@app.post("/api/analyze", response_model=AnalyzeResponse)
def analyze(body: AnalyzeRequest):
    if not get_vacancy(body.vacancy_id):
        raise HTTPException(status_code=404, detail="Vacancy not found")
    parsed = parse_resume(body.resume_text)
    try:
        match = score_candidate(parsed, body.vacancy_id)
    except ValueError:
        raise HTTPException(status_code=400, detail="Scoring failed")
    return AnalyzeResponse(parsed=parsed, match=match)


@app.post("/api/onboarding", response_model=OnboardingResponse)
def onboarding(body: OnboardingRequest):
    if not get_vacancy(body.vacancy_id):
        raise HTTPException(status_code=404, detail="Vacancy not found")
    try:
        return build_onboarding_plan(
            body.vacancy_id,
            body.missing_skills,
            body.candidate_name,
            body.role_focus,
        )
    except ValueError:
        raise HTTPException(status_code=400, detail="Onboarding build failed")
