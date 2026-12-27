from __future__ import annotations

import re
from collections.abc import Iterable

from app.models import ParsedResume, SkillHit

# Нормализованный справочник навыков (синонимы → каноническая форма)
SKILL_ALIASES: dict[str, str] = {
    "python": "Python",
    "питон": "Python",
    "fastapi": "FastAPI",
    "django": "Django",
    "flask": "Flask",
    "postgresql": "PostgreSQL",
    "postgres": "PostgreSQL",
    "mysql": "MySQL",
    "docker": "Docker",
    "kubernetes": "Kubernetes",
    "k8s": "Kubernetes",
    "redis": "Redis",
    "rest": "REST API",
    "rest api": "REST API",
    "asyncio": "asyncio",
    "grpc": "gRPC",
    "prometheus": "Prometheus",
    "pytorch": "PyTorch",
    "tensorflow": "TensorFlow",
    "nlp": "NLP",
    "обработка естественного языка": "NLP",
    "mlops": "MLOps",
    "machine learning": "ML",
    "машинное обучение": "ML",
    "рекрутинг": "Рекрутинг",
    "подбор персонала": "Рекрутинг",
    "онбординг": "Онбординг",
    "адаптация": "Онбординг",
    "kpi": "KPI",
    "1с зуп": "1С:ЗУП",
    "1с": "1С:ЗУП",
    "зуп": "1С:ЗУП",
    "трудовое право": "Трудовое право",
    "тк рф": "Трудовое право",
    "коммуникации": "Коммуникации",
    "people analytics": "People Analytics",
    "lms": "LMS",
    "enps": "eNPS",
    "typescript": "TypeScript",
    "react": "React",
    "vue": "Vue",
    "sql": "SQL",
    "git": "Git",
    "ci/cd": "CI/CD",
    "jenkins": "CI/CD",
    "gitlab": "GitLab",
    "transformers": "Transformers (HF)",
    "huggingface": "Transformers (HF)",
}

EMAIL_RE = re.compile(r"[a-zA-Z0-9._%+-]+@[a-zA-Z0-9.-]+\.[a-zA-Z]{2,}")
PHONE_RE = re.compile(
    r"(?:\+?\d[\d\s\-()]{8,}\d)",
    re.UNICODE,
)
EXP_YEARS_RE = re.compile(
    r"(?:\bопыт(?: работы)?|\b(?:work )?experience)\s*[:—-]?\s*"
    r"(\d{1,2}(?:[.,]\d+)?)\+?\s*(?:лет|года?|years?)\b"
    r"|(?<![\w.,])(\d{1,2}(?:[.,]\d+)?)\+?\s*(?:лет|года?|years?)\s+"
    r"(?:опыта|стажа|(?:of )?(?:work )?experience)\b",
    re.IGNORECASE,
)


def _normalize_text(text: str) -> str:
    return re.sub(r"\s+", " ", text.lower().strip())


def _find_skills(text_norm: str) -> list[SkillHit]:
    hits: list[SkillHit] = []
    seen: set[str] = set()
    # длинные ключи первыми, чтобы «rest api» не съедалось отдельным «api»
    for alias in sorted(SKILL_ALIASES.keys(), key=len, reverse=True):
        match = re.search(r"(?<!\w)" + re.escape(alias) + r"(?!\w)", text_norm)
        if match:
            canon = SKILL_ALIASES[alias]
            if canon in seen:
                continue
            seen.add(canon)
            idx = match.start()
            start = max(0, idx - 40)
            end = min(len(text_norm), idx + len(alias) + 40)
            evidence = text_norm[start:end].strip()
            hits.append(SkillHit(skill=alias, normalized=canon, evidence=evidence))
    return hits


def _estimate_experience_years(text: str) -> float | None:
    match = EXP_YEARS_RE.search(_normalize_text(text))
    if not match:
        return None
    value = match.group(1) or match.group(2)
    return float(value.replace(",", "."))


def _summary_bullets(text: str, skills: Iterable[str], max_bullets: int = 5) -> list[str]:
    lines = [ln.strip() for ln in text.replace("\r", "").split("\n") if ln.strip()]
    bullets: list[str] = []
    skill_set = {s.lower() for s in skills}
    for ln in lines:
        if len(ln) < 12:
            continue
        low = ln.lower()
        if any(sk in low for sk in skill_set):
            bullets.append(ln[:200])
        if len(bullets) >= max_bullets:
            break
    if not bullets and lines:
        bullets = lines[:max_bullets]
    return bullets


def parse_resume(resume_text: str) -> ParsedResume:
    text_norm = _normalize_text(resume_text)
    emails = sorted(set(EMAIL_RE.findall(resume_text)))
    phones = sorted({p.strip() for p in PHONE_RE.findall(resume_text) if len(re.sub(r"\D", "", p)) >= 10})
    skill_hits = _find_skills(text_norm)
    years = _estimate_experience_years(resume_text)
    bullets = _summary_bullets(resume_text, [h.normalized for h in skill_hits])
    return ParsedResume(
        emails=emails,
        phones=phones,
        detected_skills=skill_hits,
        experience_years_estimate=years,
        summary_bullets=bullets,
    )
