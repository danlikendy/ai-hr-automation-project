from __future__ import annotations

from app.data import get_vacancy
from app.models import OnboardingResponse, OnboardingStep


def _base_steps_dept(department: str) -> list[OnboardingStep]:
    common = [
        OnboardingStep(
            week=1,
            title="Доступы и инфраструктура",
            description="Учётная запись, почта, VPN, политики ИБ, рабочее место.",
            owner="IT / Администратор",
            success_criteria="Все обязательные доступы выданы, вход в корпоративные системы подтверждён.",
        ),
        OnboardingStep(
            week=1,
            title="Вводный инструктаж и знакомство с командой",
            description="Встреча с непосредственным руководителем, план на испытательный срок.",
            owner="Руководитель / HR",
            success_criteria="Зафиксированы цели на 30/60/90 дней, назначен наставник.",
        ),
    ]
    if "разработк" in department.lower() or "data" in department.lower():
        common.append(
            OnboardingStep(
                week=2,
                title="Репозитории и стандарты разработки",
                description="Онбординг в Git, code review, CI/CD, стайлгайды.",
                owner="Тимлид",
                success_criteria="Первый merge request в тестовую ветку прошёл ревью.",
            )
        )
    else:
        common.append(
            OnboardingStep(
                week=2,
                title="Кадровые процессы и регламенты",
                description="1С:ЗУП, отпуска, табель, внутренние HR-сервисы.",
                owner="HR BP",
                success_criteria="Сотрудник самостоятельно оформляет типовой кадровый запрос в системе.",
            )
        )
    return common


def build_onboarding_plan(
    vacancy_id: str,
    missing_skills: list[str],
    candidate_name: str | None,
    role_focus: str | None,
) -> OnboardingResponse:
    vac = get_vacancy(vacancy_id)
    if not vac:
        raise ValueError("vacancy_not_found")

    focus = role_focus or vac["title"]
    steps = _base_steps_dept(vac["department"])

    # Персонализация по пробелам
    week = 3
    for gap in missing_skills[:4]:
        steps.append(
            OnboardingStep(
                week=week,
                title=f"Закрытие пробела: {gap}",
                description=(
                    f"Индивидуальный мини-план: теория, практическое задание и ревью с наставником по теме «{gap}»."
                ),
                owner="Наставник / Руководитель",
                success_criteria="Зафиксирован результат проверки (тест, демо, code review).",
            )
        )
        week += 1

    steps.append(
        OnboardingStep(
            week=min(week, 8),
            title="Промежуточная оценка и обратная связь",
            description="Сводная сессия с HR и руководителем, корректировка траектории.",
            owner="HR BP",
            success_criteria="Заполнены чек-листы адаптации, зафиксированы дальнейшие цели.",
        )
    )

    name_bit = f" ({candidate_name})" if candidate_name else ""
    rationale = (
        f"Программа сформирована для роли «{focus}»{name_bit} с учётом выявленных при скрининге пробелов "
        f"({len(missing_skills)} компетенций). Базовые шаги отражают специфику подразделения «{vac['department']}»."
    )

    return OnboardingResponse(
        program_title=f"План адаптации: {vac['title']}",
        role_focus=focus,
        steps=sorted(steps, key=lambda s: (s.week, s.title)),
        rationale=rationale,
    )
