# Прототип системы автоматизации найма и адаптации

Двухкомпонентное приложение: REST API (FastAPI) и веб-интерфейс (React, Vite).

## Требования

- Python 3.12 или 3.11 (для сборки колёс `pydantic-core` не рекомендуется Python 3.14 без готовых бинарных сборок)
- Node.js 20+

## Запуск

Терминал 1 — API (порт 8765):

```bash
cd prototype/backend
python3.12 -m venv .venv   # либо python3.11
source .venv/bin/activate   # Windows: .venv\Scripts\activate
pip install -r requirements.txt
uvicorn app.main:app --reload --host 127.0.0.1 --port 8765
```

Терминал 2 — интерфейс (порт 5174, прокси на API):

```bash
cd prototype/frontend
npm install
npm run dev
```

Откройте в браузере: **http://localhost:5180** (или `http://127.0.0.1:5180` после настройки `host: true` в `vite.config.ts`). Порт зафиксирован в `npm run dev`; при ошибке «port in use» освободите порт или измените его в `package.json` и `vite.config.ts`.

## Конечные точки API

| Метод | Путь | Назначение |
|--------|------|------------|
| GET | `/api/health` | Проверка доступности |
| GET | `/api/vacancies` | Список демонстрационных вакансий |
| POST | `/api/analyze` | Разбор резюме и скоринг по `vacancy_id` |
| POST | `/api/onboarding` | План адаптации по пробелам компетенций |
