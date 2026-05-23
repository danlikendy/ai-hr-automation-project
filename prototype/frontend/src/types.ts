export type Vacancy = {
  id: string;
  title: string;
  department: string;
  required_skills: string[];
  nice_to_have: string[];
  description: string;
};

export type SkillHit = {
  skill: string;
  normalized: string;
  evidence: string | null;
};

export type ParsedResume = {
  emails: string[];
  phones: string[];
  detected_skills: SkillHit[];
  experience_years_estimate: number | null;
  summary_bullets: string[];
};

export type ScoreCriterion = {
  code: string;
  label: string;
  weight: number;
  matched: boolean;
  contribution: number;
  detail: string;
};

export type MatchResult = {
  vacancy_id: string;
  total_score: number;
  criteria: ScoreCriterion[];
  missing_required: string[];
  shortlist_recommendation: boolean;
};

export type AnalyzeResponse = {
  parsed: ParsedResume;
  match: MatchResult;
};

export type OnboardingStep = {
  week: number;
  title: string;
  description: string;
  owner: string;
  success_criteria: string;
};

export type OnboardingResponse = {
  program_title: string;
  role_focus: string;
  steps: OnboardingStep[];
  rationale: string;
};
