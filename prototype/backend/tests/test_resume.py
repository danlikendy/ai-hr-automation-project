from app.services.resume_parser import parse_resume


def test_age_is_not_experience():
    assert parse_resume("Возраст 25 лет").experience_years_estimate is None
    assert parse_resume("Возраст 25 лет. Опыт работы: 2,5 года").experience_years_estimate == 2.5
    assert parse_resume("30 years old, 4 years of experience").experience_years_estimate == 4


def test_skill_names_must_be_distinct_terms():
    hits = parse_resume("FastAPI, PostgreSQL, GitLab, forestry").detected_skills
    assert {hit.normalized for hit in hits} == {"FastAPI", "PostgreSQL", "GitLab"}
    assert {h.normalized for h in parse_resume("REST API, SQL").detected_skills} == {"REST API", "SQL"}
