# Hiring and onboarding prototype

This FastAPI and React prototype separates onboarding tasks from the user interface.

[Can a parser tell age from experience?](https://danlikendy.github.io/ai-hr-automation-project/) · [Implementation](prototype/backend/app/services/resume_parser.py)

## Local development

```sh
cd prototype/backend
python3.12 -m venv .venv
source .venv/bin/activate
pip install -r requirements.txt
uvicorn app.main:app --host 127.0.0.1 --port 8765
```

In a second shell run npm install and npm run dev inside prototype/frontend. Use the URL printed by Vite. Use synthetic records only. This prototype has not been validated for employment decisions.

## Inspect the evidence

A number followed by “years” can describe a person’s age, a project or a job. The prototype looks for an explicit experience phrase before extracting a duration.

Open the [interactive example](https://danlikendy.github.io/ai-hr-automation-project/) with its default inputs. The first example returns 3.5 years. In the second, forest does not trigger REST and MySQL does not trigger SQL. Python still appears because the matcher cannot interpret negation.

This browser port illustrates the Python rules for skill aliases and experience. Unicode word boundaries can differ. It skips contact extraction and generates no suitability score. A person must check the source text.
