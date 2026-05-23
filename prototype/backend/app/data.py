from __future__ import annotations

VACANCIES: list[dict] = [
    {
        "id": "vac-backend-senior",
        "title": "Senior Backend Engineer",
        "department": "Продуктовая разработка",
        "required_skills": [
            "python",
            "fastapi",
            "postgresql",
            "docker",
            "rest api",
            "asyncio",
        ],
        "nice_to_have": ["kubernetes", "redis", "prometheus", "grpc"],
        "description": (
            "Разработка высоконагруженных сервисов на Python, проектирование API, "
            "работа с реляционными БД и контейнеризацией. Опыт микросервисной архитектуры приветствуется."
        ),
    },
    {
        "id": "vac-hr-partner",
        "title": "HR Business Partner",
        "department": "Кадры и развитие",
        "required_skills": [
            "рекрутинг",
            "онбординг",
            "kpi",
            "1с зуп",
            "трудовое право",
            "коммуникации",
        ],
        "nice_to_have": ["people analytics", "lms", "опросы eNPS"],
        "description": (
            "Сопровождение полного цикла подбора, адаптации сотрудников, взаимодействие с руководителями, "
            "знание кадрового учёта и нормативной базы."
        ),
    },
    {
        "id": "vac-ml-engineer",
        "title": "ML Engineer",
        "department": "Data & AI",
        "required_skills": [
            "python",
            "pytorch",
            "mlops",
            "docker",
            "postgresql",
            "nlp",
        ],
        "nice_to_have": ["transformers", "kubernetes", "feature store"],
        "description": (
            "Внедрение и сопровождение моделей машинного обучения, построение пайплайнов обучения и инференса, "
            "работа с текстовыми данными."
        ),
    },
]


def get_vacancy(vid: str) -> dict | None:
    for v in VACANCIES:
        if v["id"] == vid:
            return v
    return None
