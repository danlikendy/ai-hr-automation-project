from __future__ import annotations

from app.data import get_vacancy
from app.models import MatchResult, ParsedResume, ScoreCriterion


def _norm_skill(s: str) -> str:
    return s.strip().lower()


def score_candidate(parsed: ParsedResume, vacancy_id: str) -> MatchResult:
    vac = get_vacancy(vacancy_id)
    if not vac:
        raise ValueError("vacancy_not_found")

    candidate_skills = {_norm_skill(h.normalized) for h in parsed.detected_skills}
    required = [_norm_skill(s) for s in vac["required_skills"]]
    nice = [_norm_skill(s) for s in vac.get("nice_to_have", [])]

    matched_req = [s for s in required if s in candidate_skills]
    matched_nice = [s for s in nice if s in candidate_skills]
    missing_required = [s for s in required if s not in candidate_skills]

    # Веса: обязательные навыки суммарно 70%, nice-to-have 20%, опыт 10%
    n_req = max(len(required), 1)
    per_req = 70.0 / n_req
    req_contrib = per_req * len(matched_req)

    n_nice = max(len(nice), 1) if nice else 1
    per_nice = 20.0 / n_nice if nice else 0.0
    nice_contrib = per_nice * len(matched_nice) if nice else 0.0

    exp = parsed.experience_years_estimate
    exp_contrib = 0.0
    exp_detail = "Опыт в годах не выделен из текста эвристикой."
    if exp is not None:
        # порог «достаточно» для senior-позиций в демо — 3 года
        threshold = 3.0
        ratio = min(exp / threshold, 1.0)
        exp_contrib = 10.0 * ratio
        exp_detail = f"Оценка стажа: {exp:g} г.; порог демо-модели: {threshold:g} г."

    total = min(100.0, req_contrib + nice_contrib + exp_contrib)

    criteria: list[ScoreCriterion] = [
        ScoreCriterion(
            code="required_skills",
            label="Соответствие обязательным компетенциям",
            weight=70.0,
            matched=len(matched_req) == len(required) and len(required) > 0,
            contribution=round(req_contrib, 2),
            detail=f"Покрыто {len(matched_req)} из {len(required)}: {', '.join(matched_req) or '—'}",
        ),
        ScoreCriterion(
            code="nice_skills",
            label="Дополнительные компетенции",
            weight=20.0,
            matched=bool(matched_nice),
            contribution=round(nice_contrib, 2),
            detail=f"Совпадения: {', '.join(matched_nice) or 'нет'}",
        ),
        ScoreCriterion(
            code="experience",
            label="Релевантный опыт (эвристика по тексту)",
            weight=10.0,
            matched=exp is not None and (exp or 0) >= 3,
            contribution=round(exp_contrib, 2),
            detail=exp_detail,
        ),
    ]

    shortlist = total >= 55.0 and len(missing_required) <= max(1, len(required) // 2)

    return MatchResult(
        vacancy_id=vacancy_id,
        total_score=round(total, 2),
        criteria=criteria,
        missing_required=[s for s in vac["required_skills"] if _norm_skill(s) not in candidate_skills],
        shortlist_recommendation=shortlist,
    )
