import type { Profile } from './schemes';
import type { TypedProfile, TypedProfileAnswer } from './api';

const SELF_REPORTED = {
  assertion_kind: 'self_reported' as const,
  evidence_ids: [] as [],
  verification_status: 'unverified' as const,
};

function answer(value: string | number | boolean | null, state: TypedProfileAnswer['answer_state'] = 'provided'): TypedProfileAnswer {
  return {
    value,
    answer_state: state,
    ...SELF_REPORTED,
  };
}

function triState(value: string): TypedProfileAnswer {
  if (value === 'Yes') return answer(true);
  if (value === 'No') return answer(false);
  if (value === 'Not sure') return answer(null, 'not_sure');
  return answer(null, 'not_provided');
}

function provided(value: string): boolean {
  return Boolean(value.trim()) && value !== 'Not sure';
}

export function canonicalSchemeId(frontendId: string): string {
  const ids: Record<string, string> = {
    mudra: 'IN-CENTRAL-001',
    cgtmse: 'IN-CENTRAL-002',
    zed: 'IN-CENTRAL-003',
    micro: 'KA-STATE-001',
    small: 'KA-STATE-002',
  };
  return ids[frontendId] ?? frontendId;
}

export function frontendSchemeId(canonicalId: string): string {
  const ids: Record<string, string> = {
    'IN-CENTRAL-001': 'mudra',
    'IN-CENTRAL-002': 'cgtmse',
    'IN-CENTRAL-003': 'zed',
    'KA-STATE-001': 'micro',
    'KA-STATE-002': 'small',
  };
  return ids[canonicalId] ?? canonicalId;
}

export function toTypedProfile(profile: Profile): TypedProfile {
  const answers: Record<string, TypedProfileAnswer> = {};
  const set = (field: string, value: TypedProfileAnswer) => {
    answers[field] = value;
  };

  set('activity', provided(profile.activityDetail || profile.activity)
    ? answer((profile.activityDetail || profile.activity).trim())
    : provided(profile.operation)
      ? answer(profile.operation)
      : answer(null, 'not_provided'));

  const sizeMap: Record<string, string> = {
    'Micro enterprise': 'Micro',
    'Small enterprise': 'Small',
    'Medium enterprise': 'Medium',
  };
  set('enterprise_size', sizeMap[profile.size]
    ? answer(sizeMap[profile.size])
    : profile.size === 'Not sure'
      ? answer(null, 'not_sure')
      : answer(null, 'not_provided'));

  set('enterprise_size_verified', answer(null, 'not_provided'));
  set('udyam', triState(profile.udyam));
  set('manufacturing', profile.operation === 'Manufacturing'
    ? answer(true)
    : profile.operation === 'Trading' || profile.operation === 'Services'
      ? answer(false)
      : profile.operation === 'Other'
        ? answer(null, 'not_sure')
        : answer(null, 'not_provided'));

  set('income_generating', answer(null, 'not_provided'));

  set('state', profile.state === 'Karnataka'
    ? answer('Karnataka')
    : profile.state === 'Other state'
      ? answer('Other')
      : profile.state === 'Not sure'
        ? answer(null, 'not_sure')
        : answer(null, 'not_provided'));

  const loanAmount = Number(profile.amount);
  set('loan_amount_lakh', profile.loan === 'Yes' && profile.amount.trim() && Number.isFinite(loanAmount) && loanAmount >= 0
    ? answer(loanAmount / 100000)
    : answer(null, 'not_provided'));

  set('prior_tarun_repaid', profile.tarun === 'Repaid in full'
    ? answer(true)
    : profile.tarun === 'Existing Tarun loan'
      ? answer(false)
      : profile.tarun === 'No'
        ? answer(false)
        : profile.tarun === 'Not sure'
          ? answer(null, 'not_sure')
          : answer(null, 'not_provided'));

  set('participating_lender', answer(null, 'not_provided'));
  set('industrial_activity', answer(null, 'not_provided'));

  const investmentMap: Record<string, string> = {
    'Within 3 months': 'New unit / new investment planned',
    'Within 6 months': 'Expansion / modernisation with additional new assets',
    'Within 12 months': 'Expansion / modernisation with additional new assets',
  };
  set('investment_stage', profile.investmentPlanned === 'Yes'
    ? answer(investmentMap[profile.timing] ?? 'New unit / new investment planned')
    : profile.investmentPlanned === 'No'
      ? answer('Existing operations only')
      : answer(null, 'not_provided'));

  set('qualifying_new_assets', answer(null, 'not_provided'));
  set('zone_confirmed', answer(null, 'not_provided'));
  set('guidelines_verified', answer(null, 'not_provided'));

  return {
    contract_version: '1.1',
    answers,
    evidence: [],
  };
}

export function supportNeedsForProfile(profile: Profile): string[] {
  const needs = new Set<string>();
  if (profile.loan === 'Yes' || profile.needs.includes('Working capital')) {
    needs.add('loan');
  }
  if (profile.needs.includes('Working capital')) {
    needs.add('working_capital');
  }
  if (profile.needs.includes('Quality certification')) {
    needs.add('certification');
  }
  if (profile.needs.includes('Machinery and equipment') || profile.investmentPlanned === 'Yes') {
    needs.add('machinery_or_technology');
  }
  if (profile.investmentPlanned === 'Yes') {
    needs.add('capital_support');
  }
  return [...needs];
}
