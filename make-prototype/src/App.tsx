import { useEffect, useId, useRef, useState, type ChangeEvent, type MouseEvent, type ReactNode } from 'react';
import { assess, blankProfile, classificationSource, demoScenarios, disclaimer, discoveryContext, discoveryGuidance, discoveryPriority, faq, industrialLocationContext, intendedFor, isPrimaryDiscovery, needs, pmmyAuthority, pmmyLoanCategories, pmmySources, provided, relevance, sampleProfile, schemes, setAssessmentCache, sourceNotice, sourceVerification, statusLabels, steps, supportTypes, tarunPlusRequirement, verificationLabels, type FieldKey, type Profile, type Scheme, type Status } from './schemes';
import { karnatakaDistricts, talukOptions } from './karnataka';
import { api, SchemeNavigatorApiError, type AssessmentResult, type FollowUpResult, type ExplanationResult, type SchemeDetails, type SchemeSummary } from './api';
import { canonicalSchemeId, supportNeedsForProfile, toTypedProfile } from './profileAdapter';

const icons: Record<string, ReactNode> = {
  compass: <><circle cx="12" cy="12" r="9"/><path d="m15.5 8.5-2 5-5 2 2-5z"/></>,
  grid: <><rect x="3" y="3" width="7" height="7" rx="1"/><rect x="14" y="3" width="7" height="7" rx="1"/><rect x="3" y="14" width="7" height="7" rx="1"/><rect x="14" y="14" width="7" height="7" rx="1"/></>,
  search: <><circle cx="11" cy="11" r="6.5"/><path d="m16 16 4 4"/></>,
  briefcase: <><rect x="3" y="7" width="18" height="14" rx="2"/><path d="M8 7V5a2 2 0 0 1 2-2h4a2 2 0 0 1 2 2v2M3 13a22 22 0 0 0 18 0m-9 0v3"/></>,
  bookmark: <path d="M6 5a2 2 0 0 1 2-2h8a2 2 0 0 1 2 2v16l-6-4-6 4z"/>,
  help: <><circle cx="12" cy="12" r="9"/><path d="M9.1 9a3 3 0 0 1 5.8 1c0 2-3 2-3 4m.1 3h.01"/></>,
  settings: <><circle cx="12" cy="12" r="3"/><path d="m9.7 3-.6 2.2-2 .9-2-.9-2 3.4 1.7 1.3v2.3L3 14l2 3.5 2-.8 2 .9.7 2.4h4.5l.6-2.4 2-.9 2 .8 2-3.5-1.7-1.8V10L21 8.6l-2-3.4-2 .9-2-.9-.7-2.2z"/></>,
  arrow: <path d="M4 12h15m-6-6 6 6-6 6"/>,
  back: <path d="M20 12H5m6 6-6-6 6-6"/>,
  chevron: <path d="m9 6 6 6-6 6"/>,
  down: <path d="m6 9 6 6 6-6"/>,
  landmark: <path d="m3 8 9-5 9 5H3Zm0 13h18M4 18h16M6 10v6m4-6v6m4-6v6m4-6v6"/>,
  shield: <><path d="m12 22-2-1c-4-2-6-5-6-10V6l8-3 8 3v5c0 5-2 8-6 10z"/><path d="m9 12 2 2 4-4"/></>,
  award: <><circle cx="12" cy="8" r="5"/><path d="m8 12-2 9 6-3 6 3-2-9m-6-4 1 1 3-3"/></>,
  factory: <path d="M3 21V9l6 4V8l6 4V4h4l2 17H3Zm4-4h1m3 0h1m3 0h1"/>,
  filter: <><path d="M4 7h7m4 0h5M4 17h3m4 0h9"/><circle cx="13" cy="7" r="2"/><circle cx="9" cy="17" r="2"/></>,
  check: <path d="m5 12 4 4L19 6"/>,
  clock: <><circle cx="12" cy="12" r="9"/><path d="M12 7v5l3 2"/></>,
  info: <><circle cx="12" cy="12" r="9"/><path d="M12 11v5m0-8h.01"/></>,
  pin: <><path d="M20 10c0 5-8 11-8 11S4 15 4 10a8 8 0 0 1 16 0Z"/><circle cx="12" cy="10" r="2.5"/></>,
  menu: <path d="M4 6h16M4 12h16M4 18h16"/>,
  x: <path d="m6 6 12 12M18 6 6 18"/>,
  external: <path d="M13 4h7v7m0-7-9 9m-1-8H5a1 1 0 0 0-1 1v13a1 1 0 0 0 1 1h13a1 1 0 0 0 1-1v-5"/>,
  sparkle: <path d="M12 2c0 6-4 10-10 10 6 0 10 4 10 10 0-6 4-10 10-10-6 0-10-4-10-10Z"/>,
};
function Icon({ name, size = 20, filled = false }: {name: string; size?: number; filled?: boolean}) {
  return <svg aria-hidden="true" width={size} height={size} viewBox="0 0 24 24" fill={filled ? 'currentColor' : 'none'} stroke="currentColor" strokeWidth="1.65" strokeLinecap="round" strokeLinejoin="round" className="shrink-0">{icons[name] ?? icons.info}</svg>;
}

const surface = 'rounded-xl border border-line bg-white';
const primary = 'inline-flex min-h-11 items-center justify-center gap-2 rounded-lg bg-brand px-4 py-2 text-sm font-semibold text-white transition-colors hover:bg-blue-700 disabled:cursor-not-allowed disabled:bg-slate-500';
const secondary = 'inline-flex min-h-11 items-center justify-center gap-2 rounded-lg border border-line bg-white px-4 py-2 text-sm font-semibold text-ink transition-colors hover:border-blue-200 hover:bg-blue-50';
const iconButton = 'inline-flex size-11 shrink-0 items-center justify-center rounded-lg text-muted hover:bg-slate-100 hover:text-brand';
const input = 'min-h-11 w-full rounded-lg border border-line bg-white px-3 py-2 text-sm text-ink placeholder:text-muted hover:border-slate-400';
const textLink = 'inline-flex min-h-11 items-center gap-2 text-sm font-semibold text-blue-700 hover:underline';
const tones: Record<string, string> = { blue: 'bg-blue-50 text-blue-700', teal: 'bg-teal-50 text-teal-800', violet: 'bg-violet-50 text-violet-800', amber: 'bg-amber-50 text-amber-800' };
const nav = [
  { path: 'dashboard', label: 'Dashboard', icon: 'grid' },
  { path: 'schemes', label: 'Find Schemes', icon: 'search' },
  { path: 'profile', label: 'My Business Profile', icon: 'briefcase' },
  { path: 'saved', label: 'Saved Schemes', icon: 'bookmark' },
  { path: 'help', label: 'Help & Guidance', icon: 'help' },
  { path: 'settings', label: 'Settings', icon: 'settings' },
];
const statusStyle = {
  match: { bg: 'bg-emerald-50 text-emerald-800', icon: 'check' },
  more: { bg: 'bg-amber-50 text-amber-900', icon: 'clock' },
  no: { bg: 'bg-rose-50 text-rose-800', icon: 'x' },
};
function StatusBadge({status, label}: {status: Status; label?: string}) {
  return <span className={`inline-flex w-fit items-center gap-1.5 rounded-full px-2.5 py-1 text-xs leading-4 font-semibold ${statusStyle[status].bg}`}><Icon name={statusStyle[status].icon} size={13}/>{label ?? statusLabels[status]}</span>;
}
function Logo() {
  return <a href="#home" className="inline-flex min-h-11 items-center gap-2.5 rounded-lg" aria-label="Scheme Navigator home"><span className="grid size-9 shrink-0 place-items-center rounded-[10px] bg-brand text-white"><Icon name="compass" size={24}/></span><span className="text-[16px] font-bold tracking-[-0.045em] text-navy">Scheme Navigator</span></a>;
}
function LineArt({unique, compact = false}: {unique: string; compact?: boolean}) {
  return <svg aria-hidden="true" viewBox={compact ? '80 22 394 218' : '0 0 474 240'} fill="none" className="h-full w-full" preserveAspectRatio={compact ? 'xMaxYMax meet' : 'xMidYMid slice'}>
    <defs>
      <pattern id={`${unique}-grid`} width="24" height="24" patternUnits="userSpaceOnUse"><path d="M24 0H0v24" stroke="#75a5fa" strokeOpacity=".15"/></pattern>
      <linearGradient id={`${unique}-wash`}><stop stopColor="#142b4a" stopOpacity="0"/><stop offset="1" stopColor="#2457a1" stopOpacity=".64"/></linearGradient>
      <linearGradient id={`${unique}-stone`} x1="0" y1="0" x2="1" y2="1" gradientUnits="objectBoundingBox"><stop stopColor="#29568e"/><stop offset="1" stopColor="#172f56"/></linearGradient>
      <radialGradient id={`${unique}-gridfade`}><stop stopColor="white"/><stop offset="1" stopColor="white" stopOpacity="0"/></radialGradient>
      <mask id={`${unique}-mask`}><ellipse cx="300" cy="132" rx="270" ry="176" fill={`url(#${unique}-gridfade)`}/></mask>
    </defs>
    <path d="M0 0h474v240H0z" fill={`url(#${unique}-wash)`}/><path d="M0 0h474v240H0z" fill={`url(#${unique}-grid)`} mask={`url(#${unique}-mask)`}/>
    <g stroke="#689af0" strokeOpacity=".28"><circle cx="303" cy="142" r="121"/><circle cx="303" cy="142" r="101"/><circle cx="303" cy="142" r="80"/><path d="M105 197h369M116 221h358M303 20v212M151 140h298" strokeDasharray="3 5"/><path d="M181 89h-46v24h-31m297 0h33V80h25M154 174h-27v43H86"/></g>
    <g fill="#80aeff"><circle cx="135" cy="89" r="2.5"/><circle cx="434" cy="113" r="2.5"/><circle cx="86" cy="217" r="2.5"/><circle cx="459" cy="80" r="2.5"/></g>
    <g stroke="#8cb8ff" strokeWidth="1.3" strokeLinejoin="round">
      <path d="M302 83V42" stroke="#bcd3ff"/><path d="M303 43c10-5 17 5 28 0v17c-11 5-20-5-28 0z" fill="#253f64"/><path d="M305 47c8-3 17 4 24 1" stroke="#f4ad69" strokeWidth="3"/><path d="M305 52c8-3 17 4 24 1" stroke="#e4eeff" strokeWidth="3"/><path d="M305 57c8-3 17 4 24 1" stroke="#7ebc98" strokeWidth="3"/>
      <path d="M263 111c0-18 17-32 39-32s39 14 39 32" fill={`url(#${unique}-stone)`}/><path d="M278 111c0-18 11-32 24-32s24 14 24 32m-24-32v32M259 111h86v8h-86z" fillOpacity=".2"/>
      <path d="M181 154h242v53H181z" fill={`url(#${unique}-stone)`}/><path d="M170 154h264l-14-12H184z" fill="#274d81"/>
      <path d="m228 150 74-35 74 35z" fill="#2f5b96"/><path d="m245 146 57-26 57 26z" fill="#1d3b68"/><circle cx="302" cy="136" r="5" stroke="#bbd4fb"/>
      <path d="M228 151h148v8H228zM231 202h142v8H231z" fill="#325e99"/>
      {[239, 262, 285, 310, 333, 356].map(x => <path key={x} d={`M${x} 160h10v41h-10z m-2 0h14m-14 40h14`} fill="#244979"/>)}
      {[190, 207, 383, 400].map(x => <path key={x} d={`M${x} 194v-23a5 5 0 0 1 10 0v23z`} fill="#1b365e"/>)}
      <path d="M175 207h254v5H175zM166 212h272v5H166zM156 217h292v5H156z" fill="#284d81"/>
    </g>
    <g stroke="#aac6ff" strokeLinecap="round"><path d="M195 66v12m-6-6h12m179 2v10m-5-5h10M122 142v9m-4.5-4.5h9m330 29v10m-5-5h10"/></g>
  </svg>;
}
function Hero({profile, landing = false}: {profile?: Profile; landing?: boolean}) {
  const location = [profile?.city, profile?.state].filter(Boolean).join(', ');
  return <section className={`relative isolate overflow-hidden rounded-2xl bg-navy text-white ${landing ? 'min-h-[370px]' : 'min-h-[168px]'}`}>
    <div className={`pointer-events-none absolute inset-y-0 right-0 -z-10 ${landing ? 'w-[52%] opacity-25 sm:opacity-60 lg:opacity-100' : 'w-[42%] opacity-25 lg:opacity-70 xl:opacity-100'}`}><LineArt unique={landing ? 'public' : 'workspace'} compact={!landing}/></div>
    <div className={`relative max-w-[790px] px-5 sm:px-8 ${landing ? 'py-7 sm:py-8' : 'py-4 sm:py-[18px]'}`}>
      <span className={`inline-flex items-center gap-2 text-xs leading-5 font-semibold tracking-[0.09em] text-blue-100 uppercase ${landing ? 'mb-3 rounded-full border border-blue-300/30 bg-[#24436a] px-3 py-1' : 'mb-1.5'}`}><Icon name={landing ? 'compass' : 'landmark'} size={14}/>{landing ? 'Independent business guidance' : 'Scheme discovery'}</span>
      <h1 className={`${landing ? 'max-w-xl text-4xl sm:text-5xl' : 'text-[29px] sm:text-[36px]'} font-bold leading-[1.12] tracking-[-0.042em]`}>{landing ? 'Government support for your business, made easier.' : 'Government schemes for your business'}</h1>
      <p className={`text-sm leading-5 text-blue-100 ${landing ? 'mt-3 max-w-[530px] sm:text-base sm:leading-6' : 'mt-2 max-w-[630px]'}`}>{landing ? 'Discover relevant government schemes, understand your eligibility and find the right next steps for your business.' : "Explore Central Government and Karnataka schemes based on the information you've shared about your business."}</p>
      {landing ? <div className="mt-6 flex flex-wrap gap-3"><a className={primary} href="#schemes">Find Schemes <Icon name="arrow" size={17}/></a><a className={secondary} href="#how">How It Works</a></div> : <div className="mt-2.5 flex flex-wrap items-center gap-x-2.5 gap-y-1 text-sm leading-5 font-medium text-blue-100"><span className="inline-flex min-w-0 items-center gap-1.5 wrap-anywhere"><Icon name="briefcase" size={15}/>{profile?.name || 'Business profile'}</span>{location && <><span className="text-blue-300" aria-hidden="true">·</span><span className="inline-flex items-center gap-1"><Icon name="pin" size={15}/>{location}</span></>}</div>}
    </div>
  </section>;
}
function VerificationIndicator({scheme}: {scheme: Scheme}) {
  const {status} = sourceVerification(scheme);
  return <span className="inline-flex items-center gap-1.5 text-sm font-medium text-muted"><Icon name={status === 'verified' ? 'shield' : status === 'review' ? 'info' : 'clock'} size={15}/>{verificationLabels[status]}</span>;
}
function SchemeCard({scheme, profile, saved, onSave, savedView = false, savedDate}: {scheme: Scheme; profile: Profile; saved: boolean; onSave: () => void; savedView?: boolean; savedDate?: string}) {
  const result = assess(scheme, profile);
  const {status, rows} = result;
  const reason = relevance(scheme, profile, result);
  const needsAnswers = rows.some(needsClarification);
  const guidance = discoveryGuidance(scheme, profile);
  const checked = rows.filter(row=>row.state==='Satisfied').length;
  const unknown = rows.filter(row=>row.state==='Unknown').length;
  const conflicts = rows.length-checked-unknown;
  return <article className={`${surface} flex min-w-0 flex-col transition-colors hover:border-blue-200`}>
    <div className="flex flex-1 flex-col p-4 sm:p-5">
      <div className="mb-2 flex items-center justify-between gap-3"><div className="flex items-center gap-2.5"><span className={`grid size-9 shrink-0 place-items-center rounded-lg ${tones[scheme.colour]}`}><Icon name={scheme.icon} size={19}/></span><span className="text-sm font-semibold text-navy">{supportTypes[scheme.category]}</span></div><button className={`${iconButton} -mr-2`} aria-label={saved ? `Remove ${scheme.name} from saved` : `Save ${scheme.name}`} aria-pressed={saved} onClick={onSave}><span className={saved ? 'text-brand' : ''}><Icon name="bookmark" size={20} filled={saved}/></span></button></div>
      <h3 className="text-[19px] leading-[1.3] font-bold tracking-[-0.025em] text-navy">{scheme.name}</h3>
      <p className="mt-1 text-sm leading-5 text-muted">{scheme.authority}</p>
      <p className="mt-2.5 text-sm leading-5 text-ink">{scheme.description}</p>
      <div className="mt-3 grow rounded-lg bg-canvas px-3 py-2.5 text-sm leading-5 text-muted">
        <p className="font-semibold text-navy">Why this scheme?</p><p className="mt-0.5">{reason}</p>
        <p className="mt-2">{checked} satisfied · {unknown} unknown{conflicts>0 && ` · ${conflicts} not satisfied`}</p>
        <details>
          <summary className="min-h-11 py-3 font-semibold text-blue-700">Profile details and checks</summary>
          <dl className="space-y-1 border-b border-line pb-2">{discoveryContext(scheme,profile).map(([label,value])=><div className="wrap-anywhere" key={label}><dt className="inline font-semibold text-navy">{label}: </dt><dd className="inline">{value}</dd></div>)}</dl>
          <ul className="mt-2 space-y-1">{rows.map(row=><li key={row.label}><strong className="text-navy">{row.state}:</strong> {row.label}</li>)}</ul>
          <p className="mt-2"><strong className="text-navy">Still to confirm:</strong> {guidance.unknown}</p>
        </details>
        <p><strong className="text-navy">Next step:</strong> {guidance.next}</p>
        {status==='more' && <a className={`${textLink} -mb-1`} href={`#${needsAnswers ? 'clarify' : 'assessment'}/${scheme.id}`}>{needsAnswers ? 'Add missing information' : 'See what needs confirming'} <Icon name="arrow" size={14}/></a>}
      </div>
      <div className="mt-3 grid gap-2 sm:grid-cols-2"><div className="flex flex-col items-start gap-1"><span className="text-sm font-semibold text-navy">Preliminary eligibility</span><StatusBadge status={status}/></div><div className="flex flex-col items-start gap-1"><span className="text-sm font-semibold text-navy">Source verification</span><VerificationIndicator scheme={scheme}/></div></div>
    </div>
    <div className="flex flex-wrap items-center gap-x-3 border-t border-line px-4 py-0.5 sm:px-5">{savedView && savedDate && <span className="text-sm text-muted">Saved {formatDate(savedDate)}</span>}<a className={textLink} href={scheme.id==='mudra' ? pmmySources[0].url : scheme.official} target="_blank" rel="noreferrer" aria-label={`Official source for ${scheme.name}`}>Official source <Icon name="external" size={15}/></a><a className={`${textLink} ml-auto`} href={schemeHref(scheme.id)} onClick={scheme.id==='mudra' ? followRoute : undefined}>View Scheme Details <Icon name="arrow" size={16}/></a></div>
  </article>;
}
const formatDate = (date: string) => new Intl.DateTimeFormat('en-IN', {day:'numeric',month:'short',year:'numeric'}).format(new Date(date));
function Heading({title, description, extra}: {title: string; description?: string; extra?: ReactNode}) {
  return <div className="mb-6 flex flex-wrap items-start justify-between gap-4"><div><h1 className="text-3xl font-bold tracking-[-0.04em] text-navy sm:text-[36px]">{title}</h1>{description && <p className="mt-2 max-w-2xl text-sm leading-6 text-muted">{description}</p>}</div>{extra}</div>;
}
function Panel({title, children, sectionId}: {title: string; children: ReactNode; sectionId?: string}) {
  return <section id={sectionId} tabIndex={sectionId ? -1 : undefined} className={`${surface} scroll-mt-5 p-5 sm:p-6`}><h2 className="mb-3 text-lg font-bold tracking-tight text-navy">{title}</h2><div className="text-sm leading-6 text-muted">{children}</div></section>;
}
function Alert({children}: {children: ReactNode}) {
  return <div className="flex items-start gap-3 rounded-xl border border-blue-100 bg-blue-50 p-4 text-sm leading-6 text-navy"><span className="mt-0.5 text-brand"><Icon name="info" size={18}/></span><div>{children}</div></div>;
}
function Empty({title, text, action}: {title: string; text: string; action: ReactNode}) {
  return <div className={`${surface} flex flex-col items-center gap-3 p-8 text-center sm:p-12`}><span className="grid size-12 place-items-center rounded-xl bg-blue-50 text-brand"><Icon name="search"/></span><h3 className="text-lg font-bold">{title}</h3><p className="text-sm leading-6 text-muted">{text}</p>{action}</div>;
}
function useSchemeDetails(schemeId: string) {
  const [details,setDetails] = useState<SchemeDetails | null>(null);
  const [loading,setLoading] = useState(true);
  const [error,setError] = useState('');
  useEffect(()=>{
    let active=true;
    setLoading(true);
    setError('');
    api.scheme(canonicalSchemeId(schemeId)).then(value=>{
      if(active)setDetails(value);
    }).catch((reason: unknown)=>{
      if(active)setError(reason instanceof SchemeNavigatorApiError ? reason.message : 'The scheme details could not be loaded.');
    }).finally(()=>{
      if(active)setLoading(false);
    });
    return ()=>{active=false;};
  },[schemeId]);
  return {details,loading,error};
}
function Progress({percent, label}: {percent: number; label: string}) {
  return <div className="h-2 overflow-hidden rounded-full bg-slate-200" role="progressbar" aria-label={label} aria-valuenow={percent} aria-valuemin={0} aria-valuemax={100}><div className="h-full rounded-full bg-brand" style={{width: `${percent}%`}}/></div>;
}
const faqList = () => <div className="divide-y divide-line">{faq.map(([q,a]) => <details key={q} className="group"><summary className="flex min-h-11 list-none items-center justify-between gap-3 py-3 font-semibold text-navy">{q}<span className="group-open:rotate-180"><Icon name="down" size={16}/></span></summary><p className="pb-4 pr-6">{a}</p></details>)}</div>;

type Field = {key: FieldKey; label: string; options?: readonly string[]; help?: string; type?: string};
const field = (key: FieldKey, label: string, options?: string[], help?: string, type?: string): Field => ({key,label,options,help,type});
const optionsYes = ['Yes', 'No', 'Not sure'];
const operationOptions = ['Manufacturing', 'Trading', 'Services', 'Other'];
const investmentPurposes = ['Machinery purchase','Equipment','Technology upgrade','Expansion','Other'];
const investmentStatuses = ['Planned, not yet started','Started, partially implemented','Completed'];
const investmentHint = 'Some Karnataka industrial incentives may require these investment details. The authority confirms which conditions apply.';
const investmentLocationField = field('investmentLocation','Investment project location',undefined,'Optional. Enter the project’s state, district and taluk if known, even if it is the same as the business address.');
const investmentFields = [
  field('investment','Planned investment amount (INR)',undefined,'Enter an estimate if known.','number'),
  field('investmentPurpose','Investment purpose',investmentPurposes),
  field('investmentStatus','Investment status',investmentStatuses),
  field('investmentAsset','Investment type',['New investment','Existing asset']),
  field('timing','Expected investment timeframe',['Within 3 months','Within 6 months','Within 12 months','Later','Not sure']),
  investmentLocationField,
];
const loanField = field('loan','Do you need a loan?',optionsYes);
const investmentPlanField = field('investmentPlanned','Are you planning a business investment?',optionsYes);
const amountField = field('amount','Approximate loan amount (INR)',undefined,'This helps identify the relevant loan category.','number');
const loanDetails = [
  amountField,
  field('loanPurpose','Purpose of loan',['Working capital','Machinery','Equipment','Business expansion','Other']),
  field('fundingTiming','Expected funding timeframe',['Immediately','Within 3 months','Within 6 months','Later','Not sure']),
];
const tarunField = field('tarun','Previous Tarun loan',['Repaid in full','Existing Tarun loan','No','Not sure'],'The prior repayment requirement applies only to Tarun Plus.');
function financeSections(p: Profile) {
  const amount = Number(parseRupees(p.amount));
  return [
    {title:'Funding requirements',fields:[loanField,...(p.loan==='Yes' ? [...loanDetails,...(amount>1000000 && amount<=2000000 ? [tarunField] : [])] : [])]},
    {title:'Planned investment',fields:[investmentPlanField,...(p.investmentPlanned==='Yes' ? investmentFields : [])]},
  ];
}
const udyamNumberFormat = 'UDYAM-XX-00-0000000';
const udyamNumberPattern = /^UDYAM-[A-Z]{2}-[0-9]{2}-[0-9]{7}$/;
const normalizeUdyamNumber = (value: string) => value.trim().toUpperCase();
const udyamNumberField = field('udyamNumber','Udyam registration number',undefined,`Optional. Format: ${udyamNumberFormat}. Scheme Navigator checks the format only, not whether the registration is authentic.`);
const baseFields: Field[][] = [
  [field('name','Business name'), field('type','Business type',['Sole proprietorship','Partnership','Limited liability partnership','Private limited company','Other','Not sure']),field('activity','Main business activity',undefined,'For example, selling groceries or producing garments.'),field('industry','Industry',['Retail','Textiles & apparel','Food & beverages','Technology','Professional services','Other','Not sure']),field('stage','Business stage',['Planning','Starting a business','Operating business'])],
  [field('size','Enterprise classification',['Micro enterprise','Small enterprise','Medium enterprise','Not sure'],'Select the Micro, Small or Medium classification you believe applies to your business. This is self-declared and has not been officially verified.'),field('udyam','Udyam registration status',optionsYes,'Select whether your business is registered.')],
  [field('state','State',['Karnataka','Other state'],'This preview covers Karnataka state schemes and selected Central Government schemes.'),field('district','District'),field('city','City / Town'),field('taluk','Taluk',undefined,'Needed for location-dependent Karnataka schemes. Leave blank if unknown; your policy zone is not inferred.')],
  [field('operation','What does your business primarily do?',operationOptions)],
  [],
  [],
];
function completion(p: Profile) {
  const entry = (definition: Field, step: number) => {
    const value = p[definition.key];
    return {label:definition.label,step,complete:definition.type==='number' ? Boolean(parseRupees(value)) : provided(value) && (definition.key!=='taluk' || provided(p.district))};
  };
  const basic = [
    ...baseFields[0].map(f=>entry(f,1)), entry(baseFields[1][0],2),
    ...baseFields[2].slice(0,3).map(f=>entry(f,3)), entry(baseFields[3][0],4),
    {label:'Business requirements',step:5,complete:p.needs.length>0},
    { ...entry(loanField,6), label:'Loan requirement' },
    { ...entry(investmentPlanField,6), label:'Business investment plans' },
  ];
  const schemeSpecific = [
    entry(baseFields[1][1],2),
    ...(p.state==='Karnataka' ? [entry(baseFields[2][3],3)] : []),
    ...financeSections(p).flatMap(section=>section.fields.slice(1).map(f=>entry(f,6))),
  ];
  const missingBasic = basic.filter(item=>!item.complete);
  const missingScheme = schemeSpecific.filter(item=>!item.complete);
  const missing = [...missingBasic,...missingScheme];
  const total = basic.length + schemeSpecific.length;
  return {percent:Math.round(100 * (total - missing.length) / total), missing, missingBasic, missingScheme};
}
function ProfileProgress({profile, compact = false}: {profile: Profile; compact?: boolean}) {
  const {percent,missing}=completion(profile);
  return <div className={compact ? 'mt-3' : 'mt-4 max-w-xl'}><div className="mb-2 flex justify-between gap-2 text-sm font-semibold text-navy"><span>Profile completeness</span><strong className="text-blue-800">{percent}%</strong></div><Progress percent={percent} label="Profile completeness"/><p className="mt-2 text-sm leading-5 text-muted">{missing.length ? `${missing.length} missing ${missing.length===1 ? 'item' : 'items'}` : 'Profile checklist complete'}. {compact ? 'Not an eligibility score.' : 'This measures profile information, not scheme eligibility.'}</p></div>;
}
function fieldsFor(step: number, p: Profile) {
  const fields = [...(baseFields[step] ?? [])];
  if (step === 1 && p.udyam==='Yes') fields.push(udyamNumberField);
  if (step === 3 && p.operation) fields.push(field('activityDetail', p.operation === 'Manufacturing' ? 'What products do you manufacture?' : p.operation === 'Trading' ? 'What types of goods do you sell?' : p.operation === 'Services' ? 'What services do you offer?' : 'Describe what your business does'));
  if (step === 5) return financeSections(p).flatMap(section=>section.fields);
  return fields;
}
function FieldInput({definition:f, value, update, error, required, placeholder}: {definition: Field; value: string; update: (key: FieldKey, value: string) => void; error?: string; required?: boolean; placeholder?:string}) {
  const id = useId();
  const props = {id, className:`${input} ${error ? 'border-rose-700' : ''}`, value, onChange:(e: ChangeEvent<HTMLInputElement | HTMLSelectElement>)=>update(f.key,e.target.value), 'aria-invalid':Boolean(error), 'aria-describedby': [f.help && `${id}-help`,error && `${id}-error`].filter(Boolean).join(' ') || undefined, required};
  return <div className="min-w-0 space-y-1.5 text-sm"><label htmlFor={id} className="block font-semibold text-navy">{f.label}{required && ' (required)'}</label>{f.options ? <select {...props}><option value="">Not provided</option>{f.options.map(o => <option key={o}>{o}</option>)}</select> : <input {...props} placeholder={placeholder} type={f.type ?? 'text'} min={f.type === 'number' ? 0 : undefined} step={f.type === 'number' ? 0.01 : undefined}/ >}{f.help && <p id={`${id}-help`} className="text-muted">{f.help}</p>}{error && <p id={`${id}-error`} className="font-medium text-rose-800">{error}</p>}</div>;
}
function TalukInput({definition, district, value, update}: {definition: Field; district: string; value: string; update: (key: FieldKey,value: string)=>void}) {
  const options = talukOptions(district);
  const [query,setQuery] = useState('');
  const [manual,setManual] = useState(Boolean(value && !options.includes(value)));
  if (!district.trim()) return <div><p className="font-semibold text-navy">Taluk</p><p className="mt-1.5">Select a district first. {definition.help}</p></div>;
  if (!options.length || manual) return <div>
    <FieldInput definition={{...definition,help:options.length ? definition.help : `This preview has no suggestions for ${district}. Enter your taluk if known. ${definition.help}`}} value={value} update={update}/>
    {options.length>0 && <button className={textLink} type="button" onClick={()=>{setManual(false);setQuery('');update('taluk','');}}>Choose from district suggestions</button>}
  </div>;
  const filtered = options.filter(option=>option===value || option.toLowerCase().includes(query.trim().toLowerCase()));
  return <div>
    <label className="mb-2 grid gap-1.5 font-semibold text-navy">Search taluks in {district}
      <input className={input} type="search" value={query} onChange={event=>setQuery(event.target.value)} placeholder="Search by taluk name"/>
    </label>
    <FieldInput definition={{...definition,options:filtered}} value={value} update={update}/>
    {!filtered.length && <p role="status" className="mt-1">No matching suggestions.</p>}
    <button className={textLink} type="button" onClick={()=>setManual(true)}>My taluk isn’t listed</button>
  </div>;
}
function ProfileField({definition, profile, update, error, required}: {definition: Field; profile: Profile; update:(key:FieldKey,value:string)=>void; error?:string; required?:boolean}) {
  if (profile.state==='Karnataka' && definition.key==='taluk') return <TalukInput key={profile.district} definition={definition} district={profile.district} value={profile.taluk} update={update}/>;
  const options = definition.key==='district' && profile.state==='Karnataka'
    ? [...karnatakaDistricts, ...(profile.district && !karnatakaDistricts.includes(profile.district) ? [profile.district] : [])]
    : definition.options;
  return <FieldInput definition={{...definition,options}} value={profile[definition.key]} update={update} required={required} error={error}/>;
}
type EditFieldProps = {definition:Field; value:string; update:(key:FieldKey,value:string)=>void; error?:string; required?:boolean};
function SearchableField({definition:f,value,update,error,required,options}: EditFieldProps & {options:readonly string[]}) {
  const id=useId();
  const [open,setOpen]=useState(false);
  const [query,setQuery]=useState('');
  const [active,setActive]=useState(-1);
  const choices=options.filter(option=>option.toLowerCase().includes(query.trim().toLowerCase()));
  if (!query.trim()) choices.unshift('');
  const choose=(choice:string)=>{update(f.key,choice);setOpen(false);setQuery('');setActive(-1);};
  const close=()=>{setOpen(false);setQuery('');setActive(-1);};
  const move=(index:number)=>{setActive(index);document.getElementById(`${id}-${index}`)?.scrollIntoView({block:'nearest'});};
  return <div className="min-w-0 space-y-1.5">
    <label htmlFor={id} className="block font-semibold text-navy">{f.label}{required && ' (required)'}</label>
    <div className="relative">
      <input id={id} role="combobox" autoComplete="off" aria-autocomplete="list" aria-expanded={open} aria-controls={`${id}-options`} aria-activedescendant={open && active>=0 ? `${id}-${active}` : undefined} aria-required={required} aria-invalid={Boolean(error)} aria-describedby={`${id}-message`} className={`${input} pr-9 ${error ? 'border-rose-700' : ''}`} value={open ? query : value} placeholder={open ? `Search ${f.label.toLowerCase()}` : 'Not provided'}
        onFocus={event=>event.currentTarget.select()} onClick={()=>{if(!open)setOpen(true);}} onBlur={close} onChange={event=>{setQuery(event.target.value);setOpen(true);setActive(-1);}} onKeyDown={event=>{
          if (event.key==='ArrowDown' || event.key==='ArrowUp') {
            event.preventDefault();
            if (!open) {setOpen(true);setActive(event.key==='ArrowDown' ? 0 : choices.length-1);}
            else if (choices.length) move(active<0 ? (event.key==='ArrowDown' ? 0 : choices.length-1) : (active+(event.key==='ArrowDown' ? 1 : -1)+choices.length)%choices.length);
          } else if (event.key==='Enter' && open) {event.preventDefault();if(choices[active]!==undefined)choose(choices[active]);}
          else if (event.key==='Escape' && open) {event.preventDefault();event.stopPropagation();close();}
          else if (!open && event.key==='Enter') {event.preventDefault();setOpen(true);}
        }}/>
      <button type="button" aria-label={`${open ? 'Close' : 'Open'} ${f.label.toLowerCase()} options`} aria-expanded={open} aria-controls={`${id}-options`} className={`${iconButton} absolute inset-y-0 right-0`} onMouseDown={event=>event.preventDefault()} onClick={()=>{document.getElementById(id)?.focus();if(open)close();else setOpen(true);}}><Icon name="down" size={16}/></button>
    </div>
    <ul id={`${id}-options`} role="listbox" aria-label={`${f.label} options`} hidden={!open} className="max-h-48 overflow-y-auto rounded-lg border border-line bg-white">
      {choices.map((option,index)=><li key={option} id={`${id}-${index}`} role="option" aria-selected={option===value} className={`flex min-h-11 cursor-pointer items-center justify-between gap-2 px-3 text-ink ${active===index ? 'bg-blue-100' : 'hover:bg-blue-50'}`} onMouseDown={event=>event.preventDefault()} onClick={()=>choose(option)}>{option || 'Not provided'}{option===value && <Icon name="check" size={16}/>}</li>)}
      {!choices.length && <li role="presentation" className="px-3 py-2"><span role="status">No matching options.</span></li>}
    </ul>
    <p id={`${id}-message`} className={error ? 'font-medium text-rose-800' : 'text-muted'}>{error || f.help}</p>
  </div>;
}
function RadioField({definition:f,value,update}: EditFieldProps) {
  const id=useId();
  return <fieldset className="min-w-0 space-y-1.5" aria-describedby={f.help ? id : undefined}>
    <legend className="font-semibold text-navy">{f.label}</legend>
    <div className="flex flex-wrap gap-2">{[...(f.options ?? []),''].map(option=><label key={option} className={`flex min-h-11 cursor-pointer items-center gap-2 rounded-lg border px-3 py-2 ${value===option ? 'border-blue-200 bg-blue-50 text-blue-900' : 'border-line text-ink'}`}>
      <input type="radio" name={f.key} className="size-4 shrink-0 accent-brand" checked={value===option} onChange={()=>update(f.key,option)}/>{option || 'Not provided'}
    </label>)}</div>
    {f.help && <p id={id}>{f.help}</p>}
  </fieldset>;
}
function parseRupees(input: string) {
  if (!input.trim()) return '';
  const value=input.trim().replace(/^₹\s*/,'');
  if (!/^(?:\d+|\d{1,3}(?:,\d{3})+|\d{1,2}(?:,\d{2})*,\d{3})(?:\.\d{1,2})?$/.test(value)) return null;
  const [whole,fraction='']=value.replaceAll(',','').split('.');
  if (!Number.isSafeInteger(Number(whole)*100+Number(fraction.padEnd(2,'0')))) return null;
  return `${Number(whole)}${fraction ? `.${fraction}` : ''}`;
}
function CurrencyField({definition:f,value,update,error}: EditFieldProps) {
  const id=useId();
  return <div className="min-w-0 space-y-1.5">
    <label htmlFor={id} className="block font-semibold text-navy">{f.label}</label>
    <div className="relative"><span aria-hidden="true" className="pointer-events-none absolute left-3 top-1/2 -translate-y-1/2 text-muted">₹</span>
      <input id={id} className={`${input} pl-8 ${error ? 'border-rose-700' : ''}`} inputMode="decimal" value={value} placeholder="Not provided" aria-invalid={Boolean(error)} aria-describedby={`${id}-message`} onChange={event=>update(f.key,event.target.value)}/>
    </div>
    <p id={`${id}-message`} className={error ? 'font-medium text-rose-800' : undefined}>{error || f.help}</p>
  </div>;
}
function TalukEditor({definition,state,district,value,update}: EditFieldProps & {state:string;district:string}) {
  const options=state==='Karnataka' ? talukOptions(district) : [];
  const [manual,setManual]=useState(Boolean(value && !options.includes(value)));
  if(!provided(state) || !provided(district)) return <div><p className="font-semibold text-navy">Taluk</p><p className="mt-1">Not provided. {provided(state) ? 'Enter or select a district first.' : 'Select a state and district first.'}</p></div>;
  return <div>
    {!options.length || manual
      ? <FieldInput definition={{...definition,label:'Enter Taluk name',help:'This location may require verification before assessing location-dependent schemes.'}} value={value} update={update} placeholder="Not provided"/>
      : <SearchableField definition={{...definition,help:'Leave as Not provided if you don’t know your taluk. Selecting a taluk does not verify your location.'}} value={value} update={update} options={options}/>}
    {options.length>0 && <button className={`${textLink} text-left`} type="button" onClick={()=>{
      if(manual && value && !options.includes(value)) update('taluk','');
      setManual(!manual);
    }}>{manual ? (value && !options.includes(value) ? 'Clear entry and choose from suggestions' : 'Choose from district suggestions') : 'Enter a taluk not listed'}</button>}
  </div>;
}
function ProfileEditorField({definition:f,profile,update,error,required}: {definition:Field;profile:Profile;update:EditFieldProps['update'];error?:string;required?:boolean}) {
  const props={definition:f,value:profile[f.key],update,error,required};
  if(f.key==='taluk') return <TalukEditor key={`${profile.state}:${profile.district.trim()}`} {...props} state={profile.state} district={profile.district.trim()}/>;
  if(f.key==='district') {
    if(!provided(profile.state)) return <div><p className="font-semibold text-navy">District</p><p className="mt-1">Not provided. Select a state first.</p></div>;
    if(profile.state==='Karnataka') return <SearchableField {...props} options={karnatakaDistricts}/>;
    return <FieldInput {...props} definition={{...f,help:'District suggestions are available for Karnataka only. Enter your district if known.'}} placeholder="Not provided"/>;
  }
  if(['udyam','investmentAsset','loan','investmentPlanned'].includes(f.key)) return <RadioField {...props}/>;
  if(f.type==='number') return <CurrencyField {...props}/>;
  const options=(f.key==='timing' || f.key==='investmentPurpose') && f.options && props.value && !f.options.includes(props.value) ? [...f.options,props.value] : f.options;
  return <FieldInput {...props} definition={{...f,options}} placeholder="Not provided"/>;
}
function FundingEditor({profile,update,errors}: {profile:Profile;update:EditFieldProps['update'];errors:Partial<Record<FieldKey,string>>}) {
  const id = useId();
  return <div className="space-y-5">
    {financeSections(profile).map(({title,fields},index)=><section key={title} aria-labelledby={`${id}-${index}`} className="rounded-lg border border-line p-4">
      <h3 id={`${id}-${index}`} className="mb-3 text-base font-bold text-navy">{title}</h3>
      <div className="grid items-start gap-4 sm:grid-cols-2">{fields.map(f=><div key={f.key} className={`min-w-0 ${['loan','investmentPlanned','investmentAsset'].includes(f.key) ? 'sm:col-span-2' : ''}`}>
        <ProfileEditorField definition={f} profile={profile} update={update} error={errors[f.key]}/>
      </div>)}</div>
    </section>)}
    <p>Scheme Navigator does not approve loans or guarantee subsidies. A loan request or planned investment does not establish scheme eligibility.</p>
  </div>;
}
const requirementDescriptions: Record<string,string> = {
  'Working capital':'Cover day-to-day costs such as stock, wages, and bills.',
  'Machinery and equipment':'Buy or replace the machines and tools your business uses.',
  'Technology upgrades':'Improve how you work with better software, automation, or digital tools.',
  'Quality certification':'Get your products or processes certified against recognised standards.',
  'Business expansion':'Increase production, open another location, or reach new markets.',
  'Intellectual property support':'Protect your brand, inventions, or product designs.',
};
function RequirementOptions({selected, onChange, showDescriptions=false}: {selected:string[]; onChange?:(value:string[])=>void; showDescriptions?:boolean}) {
  const id=useId();
  return <div className="grid gap-2 sm:grid-cols-2">{needs.map((need,index)=>{
    const checked=selected.includes(need);
    const style=`flex min-h-11 min-w-0 items-center gap-2.5 rounded-lg border px-3 py-2 text-sm leading-5 ${checked ? 'border-blue-200 bg-blue-50 text-blue-900' : 'border-line'}`;
    return onChange
      ? <label key={need} className={`${style} cursor-pointer ${showDescriptions ? 'items-start py-3 hover:border-blue-300' : ''}`}>
          <input type="checkbox" className={`size-4 shrink-0 accent-brand ${showDescriptions ? 'mt-0.5' : ''}`} aria-labelledby={`${id}-${index}`} aria-describedby={showDescriptions ? `${id}-${index}-help` : undefined} checked={checked} onChange={event=>onChange(event.target.checked ? [...selected,need] : selected.filter(value=>value!==need))}/>
          <span className="min-w-0"><span id={`${id}-${index}`} className={showDescriptions ? 'font-semibold text-navy' : undefined}>{need}</span>{showDescriptions && <span id={`${id}-${index}-help`} className="mt-1 block text-muted">{requirementDescriptions[need]}</span>}</span>
        </label>
      : <div key={need} className={style}><Icon name={checked ? 'check' : 'x'} size={14}/><span className="sr-only">{checked ? 'Selected: ' : 'Not selected: '}</span>{need}</div>;
  })}</div>;
}
function changeProfile(profile: Profile, key: FieldKey, value: string): Profile {
  if (profile[key]===value) return profile;
  return {...profile,[key]:value,
    ...(key==='operation' ? {activityDetail:''} : {}),
    ...(key==='state' ? {district:'',city:'',taluk:''} : {}),
    ...(key==='district' ? {taluk:''} : {}),
    ...(key==='udyam' && value!=='Yes' ? {udyamNumber:''} : {}),
  };
}
const stepCopy = ['Start with a few simple details about your business.','Tell us how your business is classified. It’s okay if you’re not sure.','Tell us where your business operates. Enter any proposed project location separately under Investment and funding.','Tell us what your business does day to day.','Select all the types of support that would help your business.','Tell us about any planned investments or funding needs.'];
const clarificationFields = [
  baseFields[1][1], baseFields[3][0], ...baseFields[2].filter(f=>f.key!=='city'), baseFields[1][0], amountField, tarunField, investmentLocationField,
];
function Wizard({profile, update, setNeeds, step, notify}: {profile: Profile; update: (key: FieldKey,value: string) => void; setNeeds: (value: string[]) => void; step: number; notify: (text: string) => void}) {
  return <><Heading title="Build your business profile" description="Your answers help narrow down schemes. Leave an answer blank if you don’t know it."/><div className="grid gap-5 lg:grid-cols-[235px_minmax(0,640px)]"><aside className={`${surface} self-start p-4`}><p className="mb-3 text-sm font-semibold text-muted">Step {step + 1} of {steps.length}</p><Progress label="Onboarding progress" percent={Math.round((step + 1) / steps.length * 100)}/><ol className="mt-4 hidden space-y-1 lg:block">{steps.map((s,i) => <li key={s}><a aria-current={i === step ? 'step' : undefined} href={`#onboarding/${i+1}`} className={`flex min-h-11 items-center gap-2 rounded-lg px-2 text-sm ${i===step ? 'bg-blue-50 font-semibold text-blue-800' : 'text-muted hover:bg-slate-50'}`}><span className="grid size-6 shrink-0 place-items-center rounded-full border border-line bg-white text-xs">{i+1}</span>{s}</a></li>)}</ol></aside><form className={`${surface} p-5 sm:p-7`} onSubmit={e => {e.preventDefault(); go(step === 5 ? 'review' : `onboarding/${step+2}`);}}><h2 className="text-2xl font-bold tracking-tight">{steps[step]}</h2><p className="mb-6 mt-2 text-sm leading-6 text-muted">{stepCopy[step]}</p><div className="grid gap-4 sm:grid-cols-2">{fieldsFor(step,profile).map(f => <ProfileField key={f.key} definition={f} profile={profile} update={update}/>)}{step===4 && <div className="sm:col-span-2"><RequirementOptions selected={profile.needs} onChange={setNeeds}/></div>}</div><div className="mt-8 flex flex-wrap items-center justify-between gap-2 border-t border-line pt-4"><a className={secondary} href={step ? `#onboarding/${step}` : '#profile'}><Icon name="back" size={16}/>Back</a><div className="flex flex-wrap gap-2"><button type="button" className={secondary} onClick={() => notify('Progress saved in this browser session.')}>Save progress</button><button className={primary} type="submit">{step === 5 ? 'Review profile' : 'Continue'}<Icon name="arrow" size={16}/></button></div></div></form></div></>;
}
function validateProfileSection(step: number, draft: Profile) {
  const errors: Partial<Record<FieldKey,string>> = {};
  if (step===0 && !draft.name.trim()) errors.name='Enter your business name.';
  if (step===2) {
    if (!provided(draft.state)) errors.state='Select the state where the business operates.';
    else if (draft.state==='Karnataka' && !provided(draft.district)) errors.district='Select the district before adding your taluk.';
  }
  if (step===1 && draft.udyam==='Yes') {
    const number=normalizeUdyamNumber(draft.udyamNumber);
    if (number && !udyamNumberPattern.test(number)) {
      errors.udyamNumber=`Use ${udyamNumberFormat}: UDYAM, two letters, then two and seven digits, separated by hyphens. You can also leave it blank.`;
    }
  }
  if (step===5) {
    if (draft.investmentPlanned==='Yes' && parseRupees(draft.investment)===null) errors.investment='Enter a non-negative INR amount, such as 2,50,000 or 0, with up to two decimal places. You can also leave it blank.';
    if (draft.loan==='Yes' && parseRupees(draft.amount)===null) errors.amount='Enter a non-negative INR amount, such as 5,00,000 or 0, with up to two decimal places. You can also leave it blank.';
  }
  return errors;
}
function saveFinanceDraft(profile: Profile, draft: Profile) {
  const next = {...profile};
  // Keep hidden details for later without letting an invalid hidden amount block Save.
  for (const f of [loanField,...loanDetails,tarunField,investmentPlanField,...investmentFields]) {
    const value = draft[f.key].trim();
    next[f.key] = f.type==='number' ? parseRupees(value) ?? profile[f.key] : value;
  }
  return next;
}
function ProfileReview({profile, review, save}: {profile: Profile; review: boolean; save:(profile:Profile)=>void}) {
  const {missingBasic,missingScheme} = completion(profile);
  const dialog = useRef<HTMLDialogElement>(null);
  const heading = useRef<HTMLHeadingElement>(null);
  const editProfile = useRef<HTMLButtonElement>(null);
  const opener = useRef<HTMLElement | null>(null);
  const [editor,setEditor] = useState<{step:number | null;field?:string} | null>(null);
  const step = editor?.step ?? null;
  const [draft,setDraft] = useState(profile);
  const [submitted,setSubmitted] = useState(false);
  const errors = submitted && step!==null ? validateProfileSection(step,draft) : {};
  const editorTitle=step===null ? 'Edit profile' : `Edit ${steps[step].toLowerCase()}`;
  const description=step===1 ? 'Choose your enterprise classification and tell us separately whether you’re registered with Udyam. Scheme Navigator does not verify these answers.'
    : step===2 ? stepCopy[2]
    : step===4 ? 'You can select more than one requirement. Choose all the types of support that would help your business.'
    : step===5 ? 'Tell us separately whether you need a loan and whether you’re planning an investment. You can answer one without the other.'
    : step===null ? 'Choose a section to update. Changes are saved only in this browser session.' : stepCopy[step];
  useEffect(()=>{
    const modal=dialog.current;
    if (!editor || !modal) return;
    if (!modal.open) modal.showModal();
    const label=editor.field ? [...modal.querySelectorAll<HTMLLabelElement>('label[for]')].find(el=>el.textContent?.startsWith(editor.field!)) : undefined;
    (label?.control ?? heading.current)?.focus({preventScroll:true});
    modal.scrollTop=0;
  },[editor]);
  const edit = (index: number | null, label?: string) => {
    if (!dialog.current?.open) opener.current=document.activeElement instanceof HTMLElement ? document.activeElement : null;
    setDraft(index===5 ? {...profile,
      investmentPurpose:profile.investmentPurpose==='Machinery' ? 'Machinery purchase' : profile.investmentPurpose,
      investmentAsset:profile.investmentAsset==='Relates to an existing asset' ? 'Existing asset' : profile.investmentAsset,
      investmentStatus:profile.investmentStatus==='Planned' ? investmentStatuses[0] : profile.investmentStatus==='Already started' ? investmentStatuses[1] : profile.investmentStatus,
    } : profile);
    setSubmitted(false);
    setEditor({step:index,field:label});
  };
  const updateDraft = (key:FieldKey,value:string) => setDraft(current=>
    key==='udyam' ? {...current,udyam:value} : changeProfile(current,key,value));
  return <>
    <Heading title={review ? 'Review your business profile' : 'My Business Profile'} description="Check your information and update anything that has changed." extra={<button ref={editProfile} className={secondary} aria-haspopup="dialog" onClick={()=>edit(null)}>Edit profile</button>}/>
    <div className="mb-4"><Panel title="Profile checklist"><ProfileProgress profile={profile}/>
      <div className="mt-3 grid gap-3 sm:grid-cols-2">{[{name:'Basic profile requirements',items:missingBasic},{name:'Scheme-specific information',items:missingScheme}].map(({name,items})=><div key={name}>
        <h3 className="font-semibold text-navy">{name} · {items.length} missing</h3>
        {items.length ? <ul className="flex flex-wrap gap-x-4">{items.map(item=><li key={item.label}><button className={`${textLink} text-left`} aria-haspopup="dialog" onClick={()=>edit(item.step-1,item.label)}>{item.label}<Icon name="chevron" size={14}/></button></li>)}</ul> : <p>Nothing missing in this group.</p>}
      </div>)}</div>
      <p className="mt-2">Scheme-specific fields depend on your location and funding needs. A missing answer isn’t a failed eligibility check.</p>
    </Panel></div>
    <div className="grid gap-4 lg:grid-cols-2">{steps.map((section,index)=><Panel key={section} title={section}>
      {index===4 ? <><RequirementOptions selected={profile.needs}/>{!profile.needs.length && <p className="mt-2">No requirements selected. Edit this section if you’d like to add the types of support you need.</p>}</> : <dl className="space-y-2">
        {fieldsFor(index,profile).map(f=><div key={f.key} className="flex flex-wrap justify-between gap-x-4"><dt>{f.label}</dt><dd className="font-medium text-ink wrap-anywhere">{f.type==='number' ? parseRupees(profile[f.key]) ? formatRupees(profile[f.key]) : 'Not provided' : (index===5 ? profile[f.key].trim() : provided(profile[f.key]) && profile[f.key]) || 'Not provided'}</dd></div>)}
        {index===1 && <div className="flex flex-wrap justify-between gap-x-4"><dt>Classification source</dt><dd className="font-medium text-ink">{classificationSource(profile)}</dd></div>}
      </dl>}
      {index===2 && profile.state==='Karnataka' && (!provided(profile.district) || !provided(profile.taluk)) && <p className="mt-2">Add your business district and taluk if known. These details do not confirm the investment project location or policy zone.</p>}
      {index===5 && <p className="mt-2">{investmentHint}</p>}
      <button type="button" className={textLink} aria-haspopup="dialog" onClick={()=>edit(index)}>Edit {section.toLowerCase()} <Icon name="arrow" size={15}/></button>
    </Panel>)}</div>
    <a href="#schemes" className={`${primary} mt-5`}>Discover Relevant Schemes <Icon name="arrow" size={17}/></a>
    <dialog ref={dialog} aria-labelledby="profile-edit-title" aria-describedby="profile-edit-description" className="fixed inset-0 m-auto max-h-[calc(100dvh-2rem)] w-[min(640px,calc(100%-2rem))] max-w-none overflow-y-auto rounded-xl border border-line bg-white p-5 backdrop:bg-slate-900/45 sm:p-6" onClose={()=>{
      setEditor(null);
      (opener.current?.isConnected ? opener.current : editProfile.current)?.focus({preventScroll:true});
    }}>
      <h2 ref={heading} id="profile-edit-title" tabIndex={-1} className="text-xl font-bold text-navy">{editorTitle}</h2>
      <p id="profile-edit-description" className="mt-2 text-sm leading-6 text-muted">{description}</p>
      {step===null ? <div className="mt-4">
        <div className="grid gap-2 sm:grid-cols-2">{steps.map((section,index)=><button key={section} className={`${secondary} justify-between text-left`} type="button" onClick={()=>edit(index)}>{section}<Icon name="chevron" size={16}/></button>)}</div>
        <div className="mt-5 flex justify-end border-t border-line pt-4"><button type="button" className={secondary} onClick={()=>dialog.current?.close()}>Cancel</button></div>
      </div> : <form key={step} noValidate className="mt-4 text-sm leading-5 text-muted" onSubmit={event=>{
        event.preventDefault();
        setSubmitted(true);
        const form=event.currentTarget;
        if (Object.keys(validateProfileSection(step,draft)).length) {
          requestAnimationFrame(()=>form.querySelector<HTMLElement>('[aria-invalid="true"]')?.focus());
          return;
        }
        const next=step===5 ? saveFinanceDraft(profile,draft) : {...draft};
        if(step!==5) for(const f of fieldsFor(step,draft)) next[f.key]=draft[f.key].trim();
        if(step===1) next.udyamNumber=next.udyam==='Yes' ? normalizeUdyamNumber(next.udyamNumber) : '';
        if(step===2 && !provided(next.district)) next.taluk='';
        save(next);
        dialog.current?.close();
      }}>
        {step===4 ? <fieldset aria-describedby="requirements-guidance">
          <legend className="mb-2 font-semibold text-navy">What support would help your business?</legend>
          <RequirementOptions selected={draft.needs} onChange={value=>setDraft(current=>({...current,needs:value}))} showDescriptions/>
          <p className="mt-3" role="status">{draft.needs.length>0 ? `${draft.needs.length} selected` : 'No requirements selected. If you’re unsure what support you need, you can save without selecting anything.'}</p>
          <p id="requirements-guidance" className="mt-2">Your choices help you discover relevant schemes. They do not establish eligibility.</p>
        </fieldset> :
          step===5 ? <FundingEditor profile={draft} update={updateDraft} errors={errors}/> :
          <div className="grid items-start gap-4 sm:grid-cols-2">{fieldsFor(step,draft).map(f=><div key={f.key} className={`min-w-0 ${['udyam','udyamNumber'].includes(f.key) ? 'sm:col-span-2' : ''}`}>
            <ProfileEditorField definition={f} profile={draft} update={updateDraft} error={errors[f.key]} required={f.key==='name' || f.key==='state' || (f.key==='district' && draft.state==='Karnataka')}/>
          </div>)}</div>}
        {step===2 && <>
          {draft.state!==profile.state && profile.district && !draft.district && <p role="status" className="mt-3 rounded-lg bg-blue-50 p-3 text-navy">District and Taluk were reset because the state changed.</p>}
          {draft.district!==profile.district && draft.district && profile.taluk && !draft.taluk && <p role="status" className="mt-3 rounded-lg bg-blue-50 p-3 text-navy">Taluk was reset because the district changed. Leave it as Not provided if you aren’t sure.</p>}
          <p className="mt-3">Location details are user-provided, not officially verified. Karnataka industrial policy zones require verified policy data and are never inferred from the city, district or taluk.</p>
        </>}
        <div className="mt-5 flex flex-wrap items-center justify-between gap-3 border-t border-line pt-4"><p>Saved in this browser session only.</p><div className="flex flex-wrap gap-2"><button type="button" className={secondary} onClick={()=>dialog.current?.close()}>Cancel</button><button className={primary} type="submit">Save</button></div></div>
      </form>}
    </dialog>
  </>;
}
const needsClarification = (r: ReturnType<typeof assess>['rows'][number]) => r.state==='Unknown' && (!r.value || r.value==='Not sure' || r.value==='Other') && clarificationFields.some(f=>f.key===r.key);
const checkLabels = [
  {status:'match',label:'Satisfied',explanation:'Your answer meets the known condition.'},
  {status:'no',label:'Not satisfied',explanation:'Your answer conflicts with the known condition.'},
  {status:'more',label:'Unknown',explanation:'More information or official confirmation is needed.'},
] as const;
function AssessmentRows({scheme, profile, compact = false}: {scheme: Scheme; profile: Profile; compact?: boolean}) {
  const {rows} = assess(scheme,profile);
  return <><details className="mb-2"><summary className="min-h-11 py-2 font-semibold text-blue-700">{compact ? 'How should I understand this result?' : 'What the condition statuses mean'}</summary><ul className="space-y-2 pb-3">{checkLabels.map(item=><li key={item.label} className="flex flex-wrap items-center gap-x-2"><StatusBadge status={item.status} label={item.label}/><span>{item.explanation}</span></li>)}</ul>{compact && <p className="pb-3 font-semibold text-navy">Unknown does not mean ineligible.</p>}</details><ul aria-label="Eligibility conditions" className="divide-y divide-line overflow-hidden rounded-lg border border-line">{rows.map(r=><li key={r.label} className={`grid gap-2 p-4 ${compact ? 'sm:grid-cols-[minmax(0,1fr)_minmax(0,1fr)_auto] sm:items-start sm:gap-x-4' : ''}`}>
    <div className={compact ? 'contents' : 'flex flex-wrap items-start justify-between gap-2'}><h3 className="font-semibold text-navy">{r.label}</h3><span className={compact ? 'sm:col-start-3 sm:row-start-1' : undefined}><StatusBadge status={r.state === 'Satisfied' ? 'match' : r.state === 'Not satisfied' ? 'no' : 'more'} label={r.state}/></span></div>
    {r.key && <p className={`wrap-anywhere ${compact ? 'sm:col-start-2 sm:row-start-1' : ''}`}><strong className="text-ink">Your information:</strong> {r.value ? r.key === 'amount' ? formatRupees(r.value) : r.value : 'Not provided or not confirmed'}</p>}<p className={compact ? 'sm:col-span-3' : undefined}>{r.note}</p>
  </li>)}</ul></>;
}
const formatRupees = (value: string) => new Intl.NumberFormat('en-IN',{style:'currency',currency:'INR',minimumFractionDigits:0,maximumFractionDigits:2}).format(Number(value.replaceAll(',','').replace(/^₹\s*/,'')));
const eligibilitySummary = {
  match:'Your answers match the initial conditions checked here. This is not an official eligibility decision or approval.',
  more:'Some conditions cannot be assessed yet. Missing information is not treated as a failed condition.',
  no:'At least one answer conflicts with a known condition. Check your answers or confirm the current rules with the official authority.',
};
function OfficialSources({scheme,details,loading,error}: {scheme: Scheme;details:SchemeDetails|null;loading:boolean;error:string}) {
  const {date} = sourceVerification(scheme);
  return <Panel title="Official sources and information" sectionId="official-sources">
    <p>{sourceNotice}</p>
    {loading && <p className="mt-3" role="status">Loading authoritative source records.</p>}
    {error && <p className="mt-3" role="alert">{error}</p>}
    <dl className="mt-4 grid gap-3 rounded-lg bg-canvas p-3"><div><dt className="font-semibold text-navy">Government authority</dt><dd>{details?.authority.name ?? scheme.authority} · {scheme.jurisdiction}</dd></div><div><dt className="font-semibold text-navy">Source verification</dt><dd><VerificationIndicator scheme={scheme}/></dd></div><div><dt className="font-semibold text-navy">Last verified</dt><dd>{date ? formatDate(date) : 'Verification date unavailable'}</dd></div></dl>
    {details?.sources.map(source=><div key={source.id} className="mt-3 border-t border-line pt-3"><p className="font-semibold text-navy">{source.title}</p><p>{source.publisher} · Checked {source.checked_at}</p><a target="_blank" rel="noreferrer" className={textLink} href={source.official_url}>Open official source <Icon name="external" size={15}/></a></div>)}
    <a target="_blank" rel="noreferrer" className={`${primary} mt-4 w-full`} href={details?.scheme.official_scheme_url ?? scheme.official}>Visit Official Website <Icon name="external" size={16}/></a>
    {scheme.guidelines === scheme.official ? <p className="mt-3">Use the official portal above to find the latest guidelines or notifications.</p> : <a target="_blank" rel="noreferrer" className={`${textLink} block py-2.5`} href={scheme.guidelines}>{scheme.id==='mudra' ? 'PMMY scheme information · Ministry of Finance' : 'Official guidelines or policy portal'} <span className="inline-flex align-middle"><Icon name="external" size={14}/></span></a>}
  </Panel>;
}
function SectionJump({id, children}: {id:string; children:ReactNode}) {
  return <a className={textLink} href={`#${id}`} onClick={e=>{const section=document.getElementById(id);if(section){e.preventDefault();section.focus({preventScroll:true});section.scrollIntoView({block:'start'});}}}>{children}</a>;
}
const pmmyPageLinks = [
  ['scheme-overview','Overview'],
  ['scheme-conditions','Eligibility'],
  ['loan-categories','Loan categories'],
  ['scheme-documents','Documents'],
  ['scheme-process','Application process'],
  ['official-sources','Official sources'],
] as const;
const pmmyApplicationSteps = [
  {title:'Understand the scheme and loan categories',text:'Compare the loan ranges and review the conditions for the category that covers your requested amount.'},
  {title:'Review what your business needs',text:'Estimate how much you need, what you will use it for, and what information you can provide.'},
  {title:'Identify a participating financial institution',text:'Check that the institution participates in PMMY and serves your business needs.'},
  {title:'Ask the institution what it requires',text:'Confirm its current terms, document checklist, and official application channel.'},
  {title:'Submit directly through the lender',text:'Use the institution’s official process to submit your application and any requested documents.'},
  {title:'Wait for the lender’s decision',text:'The institution assesses your application and decides whether to lend and on what terms.'},
];
const pmmyQuestions: Partial<Record<FieldKey,string>> = {
  operation:'What type of activity does your business carry out?',
  size:'How is your business classified?',
  amount:'How much do you intend to borrow?',
  tarun:'Have you successfully repaid an earlier Tarun loan?',
};
function PmmySources({scheme,details,loading,error}: {scheme: Scheme;details:SchemeDetails|null;loading:boolean;error:string}) {
  const {date} = sourceVerification(scheme);
  return <Panel title="Official sources and information" sectionId="official-sources">
    <dl className="grid gap-3 rounded-lg bg-canvas p-3"><div><dt className="font-semibold text-navy">Government authority</dt><dd>{pmmyAuthority}</dd></div><div><dt className="font-semibold text-navy">Information verification</dt><dd><VerificationIndicator scheme={scheme}/></dd></div><div><dt className="font-semibold text-navy">Last verified</dt><dd>{date ? formatDate(date) : 'Date unavailable'}</dd></div></dl>
    <p className="mt-3">Before acting, confirm current scheme terms with the official government source or a participating lender.</p>
    {loading && <p className="mt-3" role="status">Loading authoritative source records.</p>}
    {error && <p className="mt-3" role="alert">{error}</p>}
    <ul className="mt-3 divide-y divide-line">{(details?.sources ?? pmmySources.map(source=>({id:source.url,publisher:source.authority,title:source.name,official_url:source.url,checked_at:'',relevant_section:null,verification_status:'needs_review'}))).map(source=><li className="py-2" key={source.id}><p className="font-semibold text-navy">{source.title}</p><p>{source.publisher}</p>{source.checked_at && <p>Checked {source.checked_at}</p>}<a className={textLink} target="_blank" rel="noreferrer" href={source.official_url} aria-label={`Open official source: ${source.title}`}>Open official source <Icon name="external" size={15}/></a></li>)}</ul>
    <details className="border-t border-line pt-1"><summary className="min-h-11 py-2 font-semibold text-blue-700">About this information</summary><p className="pb-1">Scheme information is based on published government sources. Scheme rules, lender requirements and application availability may change.</p></details>
  </Panel>;
}
function PmmySave({saved, save}: {saved:boolean; save:()=>void}) {
  return <button type="button" className={secondary} aria-pressed={saved} onClick={save}><Icon name="bookmark" filled={saved} size={17}/>{saved ? 'Remove from saved' : 'Save Scheme'}</button>;
}
function PmmyOfficialLink() {
  return <a className={primary} target="_blank" rel="noreferrer" href={pmmySources[0].url}>Visit Official Website <Icon name="external" size={16}/></a>;
}
function PmmyDetails({scheme, profile, saved, save}: {scheme: Scheme; profile: Profile; saved: boolean; save: () => void}) {
  const {details,loading,error}=useSchemeDetails(scheme.id);
  const {rows,status} = assess(scheme,profile);
  const hasWorkingCapitalNeed = profile.needs.includes(scheme.need);
  const unanswered = rows.filter(needsClarification);
  const missingCount = completion(profile).missing.length;
  const locality = profile.city.trim() || profile.district.trim() || profile.taluk.trim();
  const location = locality ? [locality,profile.state==='Other state' ? '' : profile.state.trim()].filter(Boolean).join(', ') : '';
  const profileFacts = [['Business',profile.name.trim()],['Location',location],['Business requirement',hasWorkingCapitalNeed ? scheme.need : profile.needs.join(', ')]];
  return <>
    <a className={`${textLink} mb-2`} href={discoveryHref()} onClick={followRoute}><Icon name="back" size={16}/>Back to Schemes</a>
    <header className={`${surface} overflow-hidden`}>
      <div className="flex flex-wrap items-center justify-between gap-5 p-5 sm:p-6">
        <div className="flex min-w-0 flex-1 basis-[400px] items-start gap-3 sm:gap-4">
          <span className={`grid size-11 shrink-0 place-items-center rounded-xl sm:size-14 ${tones[scheme.colour]}`}><Icon name={scheme.icon} size={25}/></span>
          <div className="min-w-0">
            <p className="mb-1 text-sm font-semibold tracking-wide text-blue-800 uppercase">{supportTypes[scheme.category]}</p>
            <h1 className="text-[25px] leading-tight font-bold tracking-[-0.035em] text-navy sm:text-[34px]">{scheme.name}</h1>
            <p className="mt-1.5 text-sm text-muted">{pmmyAuthority}</p>
            <p className="mt-2 text-sm leading-5 text-ink">Business loans for eligible micro enterprises through participating financial institutions.</p>
          </div>
        </div>
        <div className="flex flex-wrap items-center gap-2">
          <PmmySave saved={saved} save={save}/>
        </div>
      </div>
      <div className="flex flex-wrap items-center gap-x-6 gap-y-3 border-t border-line bg-canvas px-5 py-3 text-sm sm:px-6">
        <div className="flex flex-wrap items-center gap-2"><span className="font-semibold text-navy">Preliminary eligibility</span><StatusBadge status={status}/></div>
        <div className="flex flex-wrap items-center gap-2"><span className="font-semibold text-navy">Source verification</span><VerificationIndicator scheme={scheme}/></div>
      </div>
      <div className="grid gap-1 border-t border-line px-5 py-3 text-sm leading-5 text-muted sm:px-6">
        {hasWorkingCapitalNeed && <p>Based on the business information you’ve provided, this scheme may be relevant to your working capital requirements.</p>}
        <p className="font-medium text-navy">A potential match is preliminary guidance, not confirmation of eligibility or loan approval.</p>
      </div>
    </header>
    <nav aria-label="On this page" className="my-4 flex flex-wrap gap-x-5 border-b border-line">{pmmyPageLinks.map(([id,label])=><SectionJump key={id} id={id}>{label}</SectionJump>)}</nav>
    <div className="grid min-w-0 items-start gap-5 xl:grid-cols-[minmax(0,1fr)_310px]">
      <div className="grid min-w-0 gap-4">
        <Panel title="Understanding the scheme" sectionId="scheme-overview">
          <p>Pradhan Mantri MUDRA Yojana helps eligible, income-generating micro enterprises access institutional credit through participating banks, financial institutions and other eligible lenders. Loans can support eligible activities such as making products, trading goods or providing services.</p>
          <p className="mt-3 rounded-lg bg-blue-50 p-3 text-navy"><strong>This is a loan programme, not a government grant or free financial assistance.</strong> The participating lender decides whether to approve the loan and sets interest rates and repayment terms.</p>
        </Panel>
        <Panel title="Why this scheme may be relevant to your business">
          <dl className="mb-3 grid gap-3 rounded-lg bg-canvas p-3 sm:grid-cols-3">{profileFacts.map(([label,value])=><div key={label} className="min-w-0"><dt className="font-semibold text-navy">{label}</dt><dd className="wrap-anywhere">{value || 'Information not provided'}</dd></div>)}</dl>
          {hasWorkingCapitalNeed ? <p>You indicated that your business needs working capital. PMMY may be relevant because it supports eligible income-generating micro enterprises through institutional loans.</p> : <p>Your profile does not list working capital as a need. If you need funding for day-to-day business costs, you can <a className={textLink} href="#onboarding/5">update your business requirements</a>.</p>}
          <h3 className="mt-3 font-semibold text-navy">What this does not mean</h3>
          <p>This result is not an official assessment or approval. Additional scheme requirements and lender-specific conditions still need to be checked.</p>
        </Panel>
        <Panel title="Your preliminary eligibility assessment" sectionId="scheme-conditions">
          <p>Review how your business information compares with the known scheme requirements.</p>
          <p className="mt-1">{eligibilitySummary[status]} Only the checks shown below have been assessed. Other lender-specific and scheme-related conditions may apply. Your lender will assess the complete application.</p>
          {!rows.some(row=>row.state==='Unknown') && missingCount>0 && <p className="mt-1">Your profile contains enough information to assess the checks displayed below. {missingCount===2 ? 'Two other profile items are still incomplete.' : missingCount===1 ? 'One other profile item is still incomplete.' : `${missingCount} other profile items are still incomplete.`}</p>}
          <AssessmentRows scheme={scheme} profile={profile} compact/>
          <div className="mt-4 rounded-lg bg-canvas p-3.5"><h3 className="font-bold text-navy">Information still needed</h3>
            {unanswered.length ? <ul className="mt-1 list-disc pl-5">{unanswered.map(row=><li key={row.label}>{(row.key && pmmyQuestions[row.key]) || row.label}</li>)}</ul> : <p>No profile answers are missing for the checks shown. Your lender may request additional information.</p>}
            <div className="mt-2 flex flex-wrap gap-x-4"><a className={textLink} href="#profile">Update Business Profile <Icon name="arrow" size={15}/></a><a className={textLink} href={`#${unanswered.length ? 'clarify' : 'assessment'}/${scheme.id}`}>{unanswered.length ? 'Answer missing questions' : 'View Full Assessment'} <Icon name="arrow" size={15}/></a></div>
          </div>
        </Panel>
        <Panel title="Understand the loan categories" sectionId="loan-categories">
          <p className="mb-4">These are scheme-level loan categories. The actual amount offered depends on lender assessment and applicable conditions.</p>
          <dl className="grid grid-cols-1 gap-2.5 sm:grid-cols-2">{pmmyLoanCategories.map(({name,limit})=><div key={name} className="rounded-lg border border-line bg-canvas p-3.5"><dt className="font-bold text-navy">{name}</dt><dd className="mt-0.5 font-medium">{limit}</dd></div>)}</dl>
          {details?.benefits.map(benefit=><p key={benefit.id} className="mt-3"><strong className="text-navy">{benefit.name}:</strong> {benefit.display_text}{benefit.uncertainty_note && ` ${benefit.uncertainty_note}`}</p>)}
          <p className="mt-3"><strong className="text-navy">Previous repayment:</strong> {tarunPlusRequirement}</p>
        </Panel>
        <Panel title="What you may need to prepare" sectionId="scheme-documents">
          <h3 className="font-semibold text-navy">General information a lender may request</h3>
          <ul className="mt-1 list-disc space-y-1 pl-5"><li>Identity and address information.</li><li>Business details, requested loan amount and intended use.</li></ul>
          <p className="mt-3">This page does not list any verified universal document requirements.</p>
          <h3 className="mt-3 font-semibold text-navy">Confirm with your lender</h3>
          <p>Documentation requirements can vary between participating lenders. Confirm the latest checklist with your chosen institution.</p>
        </Panel>
        <Panel title="Application process" sectionId="scheme-process">
          <ol className="grid gap-3">{pmmyApplicationSteps.map(({title,text},i)=><li key={title} className="flex items-start gap-3"><span className="grid size-7 shrink-0 place-items-center rounded-full bg-blue-50 font-semibold text-blue-800">{i+1}</span><div><h3 className="font-semibold text-navy">{title}</h3><p>{text}</p></div></li>)}</ol>
          <p className="mt-3 border-t border-line pt-3">Scheme Navigator does not approve loans, submit applications or guarantee funding.</p>
        </Panel>
      </div>
      <aside className="min-w-0 xl:sticky xl:top-5"><PmmySources scheme={scheme} details={details} loading={loading} error={error}/></aside>
    </div>
    <section className="mt-4 rounded-xl border border-blue-100 bg-blue-50 p-5 text-sm leading-6 text-navy sm:p-6"><h2 className="mb-2 text-lg font-bold">Before you proceed</h2><p>Scheme Navigator provides preliminary information based on the business information you provide. It does not make official eligibility decisions, approve loans, guarantee financial assistance or replace advice from participating financial institutions.</p><p className="mt-2">Final lending decisions are made by the participating financial institution based on its assessment and applicable requirements.</p></section>
    <div className={`${surface} mt-4 flex flex-col gap-2 p-4 sm:flex-row sm:flex-wrap`} aria-label="Scheme actions"><PmmyOfficialLink/><a className={secondary} href="#profile">Update Business Profile</a><PmmySave saved={saved} save={save}/></div>
  </>;
}
function Details({scheme, profile, saved, save, assessment}: {scheme: Scheme; profile: Profile; saved: boolean; save: () => void; assessment: boolean}) {
  if (scheme.id === 'mudra' && !assessment) return <PmmyDetails scheme={scheme} profile={profile} saved={saved} save={save}/>;
  const {details,loading,error}=useSchemeDetails(scheme.id);
  const [explanation,setExplanation]=useState<ExplanationResult|null>(null);
  const [followUp,setFollowUp]=useState<FollowUpResult|null>(null);
  const [followUpQuestion,setFollowUpQuestion]=useState('');
  const [freeTierConfirmed,setFreeTierConfirmed]=useState(false);
  const [aiLoading,setAiLoading]=useState(false);
  const [aiError,setAiError]=useState('');
  const [recordLoading,setRecordLoading]=useState(false);
  const [recordError,setRecordError]=useState('');
  const {rows,status} = assess(scheme,profile);
  const unknown = rows.filter(r=>r.state==='Unknown');
  const unanswered = unknown.filter(needsClarification);
  const authorityChecks = unknown.filter(r=>!needsClarification(r));
  const canonicalId=canonicalSchemeId(scheme.id);
  const typedProfile=toTypedProfile(profile);
  const explain=async()=>{
    setAiLoading(true);
    setAiError('');
    try{
      setExplanation(await api.explain(canonicalId,typedProfile,freeTierConfirmed));
    }catch(reason){
      setAiError(reason instanceof SchemeNavigatorApiError ? reason.message : 'The explanation could not be loaded.');
    }finally{setAiLoading(false);}
  };
  const ask=async()=>{
    if(!followUpQuestion.trim()){setAiError('Enter a question about this scheme.');return;}
    setAiLoading(true);
    setAiError('');
    try{
      setFollowUp(await api.followUp(canonicalId,typedProfile,followUpQuestion,freeTierConfirmed));
    }catch(reason){
      setAiError(reason instanceof SchemeNavigatorApiError ? reason.message : 'The follow-up could not be answered.');
    }finally{setAiLoading(false);}
  };
  const exportRecord=async()=>{
    setRecordLoading(true);
    setRecordError('');
    try{
      const response=await api.createAssessmentRecord(canonicalId,typedProfile);
      const blob=new Blob([response.serialized],{type:'application/json'});
      const url=URL.createObjectURL(blob);
      const link=document.createElement('a');
      link.href=url;
      link.download=`scheme-navigator-${canonicalId}.assessment.json`;
      link.click();
      URL.revokeObjectURL(url);
    }catch(reason){
      setRecordError(reason instanceof SchemeNavigatorApiError ? reason.message : 'The assessment record could not be created.');
    }finally{setRecordLoading(false);}
  };
  return <><a className={`${textLink} mb-2`} href={assessment ? schemeHref(scheme.id) : '#schemes'} onClick={assessment && scheme.id==='mudra' ? followRoute : undefined}><Icon name="back" size={16}/>{assessment ? 'Back to scheme details' : 'Back to schemes'}</a><Heading title={assessment ? 'Eligibility assessment' : scheme.name} description={assessment ? scheme.name : `${scheme.authority} · ${scheme.jurisdiction} · ${scheme.category}`} extra={<button className={secondary} onClick={save} aria-pressed={saved}><Icon name="bookmark" filled={saved} size={17}/>{saved ? 'Remove from saved' : 'Save scheme'}</button>}/>
  <div className="mb-4 rounded-xl border border-blue-100 bg-blue-50 p-4 sm:p-5"><div className="flex flex-wrap items-start justify-between gap-x-6 gap-y-3"><div className="min-w-0 flex-1 basis-[260px]"><div className="flex flex-wrap items-center gap-2.5"><h2 className="text-base font-bold text-navy">Preliminary eligibility assessment</h2><StatusBadge status={status}/></div><p className="mt-2 text-sm leading-5 text-navy">{eligibilitySummary[status]}</p></div>{!assessment && <a className={secondary} href={`#assessment/${scheme.id}`}>View Full Assessment <Icon name="arrow" size={16}/></a>}</div></div>
  <nav aria-label="On this page" className="mb-4 flex flex-wrap gap-x-5 border-b border-line">{!assessment && <SectionJump id="scheme-overview">Overview</SectionJump>}<SectionJump id="scheme-conditions">Conditions to check</SectionJump>{!assessment && <SectionJump id="scheme-process">Application process</SectionJump>}<SectionJump id="official-sources">Official sources</SectionJump></nav>
  <div className="grid min-w-0 items-start gap-5 xl:grid-cols-[minmax(0,1fr)_320px]"><div className="grid min-w-0 gap-4">
    {!assessment && <><Panel title="Overview" sectionId="scheme-overview"><p>{details?.scheme.summary ?? scheme.description}</p><h3 className="mt-4 font-bold text-navy">Who the scheme is intended for</h3><p className="mt-1">{intendedFor(scheme)}</p></Panel><Panel title="Benefits and support"><span className="font-semibold text-navy">{supportTypes[scheme.category]}: </span>{details?.benefits.map(benefit=><p key={benefit.id} className="mt-2"><strong className="text-navy">{benefit.name}:</strong> {benefit.display_text}{benefit.uncertainty_note && ` ${benefit.uncertainty_note}`}</p>) ?? scheme.benefit}</Panel></>}
    <Panel title="Conditions to check" sectionId="scheme-conditions"><p className="mb-2">{scheme.id!=='mudra' && `${scheme.condition} `}These checks are based on your profile and cover only selected scheme conditions.</p>
      {scheme.jurisdiction==='Karnataka Government' && <dl className="mb-3 space-y-1 rounded-lg bg-canvas p-3">{industrialLocationContext(profile).map(([label,value])=><div className="wrap-anywhere" key={label}><dt className="inline font-semibold text-navy">{label}: </dt><dd className="inline">{value}</dd></div>)}</dl>}
      <AssessmentRows scheme={scheme} profile={profile}/>
    </Panel>
    <Panel title="What we still need to know">
      {unanswered.length > 0 && <><p className="font-semibold text-navy">Add to your business profile</p><ul className="mb-3 list-disc pl-5">{unanswered.map(r=><li key={r.label}>{r.label}</li>)}</ul></>}
      {authorityChecks.length > 0 && <><p className="font-semibold text-navy">Confirm with the authority or lender</p><ul className="list-disc pl-5">{authorityChecks.map(r=><li key={r.label}>{r.label} — {r.note}</li>)}</ul></>}
      {!unknown.length && <p>No information is missing for the conditions checked here. The official authority or lender may ask for more.</p>}
      <div className="mt-2 flex flex-wrap gap-2"><a className={secondary} href="#profile">Update Business Profile</a>{unanswered.length > 0 && <a className={textLink} href={`#clarify/${scheme.id}`}>Answer clarification questions <Icon name="arrow" size={16}/></a>}</div>
    </Panel>
    {!assessment && <><Panel title="Documents and preparation">{loading ? 'Loading authoritative document records.' : details?.documents.map(document=><p key={document.id} className="mt-2"><strong className="text-navy">{document.name}</strong> — {document.requirement_status}: {document.description}</p>) ?? scheme.documents}</Panel><Panel title="Application process" sectionId="scheme-process"><ol className="space-y-3">{details?.application_steps.sort((a,b)=>a.order-b.order).map(step=><li className="flex items-start gap-3" key={step.id}><span className="grid size-7 shrink-0 place-items-center rounded-full bg-blue-50 font-semibold text-blue-800">{step.order}</span><div>{step.description}{step.url && <><br/><a className={textLink} target="_blank" rel="noreferrer" href={step.url}>Open official step <Icon name="external" size={14}/></a></>}</div></li>) ?? scheme.process.map((p,i)=><li className="flex items-start gap-3" key={p}><span className="grid size-7 shrink-0 place-items-center rounded-full bg-blue-50 font-semibold text-blue-800">{i+1}</span>{p}</li>)}</ol></Panel></>}
    {assessment && <Panel title="AI explanation and follow-up">
      <p>AI is optional and never changes the deterministic assessment.</p>
      <label className="mt-3 flex min-h-11 items-start gap-2 rounded-lg border border-line p-3">
        <input type="checkbox" className="mt-0.5 size-4 accent-brand" checked={freeTierConfirmed} onChange={event=>setFreeTierConfirmed(event.target.checked)} />
        <span>I understand that this is an optional Free-tier provider request. Use my assessment context only for the requested explanation.</span>
      </label>
      <button type="button" className={`${secondary} mt-3`} disabled={aiLoading} onClick={explain}>{aiLoading ? 'Loading explanation…' : 'Explain this assessment'}</button>
      {explanation && <div className="mt-4 rounded-lg bg-canvas p-4"><p className="font-semibold text-navy">{explanation.summary}</p><p className="mt-2">{explanation.text}</p>{explanation.fallback_reason && <p className="mt-2">Fallback: {explanation.fallback_reason}</p>}{explanation.source_references.length>0 && <ul className="mt-2 list-disc pl-5">{explanation.source_references.map(source=><li key={source.source_id}><a className={textLink} target="_blank" rel="noreferrer" href={source.official_url}>{source.title}</a></li>)}</ul>}</div>}
      <form className="mt-4 grid gap-2" onSubmit={event=>{event.preventDefault();void ask();}}>
        <label htmlFor="scheme-follow-up" className="font-semibold text-navy">Follow-up question</label>
        <input id="scheme-follow-up" className={input} value={followUpQuestion} maxLength={500} onChange={event=>setFollowUpQuestion(event.target.value)} placeholder="Ask about the selected scheme"/>
        <button type="submit" className={secondary} disabled={aiLoading}>{aiLoading ? 'Submitting…' : 'Ask about this scheme'}</button>
      </form>
      {followUp && <div className="mt-3 rounded-lg border border-line p-3"><p>{followUp.text}</p>{followUp.source_references.map(source=><a key={source.source_id} className={`${textLink} mr-3`} target="_blank" rel="noreferrer" href={source.official_url}>{source.title}</a>)}{followUp.fallback_reason && <p className="mt-2">Fallback: {followUp.fallback_reason}</p>}</div>}
      {aiError && <p className="mt-3 font-medium text-rose-800" role="alert">{aiError}</p>}
    </Panel>}
    {assessment && <Panel title="Assessment record">
      <p>Create a minimized, hash-signed export of the server-evaluated result. Replay remains fail-closed and uses the immutable release snapshot.</p>
      <button type="button" className={`${secondary} mt-3`} disabled={recordLoading} onClick={exportRecord}>{recordLoading ? 'Creating record…' : 'Download assessment record'}</button>
      {recordError && <p className="mt-3 font-medium text-rose-800" role="alert">{recordError}</p>}
    </Panel>}
    <Alert>{disclaimer}</Alert>
  </div><aside className="min-w-0 xl:sticky xl:top-5"><OfficialSources scheme={scheme} details={details} loading={loading} error={error}/></aside></div></>;
}
function Clarify({scheme, profile, update, notify}: {scheme: Scheme; profile: Profile; update:(key:FieldKey,value:string)=>void; notify:(message:string)=>void}) {
  const [fields] = useState(() => {
    const keys = assess(scheme,profile).rows.filter(needsClarification).map(r=>r.key);
    return clarificationFields.filter(f=>keys.includes(f.key));
  });
  const [index,setIndex] = useState(0);
  const current = fields[index];
  return <><Heading title="A few quick questions" description={`Add information to refine your preliminary assessment for ${scheme.name}.`}/>{current ? <form className={`${surface} max-w-2xl p-6`} onSubmit={e=>{e.preventDefault(); if(index+1<fields.length) setIndex(index+1);else {notify('Assessment updated with your answers.');go(`assessment/${scheme.id}`);}}}><p className="mb-3 text-sm font-semibold text-muted">Question {index+1} of {fields.length}</p><Progress percent={Math.round(100*(index+1)/fields.length)} label="Clarification progress"/><div className="my-6"><ProfileField key={current.key} definition={current} profile={profile} update={update}/><p className="mt-2 text-sm leading-6 text-muted">{assess(scheme,profile).rows.find(r=>r.key===current.key)?.note}</p></div><div className="flex flex-wrap justify-between gap-2"><button type="button" className={secondary} onClick={()=>index ? setIndex(index-1) : go(`assessment/${scheme.id}`)}>Back</button><button className={primary}>{index+1<fields.length ? 'Continue' : 'See assessment'}<Icon name="arrow" size={16}/></button></div></form> : <Panel title="Confirm remaining conditions with the authority"><p>There are no unanswered profile questions for this scheme. Some conditions can only be confirmed by the authority or lender.</p><a href={`#assessment/${scheme.id}`} className={textLink}>Return to assessment <Icon name="arrow" size={16}/></a></Panel>}</>;
}
const defaultFilters = {query:'', category:'all', sort:'recommended', status:'all', jurisdiction:'all'};
const filterControls = [
  {key:'category',label:'Support type',all:'All support types',options:Object.entries(supportTypes)},
  {key:'jurisdiction',label:'Government authority',all:'All authorities',options:['Central Government','Karnataka Government'].map(value=>[value,value])},
  {key:'status',label:'Eligibility status',all:'All statuses',options:Object.entries(statusLabels)},
] as const;
function Discovery({profile, saved, toggle, initialStatus}: {profile: Profile; saved: Record<string,string>; toggle: (id: string)=>void; initialStatus?: string}) {
  const initial = initialStatus && Object.hasOwn(statusLabels,initialStatus) ? initialStatus : 'all';
  const filterKey = `discovery-filters-${initial}`;
  const [filters,setFilters] = useState(()=>session(filterKey,{...defaultFilters,status:initial}));
  const [catalogSchemes,setCatalogSchemes] = useState<SchemeSummary[]>([]);
  const [discoveryResults,setDiscoveryResults] = useState<Array<{scheme_id:string;route_relevance:string;why_suggested:string[];what_is_unresolved:string[]}>>([]);
  const [discoveryLoading,setDiscoveryLoading] = useState(true);
  const [discoveryError,setDiscoveryError] = useState('');
  useEffect(()=>{
    persist(filterKey,filters);
    persist('last-discovery-status',initial);
  },[filterKey,filters,initial]);
  useEffect(()=>{
    let active=true;
    setDiscoveryLoading(true);
    setDiscoveryError('');
    const typedProfile=toTypedProfile(profile);
    Promise.all([
      api.schemes(),
      api.discover(typedProfile,supportNeedsForProfile(profile)),
    ]).then(([catalog,discovery])=>{
      if(!active)return;
      setCatalogSchemes(catalog.schemes);
      setDiscoveryResults(discovery.results);
      setDiscoveryLoading(false);
    }).catch((error: unknown)=>{
      if(!active)return;
      setCatalogSchemes([]);
      setDiscoveryResults([]);
      setDiscoveryLoading(false);
      setDiscoveryError(error instanceof SchemeNavigatorApiError ? error.message : 'The scheme catalogue could not be loaded.');
    });
    return ()=>{active=false;};
  },[profile]);
  const filterRef = useRef<HTMLDialogElement>(null);
  const [filterOpen,setFilterOpen] = useState(false);
  const set = (key: keyof typeof defaultFilters, value: string) => setFilters(f=>({...f,[key]:value}));
  const clear = () => setFilters(f=>({...defaultFilters,query:f.query,sort:f.sort}));
  const applied = filterControls.flatMap(f=>f.options.filter(([value])=>filters[f.key]===value).map(([,label])=>({label,key:f.key})));
  const canonicalByFrontendId: Record<string,string> = {
    mudra:'IN-CENTRAL-001',
    cgtmse:'IN-CENTRAL-002',
    zed:'IN-CENTRAL-003',
    micro:'KA-STATE-001',
    small:'KA-STATE-002',
  };
  const backendById=new Map(catalogSchemes.map(scheme=>[scheme.id,scheme]));
  const discoveryIndex=new Map(discoveryResults.map((result,index)=>[result.scheme_id,index]));
  const displaySchemes=schemes.map(scheme=>{
    const canonicalId=canonicalByFrontendId[scheme.id];
    const backend=backendById.get(canonicalId);
    return backend ? {
      ...scheme,
      name:backend.name,
      description:backend.summary,
      benefit:backend.benefit,
      official:backend.official_scheme_url,
    } : scheme;
  });
  const list = displaySchemes.filter(s => (filters.category==='all' || filters.category===s.category) && (filters.status==='all'||filters.status===assess(s,profile).status) && (filters.jurisdiction==='all'||filters.jurisdiction===s.jurisdiction) && filters.query.toLowerCase().trim().split(/\s+/).every(term=>`${s.name} ${s.authority} ${s.jurisdiction} ${supportTypes[s.category]} ${s.need} ${s.description} ${s.benefit} ${s.id}`.toLowerCase().includes(term))).sort((a,b)=>{
    if(filters.sort==='alphabetical') return a.name.localeCompare(b.name);
    const aIndex=discoveryIndex.get(canonicalByFrontendId[a.id]);
    const bIndex=discoveryIndex.get(canonicalByFrontendId[b.id]);
    if(aIndex!==undefined && bIndex!==undefined) return aIndex-bIndex;
    if(aIndex!==undefined)return -1;
    if(bIndex!==undefined)return 1;
    return discoveryPriority(b,profile,assess(b,profile).status)-discoveryPriority(a,profile,assess(a,profile).status);
  });
  const count = list.filter(s=>assess(s,profile).status==='match').length;
  const primaryResults = filters.sort==='recommended' ? list.filter(s=>isPrimaryDiscovery(s,profile,assess(s,profile).status)) : [];
  const comparison = list.filter(s=>!primaryResults.includes(s));
  const renderCards = (results: Scheme[]) => <div className="grid gap-4 lg:grid-cols-2">{results.map(s=><SchemeCard key={s.id} scheme={s} profile={profile} saved={Boolean(saved[s.id])} onSave={()=>toggle(s.id)}/>)}</div>;
  return <><Hero profile={profile}/><section aria-label="Scheme catalogue" className="mt-5">
    {discoveryLoading && <div className="mb-3" role="status"><Alert>Loading the authoritative scheme catalogue and discovery routes.</Alert></div>}
    {discoveryError && <div className="mb-3" role="alert"><Alert>{discoveryError} The displayed catalogue is unavailable until the API responds.</Alert></div>}
    <div className="flex flex-wrap items-center justify-between gap-2"><div><h2 className="text-[24px] font-bold tracking-[-0.035em] text-navy">Explore schemes</h2><p role="status" className="mt-0.5 text-sm text-muted"><span className="font-semibold text-ink">{list.length} {list.length === 1 ? 'scheme' : 'schemes'}</span><span aria-hidden="true"> · </span>{count} potential {count===1?'match':'matches'}</p></div><a href="#profile" className={`${secondary} text-navy`}><Icon name="briefcase" size={17}/> Edit business profile</a></div>
    <div className="mt-3 flex flex-wrap gap-2.5"><label className="relative min-w-0 basis-full md:flex-1"><span className="sr-only">Search schemes</span><span className="pointer-events-none absolute left-3 top-1/2 -translate-y-1/2 text-muted"><Icon name="search" size={18}/></span><input type="search" className={`${input} pl-10`} value={filters.query} onChange={e=>set('query',e.target.value)} placeholder="Search by scheme name, keyword or benefit"/></label><button className={`${secondary} ${applied.length ? 'border-blue-200 bg-blue-50 text-blue-800' : ''}`} aria-haspopup="dialog" aria-expanded={filterOpen} aria-controls="scheme-filters" onClick={()=>{filterRef.current?.showModal();setFilterOpen(true);}}><Icon name="filter" size={18}/> Filters{applied.length>0 && <span className="rounded-full bg-blue-100 px-2 text-xs text-blue-900">{applied.length} <span className="sr-only">active</span></span>}</button><label className="min-w-0 flex-1 md:flex-none"><span className="sr-only">Sort schemes</span><select className={`${input} font-medium`} value={filters.sort} onChange={e=>set('sort',e.target.value)}><option value="recommended">Sort: Relevance</option><option value="alphabetical">Sort: A–Z</option></select></label></div>
    <dialog ref={filterRef} id="scheme-filters" aria-labelledby="filter-title" onClose={()=>setFilterOpen(false)} className="fixed inset-x-0 top-auto bottom-0 m-0 max-h-[95dvh] w-full max-w-none overflow-y-auto rounded-t-2xl border border-line bg-white p-5 backdrop:bg-slate-900/45 sm:top-0 sm:left-auto sm:h-dvh sm:max-h-dvh sm:w-[390px] sm:rounded-none sm:p-6">
      <div className="flex items-start justify-between gap-3"><div><h2 id="filter-title" className="text-xl font-bold text-navy">Filter schemes</h2><p className="mt-1 text-sm leading-5 text-muted">Narrow the catalogue by what matters to your business.</p></div><button className={iconButton} type="button" onClick={()=>filterRef.current?.close()} aria-label="Close filters"><Icon name="x"/></button></div>
      <div className="mt-5 grid gap-4">{filterControls.map(f=><label key={f.key} className="grid gap-1.5 text-sm font-semibold text-navy">{f.label}<select className={`${input} font-normal`} value={filters[f.key]} onChange={e=>set(f.key,e.target.value)}><option value="all">{f.all}</option>{f.options.map(([key,label])=><option key={key} value={key}>{label}</option>)}</select></label>)}</div>
      <div className="mt-6 flex flex-wrap justify-between gap-2 border-t border-line pt-4"><button className={secondary} onClick={clear}>Clear filters</button><button className={primary} onClick={()=>filterRef.current?.close()}>Show {list.length} {list.length===1 ? 'scheme' : 'schemes'}</button></div>
    </dialog>
    {applied.length>0 && <div className="mt-3 flex flex-wrap gap-2" aria-label="Active filters">{applied.map(f=><button key={f.key} className="inline-flex min-h-11 items-center gap-2 rounded-full border border-blue-200 bg-blue-50 px-3 text-sm font-semibold text-blue-800 hover:bg-blue-100" onClick={()=>set(f.key,'all')} aria-label={`Remove filter: ${f.label}`}>{f.label}<Icon name="x" size={14}/></button>)}<button className={`${textLink} px-2`} onClick={clear}>Clear all filters</button></div>}
    <div className="my-3 flex items-start gap-2 text-sm leading-5 text-muted"><span className="mt-0.5 text-blue-700"><Icon name="info" size={16}/></span><p>Eligibility reflects your profile, not approval. Source verification tells you whether the scheme information has been checked.</p></div>
    {list.length ? filters.sort==='alphabetical' ? renderCards(list) : <>
      {primaryResults.length>0 && <section aria-label="Relevant to your stated needs"><h3 className="mb-2 text-base font-bold text-navy">Relevant to your stated needs</h3>{renderCards(primaryResults)}</section>}
      {comparison.length>0 && <section className={primaryResults.length ? 'mt-5' : undefined} aria-label="Other schemes for comparison"><h3 className="mb-2 text-base font-bold text-navy">Other schemes for comparison</h3>{renderCards(comparison)}</section>}
    </> : <Empty title="No schemes match these filters" text="Try a broader search or clear your filters to see the full catalogue." action={<button className={secondary} onClick={()=>setFilters(defaultFilters)}>Clear filters</button>}/>}
    <div className="mt-5"><Alert>{disclaimer}</Alert></div>
  </section></>;
}
function Dashboard({profile,saved}: {profile: Profile; saved: Record<string,string>}) {
  const ranked = [...schemes].sort((a,b)=>discoveryPriority(b,profile,assess(b,profile).status)-discoveryPriority(a,profile,assess(a,profile).status));
  const matches = ranked.filter(s=>assess(s,profile).status==='match');
  const more = ranked.filter(s=>assess(s,profile).status==='more');
  const {missing} = completion(profile);
  const summaries = [{label:'Potential matches',value:matches.length,path:'schemes/match',icon:'check'},{label:'Schemes needing more information',value:more.length,path:'schemes/more',icon:'clock'},{label:'Saved schemes',value:Object.keys(saved).length,path:'saved',icon:'bookmark'}];
  return <><Heading title="Welcome back" description={profile.name ? `Here’s what’s next for ${profile.name}.` : 'Set up your business profile to get more useful guidance.'}/><div className="grid gap-5">
    <Panel title="Business profile summary"><div className="flex flex-wrap items-start justify-between gap-3"><div><p className="text-base font-bold text-navy wrap-anywhere">{profile.name || 'Business name not provided'}</p><p>{[profile.size,profile.city,profile.state].filter(Boolean).join(' · ') || 'Business details not provided'}</p></div><a className={secondary} href="#profile">{missing.length ? 'Complete business profile' : 'View business profile'} <Icon name="arrow" size={16}/></a></div><ProfileProgress profile={profile}/>{missing.length > 0 && <p className="mt-2"><strong className="text-navy">Missing:</strong> {missing.slice(0,3).map(item=>item.label).join(', ')}{missing.length>3 ? ` and ${missing.length-3} more` : ''}.</p>}</Panel>
    <div className="grid gap-3 sm:grid-cols-3">{summaries.map(x=><a key={x.label} className={`${surface} flex items-start gap-3 p-4 hover:border-blue-300 sm:flex-col`} href={`#${x.path}`}><span className="grid size-9 shrink-0 place-items-center rounded-lg bg-blue-50 text-brand"><Icon name={x.icon}/></span><span className="flex flex-1 flex-col gap-1"><strong className="text-2xl leading-7 text-navy">{x.value}</strong><span className="text-sm font-semibold text-muted">{x.label}</span></span><span className="mt-2 text-blue-700 sm:sr-only"><Icon name="arrow" size={16}/></span></a>)}</div>
    <Panel title="Recommended next steps"><div className="grid divide-y divide-line">{missing.length>0 && <a className={textLink} href="#profile">Add missing information: {missing[0].label} <Icon name="arrow" size={17}/></a>}{matches[0] && <a className={textLink} href={`#scheme/${matches[0].id}`}>Review a potential match: {matches[0].name} <Icon name="arrow" size={17}/></a>}{more[0] && <a className={textLink} href={`#assessment/${more[0].id}`}>See what needs confirming for {more[0].name} <Icon name="arrow" size={17}/></a>}<a className={textLink} href="#help">Learn how to use official application links <Icon name="arrow" size={17}/></a></div></Panel>
  </div></>;
}
function Help() {
  return <><Heading title="Help & Guidance" description="Find straightforward answers about scheme discovery, eligibility and official applications."/><div className="grid gap-5"><Alert>Scheme Navigator is an independent guidance tool. It isn’t a government website, lender, or application service.</Alert><Panel title="How scheme discovery works"><p>Add your business details, browse the catalogue, and check the conditions behind each status. The assessment uses structured rules, not AI-generated eligibility decisions. When a condition can’t be determined, it remains unknown.</p></Panel><Panel title="Frequently asked questions">{faqList()}</Panel><Panel title="Support and official contacts"><p>For application or eligibility questions, use the authority link on the scheme page. This preview doesn’t collect support messages or submit applications.</p><a className={textLink} href="#schemes">Find an official scheme link <Icon name="arrow" size={17}/></a></Panel></div></>;
}
const how = ['Tell us about your business','Discover relevant schemes','Understand your eligibility','Explore your next steps'];
const legal: Record<string,[string,string]> = {
  privacy: ['Privacy','This prototype stores profile answers and saved schemes in the current browser session. It does not create accounts, transmit form answers, or collect documents.'],
  terms: ['Terms','Use Scheme Navigator as a starting point for research. Follow the official authority’s current guidance and application instructions.'],
  disclaimer: ['Disclaimer',disclaimer],
};
function PublicPage({route, start, profile, saved, onSave}: {route:string; start:()=>void; profile:Profile; saved:boolean; onSave:()=>void}) {
  const auth = ['signin','signup','reset'].includes(route);
  const [message,setMessage] = useState('');
  return <div className="min-h-screen"><header className="border-b border-line bg-white"><nav aria-label="Public navigation" className="mx-auto flex max-w-7xl flex-wrap items-center justify-between gap-x-5 px-4 py-3 sm:px-8"><Logo/><div className="flex flex-wrap items-center gap-x-4 sm:gap-x-6"><a href="#home" className={textLink}>Home</a><a href="#how" className={textLink}>How It Works</a><a href="#about" className={textLink}>About</a><a href="#signin" className={textLink}>Sign In</a><button onClick={start} className={primary}>Get Started</button></div></nav></header>
  <main id="main-content" className="mx-auto grid max-w-7xl gap-7 px-4 py-7 sm:px-8 sm:py-10">
  {auth ? <section className={`${surface} mx-auto w-full max-w-md p-6 sm:p-8`}><Heading title={route==='signup'?'Create an account':route==='reset'?'Reset your password':'Sign in'} description="Account screens are a preview. No credentials are sent or stored."/><form className="grid gap-4" onSubmit={e=>{e.preventDefault();setMessage('Account services are not connected in this preview. You can continue to the workspace without signing in.');}}><label className="space-y-1 text-sm font-semibold">Email address<input className={input} required type="email" autoComplete="email" placeholder="you@business.in"/></label>{route!=='reset' && <label className="space-y-1 text-sm font-semibold">Password<input className={input} required type="password" autoComplete={route==='signin'?'current-password':'new-password'}/></label>}<button className={primary}>Continue</button></form>{route!=='reset' && <button className={`${secondary} mt-3 w-full`} onClick={()=>setMessage('Google sign-in is not connected in this preview.')}><span className="font-bold text-brand" aria-hidden="true">G</span> Continue with Google</button>}{message && <div className="mt-4" role="status"><Alert>{message}</Alert></div>}<div className="mt-3 flex flex-wrap justify-between gap-x-3">{route==='signin'? <><a className={textLink} href="#reset">Forgot password?</a><a className={textLink} href="#signup">Create account</a></> : <a className={textLink} href="#signin">Back to sign in</a>}<a className={textLink} href="#schemes">Open preview <Icon name="arrow" size={16}/></a></div></section> : legal[route] ? <Panel title={legal[route][0]}>{legal[route][1]}</Panel> : <>
    {route==='home' && <><Hero landing/><div className="grid items-center gap-5 lg:grid-cols-2"><div><p className="text-sm font-bold tracking-wider text-blue-700 uppercase">A look inside</p><h2 className="mt-3 text-3xl font-bold tracking-tight text-navy">From confusing rules to clearer next steps</h2><p className="mt-3 max-w-md text-sm leading-6 text-muted">See how a sample business can compare support options, understand what’s still unknown, and find the official route to apply.</p></div><SchemeCard scheme={schemes[0]} profile={profile} saved={saved} onSave={onSave}/></div><div className="grid gap-4 sm:grid-cols-3">{[['search','Discover relevant schemes','Find selected Central Government and Karnataka programmes in one place.'],['shield','Understand eligibility','See which conditions match your answers and which still need checking.'],['arrow','Get clear next steps','Learn what to check before applying through an official channel.']].map(([icon,title,copy])=><Panel key={title} title={title}><span className="mb-2 block text-brand"><Icon name={icon}/></span>{copy}</Panel>)}</div></>}
    {route==='how' && <Heading title="How It Works" description="Four steps from business profile to official guidance."/>}
    {route!=='about' && <Panel title="Your next steps, in four simple actions"><ol className="grid gap-5 sm:grid-cols-2 lg:grid-cols-4">{how.map((s,i)=><li key={s} className="flex items-center gap-3 font-semibold text-navy"><span className="grid size-8 shrink-0 place-items-center rounded-full bg-blue-50 text-blue-800">{i+1}</span>{s}</li>)}</ol></Panel>}
    <Panel title="Trust and transparency"><p>Scheme information is based on published official sources. This independent preview shows selected programmes, not a complete or live government catalogue. Check the current rules and application process through the authority links.</p></Panel><Panel title="Frequently asked questions">{faqList()}</Panel></>}</main>
    <footer className="border-t border-line bg-white"><div className="mx-auto flex max-w-7xl flex-wrap items-center justify-between gap-3 px-4 py-4 sm:px-8"><Logo/><div className="flex flex-wrap gap-x-5">{['About','Help','Privacy','Terms','Disclaimer'].map(x=><a key={x} href={`#${x.toLowerCase()}`} className={textLink}>{x}</a>)}</div></div></footer></div>;
}
function DesignGuide() {
  return <><Heading title="Product & Design Guide" description="Handoff notes and reusable patterns for the Scheme Navigator prototype."/><div className="grid gap-4 lg:grid-cols-2"><Panel title="Cover & product overview">Independent guidance for Indian micro and small businesses. The sample workspace opens in discovery; the public site is available from the brand link.</Panel><Panel title="Foundations"><div className="mb-3 flex flex-wrap gap-3">{['#142B4A','#2563EB','#EFF6FF','#0F766E','#F7F9FC','#E2E8F0','#172033'].map(c=><div key={c} className="text-center"><div className="mx-auto mb-1 size-8 rounded-md border border-line" style={{background:c}}/>{c}</div>)}</div>Inter typography; 4px spacing increments; 12px card radius; outline icons; white surfaces and subtle borders.</Panel><Panel title="Design system"><div className="flex flex-wrap items-center gap-2"><a href="#schemes" className={primary}>Primary action</a><a href="#profile" className={secondary}>Secondary action</a><button className={primary} disabled>Disabled action</button></div><div className="my-3 flex flex-wrap gap-2">{(Object.keys(statusLabels) as Status[]).map(s=><StatusBadge key={s} status={s}/>)}</div><Progress percent={70} label="Example progress"/><p className="mt-3">Live component examples: <a className={textLink} href="#onboarding/1">Forms</a> · <a className={textLink} href="#assessment/zed">Assessment table</a> · <a className={textLink} href="#help">Accordions</a>.</p></Panel><Panel title="Information architecture & flows"><p>Home → Get Started → Business onboarding → Profile review → Discovery → Scheme details → Assessment → Clarifications → Updated assessment.</p><p className="mt-2">Workspace: Dashboard, Find Schemes, My Business Profile, Saved Schemes, Help & Guidance, and Settings.</p></Panel><Panel title="Responsive layouts">Desktop uses a fixed-width navigation column and two-column discovery grid. At narrow widths, navigation opens as a drawer, cards stack, and eligibility rows show labeled content instead of a wide table.</Panel><Panel title="Implementation scope">No authentication, document uploads, submitted applications or live source monitoring. Sessions use browser session storage. Programme conditions and source freshness must be verified before production launch.</Panel></div></>;
}
const go = (value: string) => { window.location.hash = value; };
function session<T,>(key: string, fallback: T): T {
  try {const value = sessionStorage.getItem(`navigator-${key}`); return value ? JSON.parse(value) as T : fallback;} catch {return fallback;}
}
function persist(key: string, value: unknown) {
  try {sessionStorage.setItem(`navigator-${key}`,JSON.stringify(value));} catch { /* State remains available in memory. */ }
}
const pmmyPath = '/schemes/pmmy';
const schemeHref = (id: string) => id==='mudra' ? pmmyPath : `#scheme/${id}`;
function discoveryHref() {
  const status = session('last-discovery-status','all');
  return Object.hasOwn(statusLabels,status) ? `/#schemes/${status}` : '/#schemes';
}
function followRoute(event: MouseEvent<HTMLAnchorElement>) {
  if (event.defaultPrevented || event.button!==0 || event.metaKey || event.ctrlKey || event.shiftKey || event.altKey) return;
  event.preventDefault();
  window.history.pushState(null,'',event.currentTarget.href);
  window.dispatchEvent(new Event('popstate'));
}
function getRoute() {
  const hashRoute = window.location.hash.slice(1);
  if (hashRoute) return hashRoute;
  const pathname = window.location.pathname.replace(/\/$/,'') || '/';
  if (pathname === pmmyPath) return 'scheme/mudra';
  return pathname === '/' ? 'home' : 'schemes';
}
function ScenarioPicker({value,onChange,sample}: {value:string;onChange:(id:string)=>void;sample:boolean}) {
  return <section className={`${surface} mb-4 flex flex-wrap items-center justify-between gap-3 p-4`} aria-label="Discovery profile">
    <div className="min-w-0"><p className="font-semibold text-navy">Discovery profile</p><p className="mt-1 text-sm leading-5 text-muted">{value ? 'Fictional demonstration scenario. Edits do not change your saved business profile.' : 'Choose a fictional scenario to explore how the results change.'}</p></div>
    <label className="w-full min-w-0 sm:w-auto sm:max-w-full"><span className="sr-only">Choose a discovery profile</span>
      <select className={`${input} w-full sm:max-w-[330px]`} value={value} onChange={event=>onChange(event.target.value)}>
        <option value="">{sample ? 'Fictional sample · Sharma Textiles' : 'My saved business profile'}</option>
        <optgroup label="Fictional demonstration scenarios">{demoScenarios.map(demo=><option key={demo.id} value={demo.id}>{demo.label}</option>)}</optgroup>
      </select>
    </label>
  </section>;
}
export default function App() {
  const [path,setPath] = useState(getRoute);
  const [ownProfile,setOwnProfile] = useState<Profile>(()=>{
    const stored = session('profile',sampleProfile);
    return {...blankProfile,...stored,needs:needs.filter(need=>stored.needs.includes(need))};
  });
  const [demoId,setDemoId] = useState(()=>session('active-demo',''));
  const [demoProfiles,setDemoProfiles] = useState<Record<string,Profile>>(()=>Object.fromEntries(
    Object.entries(session<Record<string,Profile>>('demo-profiles',{})).map(([id,profile])=>[id,{...blankProfile,...profile}]),
  ));
  const demo = demoScenarios.find(scenario=>scenario.id===demoId);
  const profile = demo ? demoProfiles[demo.id] ?? demo.profile : ownProfile;
  const setProfile = (next: Profile | ((current:Profile)=>Profile)) => {
    if (!demo) return setOwnProfile(next);
    setDemoProfiles(current=>({...current,[demo.id]:typeof next==='function' ? next(current[demo.id] ?? demo.profile) : next}));
  };
  const [saved,setSaved] = useState<Record<string,string>>(()=>session('saved',{}));
  const [sample,setSample] = useState(()=>session('sample',true));
  const [toast,setToast] = useState('');
  const [drawer,setDrawer] = useState(false);
  const [reset,setReset] = useState<'new'|'sample'|null>(null);
  const [apiStatus,setApiStatus] = useState<'loading'|'ready'|'error'>('loading');
  const [apiError,setApiError] = useState('');
  const menuRef = useRef<HTMLDialogElement>(null);
  const resetRef = useRef<HTMLDialogElement>(null);
  const mainRef = useRef<HTMLElement>(null);
  useEffect(()=>{
    const handler=()=>{
      const next=getRoute();
      if(next==='scheme/mudra' && window.location.pathname!==pmmyPath) window.history.replaceState(null,'',pmmyPath);
      else if(next!=='scheme/mudra' && window.location.pathname===pmmyPath) window.history.replaceState(null,'',`/#${next}`);
      setPath(next);
      setDrawer(false);
    };
    handler();
    window.addEventListener('hashchange',handler);
    window.addEventListener('popstate',handler);
    return ()=>{window.removeEventListener('hashchange',handler);window.removeEventListener('popstate',handler);};
  },[]);
  useEffect(()=>{window.scrollTo(0,0);mainRef.current?.focus({preventScroll:true});},[path]);
  useEffect(()=>{persist('profile',ownProfile);persist('saved',saved);persist('sample',sample);},[ownProfile,saved,sample]);
  useEffect(()=>{persist('active-demo',demoId);persist('demo-profiles',demoProfiles);},[demoId,demoProfiles]);
  useEffect(()=>{
    let active=true;
    setApiStatus('loading');
    setApiError('');
    const typedProfile=toTypedProfile(profile);
    Promise.all(schemes.map(scheme=>api.assess(canonicalSchemeId(scheme.id),typedProfile)))
      .then((results: AssessmentResult[])=>{
        if(!active)return;
        setAssessmentCache(results);
        setApiStatus('ready');
      })
      .catch((error: unknown)=>{
        if(!active)return;
        setAssessmentCache([]);
        setApiStatus('error');
        setApiError(error instanceof SchemeNavigatorApiError ? error.message : 'The Scheme Navigator API is unavailable.');
      });
    return ()=>{active=false;};
  },[profile]);
  useEffect(()=>{if(!toast)return;const timer=window.setTimeout(()=>setToast(''),3200);return ()=>window.clearTimeout(timer);},[toast]);
  useEffect(()=>{const el=menuRef.current;if(drawer && !el?.open)el?.showModal();else if(!drawer && el?.open)el.close();},[drawer]);
  useEffect(()=>{const el=resetRef.current;if(reset && !el?.open)el?.showModal();else if(!reset && el?.open)el.close();},[reset]);
  const update = (key:FieldKey,value:string)=>setProfile(p=>changeProfile(p,key,value));
  const saveProfile = (next:Profile) => {setProfile(next);if(!demo)setSample(false);setToast(demo ? 'Fictional scenario changes saved in this browser session.' : 'Profile changes saved in this browser session.');};
  const start = () => {setDemoId('');if(sample){setOwnProfile({...blankProfile});setSample(false);}go('onboarding/1');};
  const resetWorkspace = () => {
    const useSample=reset==='sample';
    setOwnProfile({...useSample ? sampleProfile : blankProfile});
    setDemoId('');setDemoProfiles({});setSample(useSample);setSaved({});setReset(null);
    go(useSample?'schemes':'onboarding/1');
    setToast(useSample?'Sample workspace restored.':'Ready to start your new profile.');
  };
  const toggle = (id:string) => {const next={...saved}; if(next[id]){delete next[id];setToast('Scheme removed from your saved list.');}else{next[id]=new Date().toISOString();setToast('Scheme saved. Find it under Saved Schemes.');}setSaved(next);};
  const [route,param] = path.split('/');
  const publicRoute = ['home','how','about','signin','signup','reset','terms','privacy','disclaimer'].includes(route);
  if(publicRoute)return <PublicPage key={route} route={route} start={start} profile={sampleProfile} saved={Boolean(saved.mudra)} onSave={()=>toggle('mudra')}/>;
  const active = ['scheme','assessment','clarify','schemes'].includes(route) ? 'schemes' : ['onboarding','review','profile'].includes(route) ? 'profile' : route==='design' ? 'settings' : route;
  const title=nav.find(n=>n.path===active)?.label ?? 'Workspace';
  const scheme=schemes.find(s=>s.id===param);
  const isPmmyPage = route==='scheme' && param==='mudra';
  const {missing: missingProfileItems}=completion(profile);
  const initials = (profile.name || 'Business Profile').trim().split(/\s+/).slice(0,2).map(x=>x[0]).join('').toUpperCase();
  const navItems = (items: typeof nav) => items.map(n=><a key={n.path} href={`#${n.path}`} onClick={()=>setDrawer(false)} aria-current={active===n.path ? 'page' : undefined} className={`flex min-h-11 items-center gap-3 rounded-lg px-3 text-sm ${active===n.path ? 'bg-[#eaf2ff] font-semibold text-blue-800' : 'font-medium text-muted hover:bg-slate-100 hover:text-navy'}`}><Icon name={n.icon} size={18}/><span className="flex-1">{n.label}</span>{n.path==='saved' && Object.keys(saved).length>0 && <span className="rounded-full bg-blue-100 px-2 py-0.5 text-xs text-blue-900">{Object.keys(saved).length}</span>}</a>);
  const sidebar = <><div className="flex h-[69px] shrink-0 items-center border-b border-line px-5"><Logo/></div><nav aria-label="Workspace navigation" className="space-y-1 px-3 pt-6"><p className="mb-2 px-3 text-xs font-bold tracking-[0.12em] text-muted uppercase">Workspace</p>{navItems(nav.slice(0,4))}<p className="mb-2 mt-7 px-3 text-xs font-bold tracking-[0.12em] text-muted uppercase">Support</p>{navItems(nav.slice(4))}</nav><div className="mt-auto p-4 pt-10"><div className="rounded-xl border border-line bg-canvas p-3.5"><div className="flex items-center gap-2 text-sm font-bold text-navy"><span className="text-brand"><Icon name="briefcase" size={16}/></span>Business profile</div><ProfileProgress profile={profile} compact/><a className={`${textLink} mt-1`} href="#profile" onClick={()=>setDrawer(false)}>{missingProfileItems.length ? 'Complete profile' : 'View profile'} <Icon name="arrow" size={15}/></a></div><p className="mt-4 text-center text-xs font-medium text-muted">Independent guidance platform</p></div></>;
  return <div className="min-h-screen"><a href="#main-content" onClick={e=>{e.preventDefault();mainRef.current?.focus();}} className="sr-only z-50 focus:not-sr-only focus:absolute focus:left-3 focus:top-3 focus:rounded-md focus:bg-white focus:p-3">Skip to main content</a>
  <aside className="fixed inset-y-0 left-0 z-20 hidden w-[244px] flex-col overflow-y-auto border-r border-line bg-white md:flex">{sidebar}</aside>
  <dialog ref={menuRef} aria-label="Workspace menu" className="fixed inset-y-0 left-0 right-auto m-0 h-dvh max-h-dvh w-[min(290px,90vw)] max-w-none bg-white backdrop:bg-slate-900/45" onClose={()=>setDrawer(false)}><div className="flex min-h-full flex-col">{sidebar}</div><button type="button" autoFocus aria-label="Close navigation" className={`${iconButton} absolute right-2 top-3`} onClick={()=>setDrawer(false)}><Icon name="x"/></button></dialog>
  <div className="md:pl-[244px]"><header className="flex min-h-[69px] items-center justify-between gap-3 border-b border-line bg-white px-3 sm:px-7 lg:px-8"><div className="flex min-w-0 items-center gap-2 sm:gap-3"><button aria-label="Open navigation" aria-haspopup="dialog" aria-expanded={drawer} className={`${iconButton} md:hidden`} onClick={()=>setDrawer(true)}><Icon name="menu"/></button>{isPmmyPage ? <nav aria-label="Breadcrumb" className="hidden min-w-0 flex-wrap items-center gap-x-2 text-sm text-muted lg:flex"><span>Workspace</span><Icon name="chevron" size={14}/><a className={textLink} href={discoveryHref()} onClick={followRoute}>Find Schemes</a><Icon name="chevron" size={14}/><span aria-current="page" className="font-semibold text-navy">Pradhan Mantri MUDRA Yojana</span></nav> : <><span className="hidden text-sm text-muted sm:inline">Workspace</span><span className="hidden text-muted sm:inline"><Icon name="chevron" size={14}/></span><span className="text-sm font-semibold text-navy">{title}</span></>}{isPmmyPage && <span className="text-sm font-semibold text-navy lg:hidden">Scheme details</span>}</div><div className="flex shrink-0 items-center gap-2 sm:gap-3"><a className={iconButton} aria-label="Help and guidance" href="#help"><Icon name="help" size={19}/></a><span className="h-7 w-px bg-line" aria-hidden="true"/><a href="#profile" aria-label="Open business profile" className="flex min-h-11 items-center gap-2 rounded-lg px-1 hover:bg-slate-50"><span className="grid size-9 shrink-0 place-items-center rounded-full bg-[#e5efff] text-xs font-bold text-blue-800">{initials}</span><span className="hidden max-w-40 truncate text-sm font-semibold text-navy lg:block">{profile.name || 'Business profile'}</span><span className="hidden text-muted lg:block"><Icon name="down" size={14}/></span></a></div></header>
  <main ref={mainRef} id="main-content" tabIndex={-1} className="mx-auto max-w-[1400px] px-4 py-5 focus:outline-none sm:px-7 sm:py-7 lg:px-8">
  {['schemes','profile','review'].includes(route) ? <ScenarioPicker value={demo?.id ?? ''} sample={sample} onChange={setDemoId}/>
    : demo && ['scheme','assessment','clarify','dashboard','saved','onboarding'].includes(route) && <div className="mb-4"><Alert>Fictional demonstration scenario: {demo.label}. <a className={textLink} href="#schemes">Change discovery profile</a></Alert></div>}
  {apiStatus==='loading' && <div className="mb-4" role="status"><Alert>Loading preliminary assessments from the Scheme Navigator API.</Alert></div>}
  {apiStatus==='error' && <div className="mb-4" role="alert"><Alert>{apiError} Eligibility results shown here will remain unavailable until the API responds.</Alert></div>}
  {route==='schemes' ? <Discovery key={path} profile={profile} saved={saved} toggle={toggle} initialStatus={param}/> : route==='dashboard' ? <Dashboard profile={profile} saved={saved}/> : route==='profile'||route==='review' ? <ProfileReview profile={profile} review={route==='review'} save={saveProfile}/> : route==='onboarding' ? <Wizard profile={profile} update={update} setNeeds={v=>setProfile(p=>({...p,needs:v}))} step={Math.min(6,Math.max(1,Number(param)||1))-1} notify={setToast}/> : route==='saved' ? <><Heading title="Saved Schemes" description="Keep useful schemes together and revisit their current preliminary assessment."/><div className="grid gap-4 lg:grid-cols-2">{schemes.filter(s=>saved[s.id]).map(s=><SchemeCard key={s.id} scheme={s} profile={profile} saved onSave={()=>toggle(s.id)} savedView savedDate={saved[s.id]}/>)}</div>{!Object.keys(saved).length && <Empty title="No saved schemes yet" text="Use the bookmark on any scheme to keep it here for later." action={<a className={primary} href="#schemes">Find schemes <Icon name="arrow" size={16}/></a>}/>}</> : (route==='scheme'||route==='assessment') && scheme ? <Details scheme={scheme} profile={profile} saved={Boolean(saved[scheme.id])} save={()=>toggle(scheme.id)} assessment={route==='assessment'}/> : route==='clarify' && scheme ? <Clarify key={scheme.id} scheme={scheme} profile={profile} update={update} notify={setToast}/> : route==='help' ? <Help/> : route==='design' ? <DesignGuide/> : route==='settings' ? <><Heading title="Settings" description="Manage your prototype workspace and explore the design guide."/><div className="grid gap-4"><Panel title="Browser session"><p>Profile answers and saved schemes stay in this browser session. This workspace is not linked to an account.</p><div className="mt-4 flex flex-wrap gap-2"><button className={secondary} onClick={()=>setReset('new')}>Start a new profile</button><button className={secondary} onClick={()=>setReset('sample')}>Restore sample workspace</button></div></Panel><Panel title="About this preview"><div className="flex flex-wrap items-center gap-x-5"><a className={textLink} href="#home">Public site <Icon name="arrow" size={15}/></a><a className={textLink} href="#design">Product & Design Guide <Icon name="arrow" size={15}/></a><a className={textLink} href="#privacy">Privacy</a></div></Panel></div></> : <Empty title="This page isn’t available" text="Return to the catalogue to continue exploring." action={<a className={primary} href="#schemes">Find schemes</a>}/>}
  </main></div>
  <dialog ref={resetRef} aria-labelledby="reset-title" className="fixed inset-0 m-auto w-[min(430px,calc(100%-2rem))] rounded-xl border border-line p-6 backdrop:bg-slate-900/45" onClose={()=>setReset(null)}><h2 id="reset-title" className="text-xl font-bold text-navy">{reset==='sample'?'Restore sample workspace?':'Start a new business profile?'}</h2><p className="mt-2 text-sm leading-6 text-muted">This replaces your saved profile and clears scenario edits and saved schemes from this browser session.</p><div className="mt-5 flex flex-wrap justify-end gap-2"><button className={secondary} autoFocus onClick={()=>setReset(null)}>Cancel</button><button className={primary} onClick={resetWorkspace}>Confirm</button></div></dialog>
  {toast && <div role="status" className="fixed bottom-4 right-4 z-30 flex max-w-[calc(100%-2rem)] items-center gap-2 rounded-xl bg-navy px-4 py-3 text-sm font-semibold text-white shadow-lg"><Icon name="check" size={18}/>{toast}</div>}
  </div>;
}
