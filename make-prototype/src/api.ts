export type ApiErrorPayload = {
  code: string;
  message: string;
};

export class SchemeNavigatorApiError extends Error {
  status: number;
  code: string;

  constructor(status: number, payload?: ApiErrorPayload) {
    super(payload?.message ?? 'The Scheme Navigator API request failed.');
    this.name = 'SchemeNavigatorApiError';
    this.status = status;
    this.code = payload?.code ?? 'request_failed';
  }
}

export type TypedProfileAnswer = {
  value: string | number | boolean | null;
  answer_state: 'provided' | 'not_sure' | 'not_provided';
  assertion_kind: 'self_reported';
  evidence_ids: [];
  verification_status: 'unverified';
};

export type TypedProfile = {
  contract_version: '1.1';
  answers: Record<string, TypedProfileAnswer>;
  evidence: [];
};

export type SourceReference = {
  source_id: string;
  source_version_id: string;
  publisher: string;
  title: string;
  official_url: string;
  source_locator: string | null;
  source_verification_status: string;
  claim_verification_status: string;
};

export type AssessmentCondition = {
  rule_id: string;
  scheme_id: string;
  label: string;
  status: 'Satisfied' | 'Not satisfied' | 'Unknown';
  applicability: 'applicable' | 'not_applicable' | 'unknown';
  reason: string | null;
  uncertainty_reason: string | null;
  input_facts: Array<{
    field_id: string;
    answer_state: string;
    assertion_kind: string | null;
    verification_status: string | null;
    evidence_ids: string[];
  }>;
  evidence: unknown[];
  missing_information: string[];
  source_references: SourceReference[];
};

export type AssessmentResult = {
  scheme_id: string;
  outcome: 'Potential match' | 'More information needed' | 'Not a match on known criteria';
  status: string;
  checks: Record<string, string>;
  check_details: Record<string, string>;
  reasons: string[];
  next_steps: string[];
  conditions: AssessmentCondition[];
  missing_information: string[];
  source_references: SourceReference[];
  catalog_version: string;
  schema_version: string;
  evaluator_version: string;
};

export type SchemeSummary = {
  id: string;
  name: string;
  jurisdiction: string;
  authority_id: string;
  support_type: 'loan' | 'credit_guarantee' | 'certification' | 'capital_subsidy' | 'ipr_reimbursement';
  summary: string;
  official_scheme_url: string;
  current_status: string;
  cautions: string[];
  missing_information: string[];
  benefit: string;
  next_steps: string[];
  kind: string;
  url: string;
};

export type SchemeDetails = {
  scheme: SchemeSummary;
  authority: {
    id: string;
    name: string;
    jurisdiction: string;
    relationship_note: string;
  };
  benefits: Array<{
    id: string;
    name: string;
    display_text: string;
    verification_status: string;
    uncertainty_note: string;
  }>;
  activities: Array<{
    id: string;
    activity_name: string;
    inclusion: boolean;
    verification_status: string;
    note: string;
  }>;
  documents: Array<{
    id: string;
    name: string;
    requirement_status: string;
    description: string;
    verification_status: string;
  }>;
  application_steps: Array<{
    id: string;
    order: number;
    description: string;
    url: string | null;
    verification_status: string;
  }>;
  sources: Array<{
    id: string;
    publisher: string;
    title: string;
    official_url: string;
    checked_at: string;
    relevant_section: string | null;
    verification_status: string;
  }>;
  catalog_version: string;
  schema_version: string;
};

export type DiscoveryResult = {
  scheme_id: string;
  scheme_name: string;
  support_type: string;
  route_relevance: 'possible' | 'needs_user_choice';
  why_suggested: string[];
  what_is_unresolved: string[];
  next_step: string;
};

export type ExplanationResult = {
  text: string;
  source_ids: string[];
  mode: 'deterministic' | 'deterministic_fallback' | 'ai_generated';
  fallback_reason: string;
  summary: string;
  why_relevant: string;
  conditions_satisfied: AssessmentCondition[];
  conditions_not_satisfied: AssessmentCondition[];
  conditions_unknown: AssessmentCondition[];
  missing_information: string[];
  benefits: unknown[];
  documents: unknown[];
  application_steps: unknown[];
  unverified_claims: unknown[];
  source_references: SourceReference[];
  limitations: string[];
  scheme_id: string;
  scheme_name: string;
  assessment_outcome: string;
};

export type FollowUpResult = {
  text: string;
  source_ids: string[];
  source_references: SourceReference[];
  mode: 'deterministic_fallback' | 'ai_generated';
  fallback_reason: string;
};

const configuredBaseUrl = (import.meta.env.VITE_API_BASE_URL as string | undefined)?.trim();
export const API_BASE_URL = configuredBaseUrl ? configuredBaseUrl.replace(/\/$/, '') : '';

async function request<T>(path: string, init?: RequestInit): Promise<T> {
  let response: Response;
  try {
    response = await fetch(`${API_BASE_URL}${path}`, {
      ...init,
      headers: {
        ...(init?.body ? {'Content-Type': 'application/json'} : {}),
        ...init?.headers,
      },
    });
  } catch {
    throw new SchemeNavigatorApiError(0, {
      code: 'network_error',
      message: 'The Scheme Navigator API is unavailable.',
    });
  }

  let body: unknown = null;
  try {
    body = await response.json();
  } catch {
    throw new SchemeNavigatorApiError(response.status, {
      code: 'invalid_response',
      message: 'The API returned a response that could not be read.',
    });
  }

  if (!response.ok) {
    const payload = body as {error?: ApiErrorPayload};
    throw new SchemeNavigatorApiError(response.status, payload.error);
  }
  return body as T;
}

export const api = {
  health: () => request<{status: string; catalog_version: string; schema_version: string; evaluator_version: string}>('/api/v1/health'),
  schemes: () => request<{schemes: SchemeSummary[]; catalog_version: string; schema_version: string}>('/api/v1/schemes'),
  scheme: (schemeId: string) => request<SchemeDetails>(`/api/v1/schemes/${encodeURIComponent(schemeId)}`),
  discover: (profile: TypedProfile, supportNeeds: string[]) =>
    request<{results: DiscoveryResult[]; catalog_version: string; schema_version: string}>('/api/v1/discovery', {
      method: 'POST',
      body: JSON.stringify({profile, support_needs: supportNeeds}),
    }),
  assess: (schemeId: string, profile: TypedProfile) =>
    request<AssessmentResult>('/api/v1/assessments', {
      method: 'POST',
      body: JSON.stringify({scheme_id: schemeId, profile}),
    }),
  explain: (schemeId: string, profile: TypedProfile, freeTierConfirmed: boolean) =>
    request<ExplanationResult>(`/api/v1/assessments/${encodeURIComponent(schemeId)}/explanation`, {
      method: 'POST',
      body: JSON.stringify({profile, free_tier_confirmed: freeTierConfirmed}),
    }),
  followUp: (schemeId: string, profile: TypedProfile, question: string, freeTierConfirmed: boolean) =>
    request<FollowUpResult>(`/api/v1/assessments/${encodeURIComponent(schemeId)}/follow-up`, {
      method: 'POST',
      body: JSON.stringify({profile, question, free_tier_confirmed: freeTierConfirmed}),
    }),
  createAssessmentRecord: (schemeId: string, profile: TypedProfile) =>
    request<{record: unknown; serialized: string}>('/api/v1/assessment-records', {
      method: 'POST',
      body: JSON.stringify({scheme_id: schemeId, profile}),
    }),
  replayAssessmentRecord: (record: unknown) =>
    request<{replayed: AssessmentResult}>('/api/v1/assessment-records/replay', {
      method: 'POST',
      body: JSON.stringify({record}),
    }),
};
