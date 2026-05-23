import { useCallback, useEffect, useMemo, useState } from 'react';
import { analyzeResume, fetchOnboarding, fetchVacancies } from './api';
import type { AnalyzeResponse, OnboardingResponse, Vacancy } from './types';

const DEMO_RESUME = `Иванов Алексей — Senior Python Developer
Email: alex.ivanov@example.com | +7 (903) 123-45-67
Опыт работы — 5 лет в продуктовых командах.

Стек: Python, FastAPI, asyncio, PostgreSQL, Docker, REST API, Redis, Git, CI/CD.
Проектировал микросервисы, оптимизировал запросы к БД, внедрял наблюдаемость (Prometheus).

Цель: развитие в направлении высоконагруженных сервисов и MLOps-интеграций.`;

type Tab = 'vacancy' | 'analyze' | 'shortlist' | 'onboarding';

function TabButton({
  active,
  onClick,
  children,
}: {
  active: boolean;
  onClick: () => void;
  children: React.ReactNode;
}) {
  return (
    <button
      type="button"
      onClick={onClick}
      className={`rounded-lg px-4 py-2 text-sm font-medium transition-colors ${
        active
          ? 'bg-accent text-white shadow-card'
          : 'bg-surface-muted text-ink-muted hover:bg-slate-200/80'
      }`}
    >
      {children}
    </button>
  );
}

export default function App() {
  const [tab, setTab] = useState<Tab>('vacancy');
  const [vacancies, setVacancies] = useState<Vacancy[]>([]);
  const [vacancyId, setVacancyId] = useState<string>('');
  const [resumeText, setResumeText] = useState(DEMO_RESUME);
  const [loading, setLoading] = useState(false);
  const [error, setError] = useState<string | null>(null);
  const [result, setResult] = useState<AnalyzeResponse | null>(null);
  const [onb, setOnb] = useState<OnboardingResponse | null>(null);
  const [candidateName, setCandidateName] = useState('');

  useEffect(() => {
    fetchVacancies()
      .then((v) => {
        setVacancies(v);
        setVacancyId((id) => id || v[0]?.id || '');
      })
      .catch(() => setError('Не удалось загрузить вакансии. Запущен ли сервер API?'));
  }, []);

  const selectedVacancy = useMemo(
    () => vacancies.find((v) => v.id === vacancyId) ?? null,
    [vacancies, vacancyId]
  );

  const runAnalyze = useCallback(async () => {
    if (!vacancyId) return;
    setLoading(true);
    setError(null);
    setOnb(null);
    try {
      const r = await analyzeResume(vacancyId, resumeText);
      setResult(r);
      setTab('shortlist');
    } catch (e) {
      setError(e instanceof Error ? e.message : 'Ошибка анализа');
    } finally {
      setLoading(false);
    }
  }, [vacancyId, resumeText]);

  const runOnboarding = useCallback(async () => {
    if (!vacancyId || !result) return;
    setLoading(true);
    setError(null);
    try {
      const plan = await fetchOnboarding(
        vacancyId,
        result.match.missing_required,
        candidateName || undefined
      );
      setOnb(plan);
      setTab('onboarding');
    } catch (e) {
      setError(e instanceof Error ? e.message : 'Ошибка построения плана');
    } finally {
      setLoading(false);
    }
  }, [vacancyId, result, candidateName]);

  return (
    <div className="min-h-screen">
      <header className="border-b border-slate-200/80 bg-surface-card shadow-card">
        <div className="mx-auto flex max-w-6xl flex-col gap-4 px-4 py-6 sm:flex-row sm:items-center sm:justify-between">
          <div>
            <p className="text-xs font-semibold uppercase tracking-wider text-accent">Прототип системы</p>
            <h1 className="mt-1 font-sans text-2xl font-bold text-ink">Автоматизация найма и адаптации</h1>
            <p className="mt-1 max-w-xl text-sm text-ink-muted">
              Интеллектуальный разбор резюме, скоринг по вакансии с объяснением критериев и персонализированный план
              онбординга.
            </p>
          </div>
          <div className="flex flex-wrap gap-2">
            <TabButton active={tab === 'vacancy'} onClick={() => setTab('vacancy')}>
              Вакансия
            </TabButton>
            <TabButton active={tab === 'analyze'} onClick={() => setTab('analyze')}>
              Анализ резюме
            </TabButton>
            <TabButton active={tab === 'shortlist'} onClick={() => setTab('shortlist')}>
              Подбор
            </TabButton>
            <TabButton active={tab === 'onboarding'} onClick={() => setTab('onboarding')}>
              Адаптация
            </TabButton>
          </div>
        </div>
      </header>

      <main className="mx-auto max-w-6xl px-4 py-8">
        {error && (
          <div className="mb-6 rounded-xl border border-red-200 bg-red-50 px-4 py-3 text-sm text-red-800">
            {error}
          </div>
        )}

        {tab === 'vacancy' && selectedVacancy && (
          <section className="grid gap-6 lg:grid-cols-3">
            <div className="lg:col-span-2 rounded-2xl bg-surface-card p-6 shadow-card">
              <label className="block text-xs font-medium uppercase text-ink-subtle">Активная вакансия</label>
              <select
                className="mt-2 w-full rounded-xl border border-slate-200 bg-white px-3 py-2 text-sm font-medium text-ink shadow-sm focus:border-accent focus:outline-none focus:ring-2 focus:ring-accent/20"
                value={vacancyId}
                onChange={(e) => setVacancyId(e.target.value)}
              >
                {vacancies.map((v) => (
                  <option key={v.id} value={v.id}>
                    {v.title} — {v.department}
                  </option>
                ))}
              </select>
              <h2 className="mt-6 text-xl font-semibold text-ink">{selectedVacancy.title}</h2>
              <p className="mt-2 text-sm leading-relaxed text-ink-muted">{selectedVacancy.description}</p>
              <div className="mt-6 flex flex-wrap gap-2">
                {selectedVacancy.required_skills.map((s) => (
                  <span
                    key={s}
                    className="rounded-full bg-accent-soft px-3 py-1 text-xs font-medium text-accent"
                  >
                    {s}
                  </span>
                ))}
              </div>
              <p className="mt-4 text-xs text-ink-subtle">Дополнительно: {selectedVacancy.nice_to_have.join(', ')}</p>
            </div>
            <aside className="rounded-2xl bg-slate-900 p-6 text-slate-100 shadow-lift">
              <h3 className="text-sm font-semibold text-white">Контур обработки</h3>
              <ol className="mt-4 space-y-3 text-sm text-slate-300">
                <li>1. Нормализация текста и извлечение сущностей</li>
                <li>2. Сопоставление со справочником компетенций</li>
                <li>3. Взвешенный скоринг и shortlist</li>
                <li>4. Генерация плана адаптации по пробелам</li>
              </ol>
            </aside>
          </section>
        )}

        {tab === 'analyze' && (
          <section className="rounded-2xl bg-surface-card p-6 shadow-card">
            <div className="flex flex-col gap-4 sm:flex-row sm:items-end sm:justify-between">
              <div>
                <h2 className="text-lg font-semibold text-ink">Текст резюме</h2>
                <p className="text-sm text-ink-muted">Вставьте текст или отредактируйте демонстрационный пример.</p>
              </div>
              <button
                type="button"
                disabled={loading || !vacancyId}
                onClick={runAnalyze}
                className="rounded-xl bg-accent px-5 py-2.5 text-sm font-semibold text-white shadow-card disabled:opacity-50"
              >
                {loading ? 'Анализ…' : 'Запустить анализ'}
              </button>
            </div>
            <textarea
              className="mt-4 min-h-[280px] w-full rounded-xl border border-slate-200 bg-surface p-4 font-mono text-sm leading-relaxed text-ink shadow-inner focus:border-accent focus:outline-none focus:ring-2 focus:ring-accent/20"
              value={resumeText}
              onChange={(e) => setResumeText(e.target.value)}
            />
          </section>
        )}

        {tab === 'shortlist' && (
          <section className="grid gap-6 lg:grid-cols-5">
            <div className="lg:col-span-2 space-y-4">
              <div className="rounded-2xl bg-surface-card p-6 shadow-card">
                <h2 className="text-lg font-semibold text-ink">Итог скоринга</h2>
                {result ? (
                  <>
                    <div className="mt-4 flex items-baseline gap-2">
                      <span className="text-4xl font-bold text-ink">{result.match.total_score}</span>
                      <span className="text-sm text-ink-muted">/ 100</span>
                    </div>
                    <p
                      className={`mt-2 inline-flex rounded-full px-3 py-1 text-xs font-semibold ${
                        result.match.shortlist_recommendation
                          ? 'bg-emerald-50 text-emerald-800'
                          : 'bg-amber-50 text-amber-900'
                      }`}
                    >
                      {result.match.shortlist_recommendation
                        ? 'Рекомендация: включить в короткий список'
                        : 'Требуется ручная проверка рекрутёром'}
                    </p>
                    <div className="mt-6">
                      <p className="text-xs font-medium uppercase text-ink-subtle">Пробелы по обязательным навыкам</p>
                      <ul className="mt-2 list-inside list-disc text-sm text-ink-muted">
                        {result.match.missing_required.length === 0 ? (
                          <li className="text-ok">Нет критичных пробелов</li>
                        ) : (
                          result.match.missing_required.map((m) => <li key={m}>{m}</li>)
                        )}
                      </ul>
                    </div>
                    <div className="mt-6">
                      <label className="text-xs font-medium uppercase text-ink-subtle">Имя кандидата (для плана)</label>
                      <input
                        className="mt-1 w-full rounded-lg border border-slate-200 px-3 py-2 text-sm focus:border-accent focus:outline-none focus:ring-2 focus:ring-accent/20"
                        placeholder="Необязательно"
                        value={candidateName}
                        onChange={(e) => setCandidateName(e.target.value)}
                      />
                      <button
                        type="button"
                        disabled={loading}
                        onClick={runOnboarding}
                        className="mt-4 w-full rounded-xl bg-slate-900 py-2.5 text-sm font-semibold text-white disabled:opacity-50"
                      >
                        Сформировать план адаптации
                      </button>
                    </div>
                  </>
                ) : (
                  <p className="mt-4 text-sm text-ink-muted">Сначала выполните анализ на вкладке «Анализ резюме».</p>
                )}
              </div>
            </div>
            <div className="lg:col-span-3 space-y-4">
              {result && (
                <>
                  <div className="rounded-2xl bg-surface-card p-6 shadow-card">
                    <h3 className="text-sm font-semibold text-ink">Извлечённые данные</h3>
                    <dl className="mt-4 grid gap-3 text-sm sm:grid-cols-2">
                      <div>
                        <dt className="text-ink-subtle">E-mail</dt>
                        <dd className="font-medium text-ink">{result.parsed.emails.join(', ') || '—'}</dd>
                      </div>
                      <div>
                        <dt className="text-ink-subtle">Телефон</dt>
                        <dd className="font-medium text-ink">{result.parsed.phones.join(', ') || '—'}</dd>
                      </div>
                      <div>
                        <dt className="text-ink-subtle">Оценка стажа (эвристика)</dt>
                        <dd className="font-medium text-ink">
                          {result.parsed.experience_years_estimate != null
                            ? `${result.parsed.experience_years_estimate} лет`
                            : '—'}
                        </dd>
                      </div>
                    </dl>
                    <div className="mt-4">
                      <p className="text-xs font-medium uppercase text-ink-subtle">Навыки (нормализованные)</p>
                      <div className="mt-2 flex flex-wrap gap-2">
                        {result.parsed.detected_skills.map((h) => (
                          <span
                            key={h.normalized + h.skill}
                            title={h.evidence || undefined}
                            className="cursor-default rounded-lg bg-surface-muted px-2 py-1 text-xs font-medium text-ink"
                          >
                            {h.normalized}
                          </span>
                        ))}
                      </div>
                    </div>
                  </div>
                  <div className="rounded-2xl bg-surface-card p-6 shadow-card">
                    <h3 className="text-sm font-semibold text-ink">Объяснимость: вклад критериев</h3>
                    <ul className="mt-4 space-y-3">
                      {result.match.criteria.map((c) => (
                        <li
                          key={c.code}
                          className="rounded-xl border border-slate-100 bg-surface px-4 py-3 text-sm"
                        >
                          <div className="flex items-center justify-between gap-2">
                            <span className="font-medium text-ink">{c.label}</span>
                            <span className="tabular-nums text-ink-muted">
                              +{c.contribution.toFixed(1)} / {c.weight.toFixed(0)}
                            </span>
                          </div>
                          <p className="mt-1 text-xs text-ink-muted">{c.detail}</p>
                        </li>
                      ))}
                    </ul>
                  </div>
                </>
              )}
            </div>
          </section>
        )}

        {tab === 'onboarding' && (
          <section className="rounded-2xl bg-surface-card p-6 shadow-card">
            <h2 className="text-lg font-semibold text-ink">Персонализированная адаптация</h2>
            {onb ? (
              <>
                <p className="mt-2 text-sm text-ink-muted">{onb.program_title}</p>
                <p className="mt-4 text-sm leading-relaxed text-ink">{onb.rationale}</p>
                <div className="mt-8 space-y-4">
                  {onb.steps.map((s, i) => (
                    <div
                      key={`${s.week}-${i}`}
                      className="flex gap-4 rounded-xl border border-slate-100 bg-surface p-4"
                    >
                      <div className="flex h-10 w-10 shrink-0 items-center justify-center rounded-lg bg-accent-soft text-sm font-bold text-accent">
                        W{s.week}
                      </div>
                      <div>
                        <h3 className="font-semibold text-ink">{s.title}</h3>
                        <p className="mt-1 text-sm text-ink-muted">{s.description}</p>
                        <p className="mt-2 text-xs text-ink-subtle">
                          Ответственный: {s.owner}. Критерий: {s.success_criteria}
                        </p>
                      </div>
                    </div>
                  ))}
                </div>
              </>
            ) : (
              <p className="mt-4 text-sm text-ink-muted">
                План появится после скоринга — на вкладке «Подбор» нажмите «Сформировать план адаптации».
              </p>
            )}
          </section>
        )}
      </main>

      <footer className="border-t border-slate-200/80 py-6 text-center text-xs text-ink-subtle">
        Прототип ВКР · демонстрационные данные · API: FastAPI · UI: React
      </footer>
    </div>
  );
}
