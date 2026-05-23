import type { AnalyzeResponse, OnboardingResponse, Vacancy } from './types';

const json = async <T>(r: Response): Promise<T> => {
  if (!r.ok) {
    const t = await r.text();
    throw new Error(t || r.statusText);
  }
  return r.json() as Promise<T>;
};

export async function fetchVacancies(): Promise<Vacancy[]> {
  return json<Vacancy[]>(await fetch('/api/vacancies'));
}

export async function analyzeResume(vacancyId: string, resumeText: string): Promise<AnalyzeResponse> {
  return json<AnalyzeResponse>(
    await fetch('/api/analyze', {
      method: 'POST',
      headers: { 'Content-Type': 'application/json' },
      body: JSON.stringify({ vacancy_id: vacancyId, resume_text: resumeText }),
    })
  );
}

export async function fetchOnboarding(
  vacancyId: string,
  missingSkills: string[],
  candidateName?: string
): Promise<OnboardingResponse> {
  return json<OnboardingResponse>(
    await fetch('/api/onboarding', {
      method: 'POST',
      headers: { 'Content-Type': 'application/json' },
      body: JSON.stringify({
        vacancy_id: vacancyId,
        missing_skills: missingSkills,
        candidate_name: candidateName || null,
      }),
    })
  );
}
