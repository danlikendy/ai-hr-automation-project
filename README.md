# Hiring and onboarding prototype

This FastAPI and React prototype separates onboarding tasks from the user interface. The example explores scheduling with synthetic durations.

[Interactive example](https://danlikendy.github.io/ai-hr-automation-project/) · [Code reference](prototype/backend/app/main.py)

## Local development

```sh
cd prototype/backend
python3.12 -m venv .venv
source .venv/bin/activate
pip install -r requirements.txt
uvicorn app.main:app --host 127.0.0.1 --port 8765
```

In a second shell run npm install and npm run dev inside prototype/frontend. Use the URL printed by Vite. Use synthetic records only. This prototype has not been validated for employment decisions.

## Example

Assume account setup and equipment preparation can run concurrently. Orientation starts after both finish. The longer task determines the wait. The example runs entirely in the browser and uses synthetic inputs.
