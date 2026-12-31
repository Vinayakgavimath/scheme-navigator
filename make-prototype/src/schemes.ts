export const needs = ['Working capital', 'Machinery and equipment', 'Technology upgrades', 'Quality certification', 'Business expansion', 'Intellectual property support'];
export const supportTypes = {
  Loans: 'Business loans',
  'Credit guarantees': 'Credit guarantees',
  Subsidies: 'Capital subsidies',
  Certification: 'Certification support',
  Other: 'Other assistance',
} as const;
export const steps = ['Business basics', 'Business classification', 'Location', 'Business operations', 'Business requirements', 'Investment and funding'];
export const disclaimer = 'Your result is preliminary guidance based on the information provided. Final eligibility and approval are determined by the relevant government authority or participating institution.';
export const blankProfile = { name: '', type: '', activity: '', industry: '', stage: '', size: '', udyam: '', udyamNumber: '', state: '', district: '', city: '', taluk: '', operation: '', activityDetail: '', needs: [] as string[], investmentPlanned: '', investment: '', investmentPurpose: '', timing: '', investmentStatus: '', investmentAsset: '', investmentLocation: '', loan: '', amount: '', loanPurpose: '', fundingTiming: '', tarun: '' };
export type Profile = typeof blankProfile;
export type FieldKey = Exclude<keyof Profile, 'needs'>;
export const sampleProfile: Profile = { ...blankProfile, name: 'Sharma Textiles', type: 'Sole proprietorship', activity: 'Garment production', industry: 'Textiles & apparel', stage: 'Operating business', size: 'Micro enterprise', state: 'Karnataka', district: 'Bengaluru Urban', city: 'Bengaluru', operation: 'Manufacturing', activityDetail: 'Ready-made garments', needs: ['Working capital', 'Machinery and equipment', 'Quality certification'], loan: 'Yes', amount: '500000' };
export const demoScenarios = [
  {id:'retail', label:'A · Retail working capital', profile:{...sampleProfile,name:'Demo A — Nila General Store',activity:'Grocery and household goods retail',industry:'Retail',operation:'Trading',activityDetail:'Groceries and household goods',taluk:'Bengaluru North',udyam:'Yes',needs:['Working capital'],loanPurpose:'Working capital',fundingTiming:'Within 3 months',investmentPlanned:'No'}},
  {id:'garments', label:'B · Garment machinery investment', profile:{...sampleProfile,name:'Demo B — Loomleaf Garments',udyam:'Yes',loanPurpose:'Machinery',needs:['Machinery and equipment'],investmentPlanned:'Yes',investment:'800000',investmentPurpose:'Machinery purchase',investmentStatus:'Planned, not yet started',investmentAsset:'New investment',timing:'Within 6 months'}},
  {id:'certification', label:'C · Manufacturing quality certification', profile:{...sampleProfile,name:'Demo C — Tamarind Precision Works',activity:'Precision component manufacturing',industry:'Other',activityDetail:'Machined metal components',udyam:'Yes',taluk:'Anekal',city:'Anekal',loan:'No',amount:'',needs:['Quality certification'],investmentPlanned:'No'}},
] as const satisfies readonly {id:string;label:string;profile:Profile}[];
export const provided = (value: string) => Boolean(value.trim()) && value !== 'Not sure';
export const positiveAmount = (value: string) => Number.isFinite(Number(value)) && Number(value) > 0;
export const nonNegativeAmount = (value: string) => Boolean(value.trim()) && Number.isFinite(Number(value)) && Number(value)>=0;
export const classificationSource = (profile: Profile) => provided(profile.size) ? 'User declared' : 'Not provided';
export const statusLabels = { match: 'Potential match', more: 'More information needed', no: 'Not a match on known criteria' } as const;
export type Status = keyof typeof statusLabels;
export const verificationLabels = {verified:'Verified', pending:'Verification Pending', review:'Review Required'} as const;
export const sourceNotice = 'Scheme information is based on published government sources. Conditions and application availability may change. Always confirm current requirements with the official authority.';
export const pmmyLoanCategories = [
  {name:'Shishu', limit:'Up to ₹50,000', maxAmount:50000},
  {name:'Kishor', limit:'Above ₹50,000 and up to ₹5 lakh', maxAmount:500000},
  {name:'Tarun', limit:'Above ₹5 lakh and up to ₹10 lakh', maxAmount:1000000},
  {name:'Tarun Plus', limit:'Above ₹10 lakh and up to ₹20 lakh', maxAmount:2000000},
] as const;
export const pmmyAuthority = 'Ministry of Finance, Government of India';
export const pmmySources = [
  {name:'Official PMMY information', authority:'Department of Financial Services, Ministry of Finance', url:'https://www.financialservices.gov.in/pradhan-mantri-mudra-yojana-pmmy'},
  {name:'Additional government announcement', authority:'Press Information Bureau, Government of India', url:'https://www.pib.gov.in/PressReleasePage.aspx?PRID=2240159&lang=2&reg=48'},
] as const;
export const tarunPlusRequirement = 'Tarun Plus is only for borrowers who have successfully repaid an earlier Tarun loan.';
type SourceVerification = { status: 'verified' | 'review'; date: string } | { status: 'pending' | 'review'; date?: undefined };
type Rule = { label: string; key?: FieldKey; accept?: (value: string) => boolean; note: string; fixed?: 'Unknown' };
const is = (expected: string) => (actual: string) => actual === expected;
const mSE = (x: string) => ['Micro enterprise', 'Small enterprise'].includes(x);
const supported = (x: string) => ['Manufacturing', 'Trading', 'Services'].includes(x);
const enterprise = (key: string): Rule => ({label: 'Enterprise classification', key: 'size', accept: is(key), note: `This listing is for businesses classified as a ${key.toLowerCase()}.`});
const policy = (size: string): Rule[] => [
  enterprise(size),
  { label: 'Project location under the policy', fixed: 'Unknown', note: 'The investment project location was not provided. A recorded business address does not establish the project location.' },
  { label: 'Industrial policy zone', fixed: 'Unknown', note: 'Not verified. The Karnataka authority must confirm the zone for the project site. This preview never infers a zone from a business city, district or taluk.' },
  { label: 'Eligible activity and assets', key: 'operation', fixed: 'Unknown', note: 'The policy and operational guidelines determine which activities and assets qualify.' },
  { label: 'Investment conditions and timing', fixed: 'Unknown', note: 'Provide your investment amount, purpose, timeframe, status and whether it relates to an existing asset. The authority confirms applicable investment conditions.' },
];
export type Scheme = { id: string; name: string; authority: string; jurisdiction: string; category: keyof typeof supportTypes; icon: string; colour: string; description: string; need: string; benefit: string; condition: string; official: string; guidelines: string; documents: string; process: string[]; rules: Rule[]; verification?: SourceVerification };
export const schemes: Scheme[] = [
  { id: 'mudra', name: 'Pradhan Mantri MUDRA Yojana (PMMY)', authority: 'Ministry of Finance', jurisdiction: 'Central Government', category: 'Loans', icon: 'landmark', colour: 'blue', description: 'Business loans through participating lenders for income-generating micro enterprises.', need: 'Working capital', benefit: pmmyLoanCategories.map(({name,limit})=>`${name}: ${limit}`).join('; '), condition: tarunPlusRequirement, official: 'https://www.mudra.org.in/', guidelines: 'https://financialservices.gov.in/beta/en/pmmy', documents: 'Ask the lender for its current checklist. It may ask for identity, business and financial information, depending on the loan and lender.', process: ['Review the loan categories and check which one fits your funding needs.', 'Confirm the lender participates and ask for its application and document checklist.', 'Apply directly with the lender. The lender assesses your request and makes the decision.'], rules: [{ label: 'Business activity type', key: 'operation', accept: supported, note: 'This check compares your activity type with broad programme categories. The lender confirms the specific activity and use of funds.' }, {label: 'Micro enterprise', key: 'size', accept: is('Micro enterprise'), note: 'PMMY supports income-generating micro enterprises.'}] },
  { id: 'cgtmse', name: 'Credit Guarantee Scheme for Micro and Small Enterprises', authority: 'CGTMSE · Ministry of MSME & SIDBI', jurisdiction: 'Central Government', category: 'Credit guarantees', icon: 'shield', colour: 'teal', description: 'Credit guarantee support that helps participating lenders extend credit to micro and small enterprises.', need: 'Working capital', benefit: 'Credit guarantee support is provided to eligible lending institutions. It is not a direct loan, subsidy or payment to a business.', condition: 'Your lender must participate and decide whether the facility can be covered.', official: 'https://www.cgtmse.in/', guidelines: 'https://www.cgtmse.in/', documents: 'Ask the participating lender what it needs for its credit assessment. The lender handles the guarantee process.', process: ['Identify a participating lending institution.', 'Ask whether your proposed credit facility can be considered for guarantee cover.', 'Apply for credit through the lender, not directly to CGTMSE.'], rules: [{label: 'Micro or small enterprise', key: 'size', accept: mSE, note: 'The scheme covers eligible credit to micro and small enterprises.'}, { label: 'Business activity recorded', key: 'operation', accept: supported, note: 'Activity is part of this initial screen; the lender checks applicable scheme rules.' }] },
  { id: 'zed', name: 'MSME Sustainable (ZED) Certification', authority: 'Ministry of Micro, Small & Medium Enterprises', jurisdiction: 'Central Government', category: 'Certification', icon: 'award', colour: 'violet', description: 'Certification assistance for eligible manufacturing MSMEs looking to improve quality and environmental practices.', need: 'Quality certification', benefit: 'Support relates to Zero Defect Zero Effect certification. This listing does not offer machinery purchase funding.', condition: 'For eligible manufacturing MSMEs registered on Udyam.', official: 'https://zed.msme.gov.in/', guidelines: 'https://zed.msme.gov.in/', documents: 'Keep your Udyam registration details handy and check the portal for evidence required at your chosen certification level.', process: ['Check your Udyam registration and visit the official ZED portal.', 'Review the certification levels, evidence and applicable support.', 'Register and follow the assessment instructions on the official portal.'], rules: [{label: 'Manufacturing activity', key: 'operation', accept: is('Manufacturing'), note: 'ZED certification supports eligible manufacturing MSMEs.'}, {label: 'Udyam registration', key: 'udyam', accept: is('Yes'), note: 'The programme uses Udyam details for registration.'}] },
  ...(['Micro', 'Small'] as const).map((size): Scheme => ({ id: size.toLowerCase(), name: `Karnataka Industrial Policy 2025–30: ${size} Enterprise Capital Subsidy`, authority: 'Department of Industries and Commerce, Karnataka', jurisdiction: 'Karnataka Government', category: 'Subsidies', icon: 'factory', colour: 'amber', description: `Explore capital investment support for qualifying ${size.toLowerCase()} enterprises under Karnataka’s industrial policy.`, need: 'Machinery and equipment', benefit: 'Capital investment subsidy may apply under specific policy conditions. No rate or payout is estimated here.', condition: 'Depends on location, activity, investment timing and eligible assets.', official: 'https://industries.karnataka.gov.in/', guidelines: 'https://investkarnataka.co.in/', documents: 'Request the current project-specific checklist from the relevant authority or District Industries Centre.', process: ['Find the current policy and operational guidelines through official Karnataka sources.', 'Ask the District Industries Centre to confirm project classification, zone and eligible assets.', 'Follow the prescribed route and timeline once the authority confirms the applicable process.'], rules: policy(`${size} enterprise`) })),
];
export function sourceVerification(scheme: Scheme): SourceVerification {
  return scheme.verification ?? {status:'pending'};
}
export function intendedFor(scheme: Scheme) {
  if (scheme.id === 'mudra') return 'Owners of income-generating micro enterprises looking for a business loan through a participating lender.';
  if (scheme.id === 'cgtmse') return 'Micro and small enterprises seeking credit from a participating lender. The lender considers and arranges any guarantee cover.';
  if (scheme.id === 'zed') return 'Eligible manufacturing MSMEs registered under Udyam that want to work towards ZED certification.';
  return `${scheme.id === 'micro' ? 'Micro' : 'Small'} enterprises with a proposed or existing project in Karnataka. The authority checks the policy zone, activity, investment timing and eligible assets.`;
}
const recordedProjectLocation = (p: Profile) => p.investmentPlanned==='Yes' && provided(p.investmentLocation) ? p.investmentLocation.trim() : '';

export function assess(scheme: Scheme, profile: Profile) {
  const rules = [...scheme.rules];
  if (scheme.jurisdiction === 'Karnataka Government') {
    if (profile.investmentPlanned==='No') {
      rules.push({label:'Industrial investment to assess',key:'investmentPlanned',accept:is('Yes'),note:'You reported no planned business investment. There is no declared project to assess against this capital subsidy’s conditions.'});
    }
    const locationIndex = rules.findIndex(rule=>rule.label==='Project location under the policy');
    if (locationIndex!==-1 && profile.investmentPlanned==='Yes') {
      const location = rules[locationIndex];
      rules[locationIndex] = {...location,key:'investmentLocation',note:recordedProjectLocation(profile)
        ? 'The project location is recorded as provided. The Karnataka authority still needs to confirm whether the site meets the policy’s location requirements.'
        : location.note};
    }
    const investment = rules.find(rule=>rule.label==='Investment conditions and timing');
    const missing = [
      !nonNegativeAmount(profile.investment) && 'amount',
      !provided(profile.investmentPurpose) && 'purpose',
      !provided(profile.timing) && 'timeframe',
      !provided(profile.investmentStatus) && 'status',
      !provided(profile.investmentAsset) && 'investment type',
    ].filter(Boolean);
    const investmentNote = profile.investmentPlanned==='Yes'
      ? (missing.length ? `Not provided: ${missing.join(', ')}.` : 'Your investment details are recorded.')
      : profile.investmentPlanned==='No' ? 'You reported no planned business investment.' : 'Your investment plans are not confirmed.';
    if (investment) rules[rules.indexOf(investment)] = {...investment,note:`${investmentNote} The Karnataka authority still needs to confirm eligible costs, dates and other investment conditions.`};
  }
  if (scheme.id === 'mudra' && profile.loan === 'Yes') {
    const amount = Number(profile.amount);
    const category = amount > 0 ? pmmyLoanCategories.find(entry => amount <= entry.maxAmount) : undefined;
    const note = category ? `Your requested amount falls under the ${category.name} category. This checks the amount range only, not loan eligibility or approval.` : amount > 0 ? 'Your requested amount is above the published PMMY loan ranges.' : 'Provide the amount you intend to borrow so we can check the applicable loan range.';
    rules.push({label: 'Requested loan amount within programme categories', key: 'amount', accept: () => Boolean(category), note});
    if (category?.name === 'Tarun Plus') rules.push({label: 'Earlier Tarun loan successfully repaid', key: 'tarun', accept: is('Repaid in full'), note: tarunPlusRequirement});
  }
  const rows = rules.map(({label, key, note, accept, fixed}) => {
    const supplied = key ? profile[key].trim() : '';
    const value = !provided(supplied) || (key === 'amount' && !positiveAmount(supplied)) || (key === 'taluk' && !provided(profile.district)) ? '' : supplied;
    const state = fixed ?? (!value || (key === 'operation' && value === 'Other') ? 'Unknown' : accept?.(value) ? 'Satisfied' : 'Not satisfied');
    return { label, value, key, note: value && (key==='size' || key==='udyam') ? `${note} This check uses your declaration, not official Udyam verification.` : note, state };
  });
  const status: Status = rows.some(r => r.state === 'Not satisfied') ? 'no' : rows.some(r => r.state === 'Unknown') ? 'more' : 'match';
  return {rows, status};
}

const isCreditScheme = (scheme: Scheme) => scheme.id==='mudra' || scheme.id==='cgtmse';
const hasCreditIntent = (p: Profile) => p.loan==='Yes' || (p.loan!=='No' && p.needs.includes('Working capital'));
const inr = (value: string) => new Intl.NumberFormat('en-IN',{style:'currency',currency:'INR',minimumFractionDigits:0,maximumFractionDigits:2}).format(Number(value));

export function discoveryPriority(scheme: Scheme, p: Profile, status: Status) {
  if (status==='no') return 0;
  const screened = status==='match' ? 2 : 1;
  let intent = 0;
  if (isCreditScheme(scheme)) intent = hasCreditIntent(p) ? (scheme.id==='mudra' ? 4 : 3) : 0;
  else if (scheme.id==='zed') intent = p.needs.includes('Quality certification') ? 5 : p.operation==='Manufacturing' ? 1 : 0;
  else if (p.state==='Karnataka' && p.investmentPlanned!=='No') {
    const assetNeed=p.needs.includes('Machinery and equipment') || (p.investmentPlanned==='Yes' && ['Machinery purchase','Machinery','Equipment'].includes(p.investmentPurpose));
    intent = p.investmentPlanned==='Yes' ? (assetNeed ? 5 : 3) : assetNeed ? 2 : 0;
  }
  return intent*3+screened;
}
export const isPrimaryDiscovery = (scheme: Scheme, profile: Profile, status: Status) => discoveryPriority(scheme,profile,status)>=7;

export function relevance(scheme: Scheme, p: Profile, result: ReturnType<typeof assess>) {
  if (result.status==='no') {
    const conflict = result.rows.find(row=>row.state==='Not satisfied');
    return conflict?.note ?? 'The saved profile conflicts with a known criterion.';
  }
  if (isCreditScheme(scheme)) {
    if (!hasCreditIntent(p)) return p.loan==='No' ? 'Shown for comparison. You said you do not need a loan, so this is not a priority.' : 'Shown for comparison. The profile does not specify a credit need.';
    if (scheme.id==='cgtmse') return 'Your profile indicates a credit need. A participating lender can consider a guarantee; this is not direct funding.';
    const purpose=p.loan==='Yes' && provided(p.loanPurpose) ? ` for ${p.loanPurpose.toLowerCase()}` : '';
    return p.loan==='Yes'
      ? `You indicated a loan need${purpose}${positiveAmount(p.amount) ? ` and requested ${inr(p.amount)}` : ''}. PMMY is a loan programme, not a grant.`
      : 'You selected working capital support. If you need a loan, PMMY is one route to discuss with a participating lender.';
  }
  if (scheme.id==='zed') return p.needs.includes('Quality certification')
    ? 'You selected quality certification. ZED supports certification, not machinery purchases.'
    : p.operation==='Manufacturing' ? 'Shown because you manufacture products. ZED is certification support, not machinery funding.' : 'Shown for comparison with other support types.';
  return p.investmentPlanned==='Yes'
    ? 'You reported a planned investment. Karnataka must still confirm the activity, eligible costs, timing and policy zone.'
    : 'Shown for comparison with Karnataka industrial incentives. A qualifying investment and the applicable policy zone still need confirmation.';
}

export function discoveryContext(scheme: Scheme, p: Profile): [string,string][] {
  const common: [string,string][] = [
    ['Activity and industry', [p.operation,p.activity,p.industry].filter(provided).join(' · ') || 'Not provided'],
    ['Enterprise classification', provided(p.size) ? `${p.size} (user declared)` : 'Not provided'],
    ['Selected support', p.needs.join(', ') || 'Not provided'],
  ];
  if (scheme.id==='zed') common.push(['Udyam status',p.udyam ? `${p.udyam} (user declared)` : 'Not provided']);
  if (isCreditScheme(scheme)) {
    common.push(['Loan needed',p.loan || 'Not provided']);
    if (p.loan==='Yes') common.push(['Loan amount and purpose',[nonNegativeAmount(p.amount) ? inr(p.amount) : '',p.loanPurpose].filter(provided).join(' · ') || 'Not provided']);
  }
  if (scheme.jurisdiction==='Karnataka Government') {
    common.push(...industrialLocationContext(p),['Investment planned',p.investmentPlanned || 'Not provided']);
    if (p.investmentPlanned==='Yes') common.push(['Investment details',[nonNegativeAmount(p.investment) ? inr(p.investment) : '',p.investmentPurpose,p.investmentStatus,p.investmentAsset,p.timing].filter(provided).join(' · ') || 'Not provided']);
  }
  return common;
}

export function industrialLocationContext(p: Profile): [string,string][] {
  const project = recordedProjectLocation(p);
  return [
    ['Business district',provided(p.district) ? `${p.district.trim()} (recorded)` : 'Not provided'],
    ['Business taluk',provided(p.district) && provided(p.taluk) ? p.taluk.trim() : 'Not provided'],
    ['Investment project location',project ? `${project} (user declared)` : 'Not provided'],
    ['Industrial policy zone','Not verified'],
  ];
}

export function discoveryGuidance(scheme: Scheme, profile: Profile) {
  if (isCreditScheme(scheme) && profile.loan==='No') return {unknown:'Programme conditions would still need to be checked if you seek credit later.', next:'Review this option if your funding needs change.'};
  if (scheme.id==='mudra') return {unknown:'The lender still checks applicable programme requirements, the intended use of funds and repayment ability.', next:'Ask a participating lender to confirm the current PMMY terms and application requirements.'};
  if (scheme.id==='cgtmse') return {unknown:'Lender participation and whether the proposed facility can be covered are not confirmed.', next:'Ask a participating lender whether it can consider your credit facility for a CGTMSE guarantee.'};
  if (scheme.id==='zed') return {unknown:'The scheme authority still checks applicable registration and certification requirements.', next:'Check the official ZED portal for certification levels and required evidence.'};
  return {unknown:'The policy zone, qualifying project activity, assets, costs and dates must be verified against current policy.', next:'Ask the Karnataka authority or District Industries Centre to confirm the applicable policy conditions before investing.'};
}

export const faq = [
  ['Is Scheme Navigator a government website?', 'No. Scheme Navigator is an independent information and guidance tool. It does not approve applications, provide loans, or submit applications for you.'],
  ['Does Potential Match mean I qualify?', 'No. It means your answers satisfy the conditions this prototype checks. Other rules may apply, and the relevant authority or lender makes the final decision.'],
  ['Is a potential match the same as verified information?', 'No. Eligibility compares your profile with known conditions. Verification describes whether the scheme information has been checked against official sources. Neither means you have been approved.'],
  ['What does More Information Needed mean?', 'An answer is missing, uncertain, or needs official confirmation. Unknown information is not treated as a failed condition.'],
  ['What is the difference between a loan and a guarantee?', 'A loan is borrowed money you must repay. A credit guarantee helps a participating lender manage risk; it is not money paid directly to your business. A subsidy or certification programme provides a different form of support under its own rules.'],
  ['How do I apply for a scheme?', 'Open the scheme details and follow the official link. Confirm the latest guidelines and application route with the authority or participating institution before sharing documents or paying fees.'],
  ['Which schemes does this preview cover?', 'The sample catalogue includes selected Central Government and Karnataka schemes. It is not a complete list and does not track changes live.'],
];
