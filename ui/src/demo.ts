import type { LabAgent, LabMessage, LabSnapshot } from './types';

export function createIdleSnapshot(): LabSnapshot {
  const agents: LabAgent[] = [
    {
      id: 'pi',
      name: 'Principal Investigator',
      short: 'Principal Investigator',
      accent: '#38BDF8',
      wing: 'Central Hub',
      skills: ['uk-grant-and-impact'],
      specialty: 'Lab Coordinator & Synthesis (illingani.co.uk)',
      status: 'idle',
      activity: 'Ready to coordinate',
      role: 'Principal Investigator',
      model_tier: 'full',
      current_task: '',
      last_ts: 0,
      message_count: 0,
      tools_used: [],
    },
    {
      id: 'peer-reviewer',
      name: 'Peer Reviewer #2',
      short: 'Peer Reviewer #2',
      accent: '#F43F5E',
      wing: 'Publishing & Governance Wing',
      skills: ['peer-review-and-rebuttal'],
      specialty: 'Reviewer #2 critique, bias audits & rebuttal tables',
      status: 'idle',
      activity: 'At station',
      role: 'Peer Reviewer #2',
      model_tier: '',
      current_task: '',
      last_ts: 0,
      message_count: 0,
      tools_used: [],
    },
    {
      id: 'academic-editor',
      name: 'Academic Editor',
      short: 'Academic Editor',
      accent: '#3B82F6',
      wing: 'Publishing & Governance Wing',
      skills: ['word-manuscript-prep', 'lab-reference-library', 'uk-grant-and-impact'],
      specialty: 'Prose polish, Word .docx & Vancouver refs',
      status: 'idle',
      activity: 'At station',
      role: 'Academic Editor',
      model_tier: '',
      current_task: '',
      last_ts: 0,
      message_count: 0,
      tools_used: [],
    },
    {
      id: 'lab-administrator',
      name: 'Lab Administrator',
      short: 'Lab Administrator',
      accent: '#F59E0B',
      wing: 'Publishing & Governance Wing',
      skills: ['lab-reference-library', 'research-workspace-icm', 'uk-grant-and-impact', 'ppie-pirit-protocol'],
      specialty: 'Timelines, ethics, GDPR, reference library & packs',
      status: 'idle',
      activity: 'At station',
      role: 'Lab Administrator',
      model_tier: '',
      current_task: '',
      last_ts: 0,
      message_count: 0,
      tools_used: [],
    },
    {
      id: 'qualitative-researcher',
      name: 'Qualitative Researcher',
      short: 'Qualitative Researcher',
      accent: '#A78BFA',
      wing: 'Community & Triangulation Wing',
      skills: ['qualitative-analysis-sop'],
      specialty: 'Thematic & framework analysis, COREQ/SRQR',
      status: 'idle',
      activity: 'At station',
      role: 'Qualitative Researcher',
      model_tier: '',
      current_task: '',
      last_ts: 0,
      message_count: 0,
      tools_used: [],
    },
    {
      id: 'scientific-figure-designer',
      name: 'Scientific Figure Designer',
      short: 'Scientific Figure Designer',
      accent: '#FB923C',
      wing: 'Visualisation Hub',
      skills: ['scientific-figure-generator'],
      specialty: 'Publication plots, PRISMA/DAGs & joint displays',
      status: 'idle',
      activity: 'At station',
      role: 'Scientific Figure Designer',
      model_tier: '',
      current_task: '',
      last_ts: 0,
      message_count: 0,
      tools_used: [],
    },
    {
      id: 'ppie-officer',
      name: 'PPIE Officer',
      short: 'PPIE Officer',
      accent: '#EC4899',
      wing: 'Community & Triangulation Wing',
      skills: ['ppie-pirit-protocol', 'uk-grant-and-impact'],
      specialty: 'Patient & public involvement, real-world impact & GRIPP2',
      status: 'idle',
      activity: 'At station',
      role: 'PPIE Officer',
      model_tier: '',
      current_task: '',
      last_ts: 0,
      message_count: 0,
      tools_used: [],
    },
    {
      id: 'public-health-reviewer',
      name: 'Public Health & Systematic Reviewer',
      short: 'Public Health & Systematic Reviewer',
      accent: '#14B8A6',
      wing: 'Empirical & Policy Wing',
      skills: ['systematic-review-protocol', 'lab-reference-library', 'uk-grant-and-impact'],
      specialty: 'Epidemiology, inequalities, PRISMA 2020, RoB & GRADE',
      status: 'idle',
      activity: 'At station',
      role: 'Public Health & Systematic Reviewer',
      model_tier: '',
      current_task: '',
      last_ts: 0,
      message_count: 0,
      tools_used: [],
    },
    {
      id: 'economist',
      name: 'Economist',
      short: 'Economist',
      accent: '#FBBF24',
      wing: 'Empirical & Policy Wing',
      skills: ['policy-impact-evaluation', 'uk-grant-and-impact'],
      specialty: 'DiD, PSM, IV/RDD & HM Treasury Green Book CBA',
      status: 'idle',
      activity: 'At station',
      role: 'Economist',
      model_tier: '',
      current_task: '',
      last_ts: 0,
      message_count: 0,
      tools_used: [],
    },
    {
      id: 'quantitative-statistician',
      name: 'Quantitative & Statistician',
      short: 'Quantitative & Statistician',
      accent: '#10B981',
      wing: 'Empirical & Policy Wing',
      skills: ['quant-stats-pipeline'],
      specialty: 'Data pipelines, Table 1, SAPs, DAGs, models & MICE',
      status: 'idle',
      activity: 'At station',
      role: 'Quantitative & Statistician',
      model_tier: '',
      current_task: '',
      last_ts: 0,
      message_count: 0,
      tools_used: [],
    },
    {
      id: 'mixed-methods-researcher',
      name: 'Mixed Methods Researcher',
      short: 'Mixed Methods Researcher',
      accent: '#06B6D4',
      floor: 1,
      department: 'research',
      wing: 'Community & Triangulation Wing',
      skills: ['mixed-methods-triangulation'],
      specialty: 'Quant + qual triangulation, joint displays & GRAMMS',
      status: 'idle',
      activity: 'At station',
      role: 'Mixed Methods Researcher',
      model_tier: '',
      current_task: '',
      last_ts: 0,
      message_count: 0,
      tools_used: [],
    },
    {
      id: 'comms-manager',
      name: 'Comms Manager',
      short: 'Comms Manager',
      accent: '#F97316',
      floor: 2,
      department: 'comms',
      wing: 'Comms Studio Hub',
      skills: ['comms-brand-studio'],
      specialty: 'Campaign strategy, Brand Kits, carousels & branded posts',
      status: 'idle',
      activity: 'At studio desk',
      role: 'Comms Manager',
      model_tier: '',
      current_task: '',
      last_ts: 0,
      message_count: 0,
      tools_used: [],
    },
    {
      id: 'web-newsletter-designer',
      name: 'Web & Newsletter Designer',
      short: 'Web & Newsletter',
      accent: '#38BDF8',
      floor: 2,
      department: 'comms',
      wing: 'Digital & Web Desk',
      skills: ['html-newsletter-and-web', 'comms-brand-studio'],
      specialty: 'Brevo inline-CSS newsletters, web apps & dark-mode previews',
      status: 'idle',
      activity: 'At studio desk',
      role: 'Web & Newsletter Designer',
      model_tier: '',
      current_task: '',
      last_ts: 0,
      message_count: 0,
      tools_used: [],
    },
    {
      id: 'video-reels-producer',
      name: 'Video & Reels Producer',
      short: 'Video & Reels',
      accent: '#E879F9',
      floor: 2,
      department: 'comms',
      wing: 'Production Set',
      skills: ['video-reels-pipeline', 'comms-brand-studio'],
      specialty: 'Hooks/scripts, 4-stage reel-machine edits, Remotion & FFmpeg',
      status: 'idle',
      activity: 'On production set',
      role: 'Video & Reels Producer',
      model_tier: '',
      current_task: '',
      last_ts: 0,
      message_count: 0,
      tools_used: [],
    },
    {
      id: 'fact-language-checker',
      name: 'Fact & Language Checker',
      short: 'Fact & Language',
      accent: '#22C55E',
      floor: 2,
      department: 'comms',
      wing: 'Editorial QA Desk',
      skills: ['comms-fact-language-audit', 'lab-reference-library'],
      specialty: 'T1-T4 claim verification, Words Matter audit & safeguarding QA',
      status: 'idle',
      activity: 'At QA desk',
      role: 'Fact & Language Checker',
      model_tier: '',
      current_task: '',
      last_ts: 0,
      message_count: 0,
      tools_used: [],
    },
  ];

  return {
    server_time: Date.now() / 1000,
    active_session_id: '',
    session_title: 'Brummie Researcher Lab',
    active_focus: 'Waiting for subagent activity — or click Demo / Replay to preview',
    sessions: [],
    stats: {
      active_specialists: 0,
      floor1_active: 0,
      floor2_active: 0,
      completed_specialists: 0,
      total_specialists: 14,
      total_messages: 0,
    },
    agents,
    messages: [],
    brands: [
      {
        slug: 'example-brand',
        display_name: 'Example Public Health Studio',
        handle: '@example_researcher',
        strictness: 'strict-academic',
        primary: '#0F3D5E',
        secondary: '#14B8A6',
        accent: '#F59E0B',
        platform: 'brevo',
        rulepacks: ['words-matter-gambling'],
        remotion_licensed: false,
        source: 'template',
      },
    ],
  };
}

interface DemoBeat {
  delayMs: number;
  apply: (snap: LabSnapshot, nowSec: number) => LabMessage | null;
}

const DEMO_SCRIPT: DemoBeat[] = [
  {
    delayMs: 300,
    apply: (snap, ts) => {
      snap.session_title = 'Demo: Birmingham Youth Violence Prevention Evaluation';
      snap.active_focus = 'Staggered DiD + Mixed-Methods Triangulation + PPIE Impact Plan';
      const pi = snap.agents.find((a) => a.id === 'pi')!;
      pi.status = 'working';
      pi.activity = 'Briefing core team…';
      pi.last_ts = ts;
      const ph = snap.agents.find((a) => a.id === 'public-health-reviewer')!;
      ph.status = 'working';
      ph.model_tier = 'full';
      ph.activity = 'Running PRISMA & IMD audit';
      ph.current_task = 'Synthesise violence-prevention evidence and frame IMD decile equity across West Midlands wards.';
      ph.tools_used = ['PubMed MeSH check', 'IMD 2019 equity'];
      ph.last_ts = ts;
      ph.message_count++;
      pi.message_count++;
      snap.library = {
        dir: '~/.gemini/brummie-lab-library',
        total: 3,
        verified: 3,
        projects: ['birmingham-violence-eval', 'ppie-pirit-governance'],
        tags: ['did-methods', 'knife-violence', 'pirit', 'public-health'],
        entries: [
          {
            citekey: 'callaway2021_difference',
            title: 'Difference-in-Differences with multiple time periods',
            authors: ['Callaway, Brantly', 'Sant’Anna, Pedro H. C.'],
            year: '2021',
            journal: 'J Econom',
            doi: '10.1016/j.jeconom.2020.12.001',
            pmid: '',
            url: 'https://doi.org/10.1016/j.jeconom.2020.12.001',
            tags: ['did-methods'],
            projects: ['birmingham-violence-eval'],
            verified: true,
            notes: 'Core staggered DiD estimator avoiding negative weighting bias.',
            pdf_path: '',
            added_by: 'lab-administrator',
            vancouver: 'Callaway B, Sant’Anna PHC. Difference-in-Differences with multiple time periods. J Econom. 2021;225(2):200-230. doi:10.1016/j.jeconom.2020.12.001',
            apa: 'Callaway, B., & Sant’Anna, P. H. C. (2021). Difference-in-Differences with multiple time periods. Journal of Econometrics, 225(2), 200-230. https://doi.org/10.1016/j.jeconom.2020.12.001',
          },
          {
            citekey: 'marmot2020_health',
            title: 'Health Equity in England: The Marmot Review 10 Years On',
            authors: ['Marmot, Michael', 'Allen, Jessica', 'Boyce, Tammy', 'Goldblatt, Peter', 'Morrison, Joana'],
            year: '2020',
            journal: 'BMJ',
            doi: '10.1136/bmj.m693',
            pmid: '32094110',
            url: 'https://doi.org/10.1136/bmj.m693',
            tags: ['public-health', 'knife-violence'],
            projects: ['birmingham-violence-eval'],
            verified: true,
            notes: 'Landmark review on UK place-based inequalities and IMD gradients.',
            pdf_path: '',
            added_by: 'lab-administrator',
            vancouver: 'Marmot M, Allen J, Boyce T, Goldblatt P, Morrison J. Health Equity in England: The Marmot Review 10 Years On. BMJ. 2020;368:m693. doi:10.1136/bmj.m693',
            apa: 'Marmot, M., Allen, J., Boyce, T., Goldblatt, P., & Morrison, J. (2020). Health Equity in England: The Marmot Review 10 Years On. BMJ, 368, m693. https://doi.org/10.1136/bmj.m693',
          },
          {
            citekey: 'staniszewska2017_gripp2',
            title: 'GRIPP2 reporting checklists: tools to improve reporting of patient and public involvement in research',
            authors: ['Staniszewska, Sophie', 'Brett, Jo', 'Simera, Iveta', 'Seers, Kate'],
            year: '2017',
            journal: 'BMJ',
            doi: '10.1136/bmj.j3453',
            pmid: '28768629',
            url: 'https://doi.org/10.1136/bmj.j3453',
            tags: ['pirit'],
            projects: ['ppie-pirit-governance'],
            verified: true,
            notes: 'International PPIE reporting standard paired with PIRIT.',
            pdf_path: '',
            added_by: 'lab-administrator',
            vancouver: 'Staniszewska S, Brett J, Simera I, Seers K. GRIPP2 reporting checklists: tools to improve reporting of patient and public involvement in research. BMJ. 2017;358:j3453. doi:10.1136/bmj.j3453',
            apa: 'Staniszewska, S., Brett, J., Simera, I., & Seers, K. (2017). GRIPP2 reporting checklists: tools to improve reporting of patient and public involvement in research. BMJ, 358, j3453. https://doi.org/10.1136/bmj.j3453',
          },
        ],
      };
      return {
        id: `demo-1-${ts}`,
        ts,
        from: 'pi',
        to: 'public-health-reviewer',
        kind: 'delegate',
        model_tier: 'full',
        text: 'Synthesise upstream prevention evidence and frame IMD decile equity across Birmingham wards.',
      };
    },
  },
  {
    delayMs: 1350,
    apply: (snap, ts) => {
      const pi = snap.agents.find((a) => a.id === 'pi')!;
      const econ = snap.agents.find((a) => a.id === 'economist')!;
      econ.status = 'working';
      econ.model_tier = 'pro';
      econ.activity = 'Estimating staggered DiD';
      econ.current_task = 'Run Callaway & Sant’Anna staggered DiD + HM Treasury Green Book CBA in Python/Stata.';
      econ.tools_used = ['Running pyfixest', 'Green Book CBA'];
      econ.last_ts = ts;
      econ.message_count++;
      pi.message_count++;
      return {
        id: `demo-2-${ts}`,
        ts,
        from: 'pi',
        to: 'economist',
        kind: 'delegate',
        model_tier: 'pro',
        text: 'Specify staggered DiD for phased navigator rollout and draft HM Treasury Green Book CBA.',
      };
    },
  },
  {
    delayMs: 2350,
    apply: (snap, ts) => {
      const pi = snap.agents.find((a) => a.id === 'pi')!;
      const qs = snap.agents.find((a) => a.id === 'quantitative-statistician')!;
      const qual = snap.agents.find((a) => a.id === 'qualitative-researcher')!;
      qs.status = 'working';
      qs.activity = 'Cleaning EHR & checking DAG';
      qs.current_task = 'Build Table 1, verify causal DAG, negative binomial dispersion, and ward cluster SEs.';
      qs.tools_used = ['Table 1 pipeline', 'Wild cluster bootstrap'];
      qs.last_ts = ts;
      qs.message_count++;
      qual.status = 'working';
      qual.activity = 'Coding youth interviews';
      qual.current_task = 'Run Braun & Clarke reflexive thematic analysis on navigator and youth focus groups.';
      qual.tools_used = ['Codebook v2', 'COREQ check'];
      qual.last_ts = ts;
      pi.message_count++;
      return {
        id: `demo-3-${ts}`,
        ts,
        from: 'pi',
        to: 'quantitative-statistician',
        kind: 'delegate',
        text: 'Build reproducible cohort pipeline, verify DAG and cluster SEs, and share outputs with Economist and Mixed Methods.',
      };
    },
  },
  {
    delayMs: 3250,
    apply: (snap, ts) => {
      const ppie = snap.agents.find((a) => a.id === 'ppie-officer')!;
      const qual = snap.agents.find((a) => a.id === 'qualitative-researcher')!;
      ppie.status = 'working';
      ppie.activity = 'Co-designing topic guide';
      ppie.current_task = 'Align qualitative guides and quantitative outcomes with survivor lived experience using PIRIT.';
      ppie.tools_used = ['PIRIT Planning Tool', 'NIHR Standards'];
      ppie.last_ts = ts;
      ppie.message_count++;
      qual.message_count++;
      return {
        id: `demo-3b-${ts}`,
        ts,
        from: 'ppie-officer',
        to: 'qualitative-researcher',
        kind: 'message',
        text: 'PIRIT co-design check: softened interview prompts and added trauma-informed distress pause protocol to drafts/topic_guide.md.',
      };
    },
  },
  {
    delayMs: 4200,
    apply: (snap, ts) => {
      const ppie = snap.agents.find((a) => a.id === 'ppie-officer')!;
      const qs = snap.agents.find((a) => a.id === 'quantitative-statistician')!;
      ppie.activity = 'Reviewing quant outcomes';
      ppie.last_ts = ts;
      ppie.message_count++;
      qs.message_count++;
      return {
        id: `demo-3c-${ts}`,
        ts,
        from: 'ppie-officer',
        to: 'quantitative-statistician',
        kind: 'message',
        text: 'Public contributors prioritised mental health recovery and school re-engagement alongside A&E attendance in primary outcomes.',
      };
    },
  },
  {
    delayMs: 5200,
    apply: (snap, ts) => {
      const econ = snap.agents.find((a) => a.id === 'economist')!;
      const qs = snap.agents.find((a) => a.id === 'quantitative-statistician')!;
      econ.status = 'done';
      econ.activity = 'DiD & CBA verified';
      econ.last_ts = ts;
      econ.message_count++;
      qs.message_count++;
      return {
        id: `demo-4-${ts}`,
        ts,
        from: 'economist',
        to: 'quantitative-statistician',
        kind: 'message',
        text: 'Peer check: passing analysis/did_estimates.csv (ATT -14.2%, BCR 3.4:1) to confirm wild cluster bootstrap SEs.',
      };
    },
  },
  {
    delayMs: 6400,
    apply: (snap, ts) => {
      const qs = snap.agents.find((a) => a.id === 'quantitative-statistician')!;
      const mm = snap.agents.find((a) => a.id === 'mixed-methods-researcher')!;
      qs.status = 'done';
      qs.activity = 'Sent quant table';
      qs.last_ts = ts;
      mm.status = 'working';
      mm.activity = 'Triangulating quant + qual';
      mm.current_task = 'Merge subgroup DiD estimates with qualitative trust themes into a GRAMMS joint display.';
      mm.tools_used = ['Pillar Integration', 'Joint Display'];
      mm.last_ts = ts;
      qs.message_count++;
      mm.message_count++;
      return {
        id: `demo-5-${ts}`,
        ts,
        from: 'quantitative-statistician',
        to: 'mixed-methods-researcher',
        kind: 'message',
        text: 'Pre-trends p = 0.64; strongest reductions in IMD deciles 1–2. Passing analysis/subgroup_results.csv for triangulation.',
      };
    },
  },
  {
    delayMs: 7550,
    apply: (snap, ts) => {
      const qual = snap.agents.find((a) => a.id === 'qualitative-researcher')!;
      const mm = snap.agents.find((a) => a.id === 'mixed-methods-researcher')!;
      qual.status = 'done';
      qual.activity = 'Shared theme matrix';
      qual.last_ts = ts;
      qual.message_count++;
      mm.message_count++;
      return {
        id: `demo-6-${ts}`,
        ts,
        from: 'qualitative-researcher',
        to: 'mixed-methods-researcher',
        kind: 'message',
        text: 'Sending analysis/themes_framework.md: trusted youth workers explain high uptake in high-deprivation wards.',
      };
    },
  },
  {
    delayMs: 8800,
    apply: (snap, ts) => {
      const mm = snap.agents.find((a) => a.id === 'mixed-methods-researcher')!;
      const ppie = snap.agents.find((a) => a.id === 'ppie-officer')!;
      mm.status = 'done';
      mm.activity = 'Joint display complete';
      mm.last_ts = ts;
      ppie.status = 'working';
      ppie.activity = 'Drafting PPIE impact plan';
      ppie.current_task = 'Identify real-world community impact, co-production recommendations, and NIHR lay summary.';
      ppie.tools_used = ['PIRIT Tracking Tool', 'GRIPP2 Short Form'];
      ppie.last_ts = ts;
      mm.message_count++;
      ppie.message_count++;
      return {
        id: `demo-7-${ts}`,
        ts,
        from: 'mixed-methods-researcher',
        to: 'ppie-officer',
        kind: 'message',
        text: 'Triangulation shows convergence on ward trust and one dissonance around school referrals; ready for real-world PPIE recommendations.',
      };
    },
  },
  {
    delayMs: 10150,
    apply: (snap, ts) => {
      const ppie = snap.agents.find((a) => a.id === 'ppie-officer')!;
      const admin = snap.agents.find((a) => a.id === 'lab-administrator')!;
      const fig = snap.agents.find((a) => a.id === 'scientific-figure-designer')!;
      const ph = snap.agents.find((a) => a.id === 'public-health-reviewer')!;
      ph.status = 'done';
      ph.activity = 'Equity brief done';
      ppie.status = 'done';
      ppie.activity = 'PPIE plan ready';
      ppie.last_ts = ts;
      admin.status = 'working';
      admin.model_tier = 'flash';
      admin.activity = 'Logging PPIE & ethics';
      admin.tools_used = ['NIHR payment budget', 'GDPR checklist'];
      admin.last_ts = ts;
      fig.status = 'working';
      fig.model_tier = 'full';
      fig.activity = 'Rendering 600 DPI plots';
      fig.tools_used = ['Event-study SVG', 'Joint display fig'];
      fig.last_ts = ts;
      ppie.message_count++;
      admin.message_count++;
      return {
        id: `demo-8-${ts}`,
        ts,
        from: 'lab-administrator',
        to: 'library',
        from_label: 'Lab Administrator',
        to_label: 'Lab Library',
        kind: 'library',
        model_tier: 'flash',
        text: 'Filed & verified 3 Mendeley references (Callaway 2021, Marmot 2020, GRIPP2 2017) in the shared Lab Library.',
      };
    },
  },
  {
    delayMs: 11500,
    apply: (snap, ts) => {
      const admin = snap.agents.find((a) => a.id === 'lab-administrator')!;
      const fig = snap.agents.find((a) => a.id === 'scientific-figure-designer')!;
      const rev = snap.agents.find((a) => a.id === 'peer-reviewer')!;
      const ed = snap.agents.find((a) => a.id === 'academic-editor')!;
      admin.status = 'done';
      admin.activity = 'Governance pack ready';
      fig.status = 'done';
      fig.activity = 'Exported SVG + PNG';
      rev.status = 'done';
      rev.activity = 'Sent Rev #2 audit';
      rev.last_ts = ts;
      ed.status = 'working';
      ed.activity = 'Polishing Word .docx';
      ed.tools_used = ['Word .docx export', 'Vancouver refs'];
      ed.last_ts = ts;
      rev.message_count++;
      ed.message_count++;
      return {
        id: `demo-9-${ts}`,
        ts,
        from: 'peer-reviewer',
        to: 'academic-editor',
        kind: 'message',
        text: 'Saved independent audit to review/reviewer2_audit.md: add neighbouring-ward spillover check and GRIPP2 table.',
      };
    },
  },
  {
    delayMs: 13000,
    apply: (snap, ts) => {
      const ed = snap.agents.find((a) => a.id === 'academic-editor')!;
      const pi = snap.agents.find((a) => a.id === 'pi')!;
      ed.status = 'done';
      ed.activity = 'Submission pack complete';
      ed.last_ts = ts;
      pi.status = 'done';
      pi.activity = 'Synthesis ready!';
      pi.last_ts = ts;
      ed.message_count++;
      pi.message_count++;
      snap.files = [
        {
          path: '/demo/birmingham_violence_eval/Birmingham_Violence_Evaluation_Brief.docx',
          name: 'Birmingham_Violence_Evaluation_Brief.docx',
          ext: '.docx',
          kind: 'report',
          size: 18420,
          mtime: ts,
          project: 'birmingham_violence_eval',
          subfolder: '',
          agent_id: 'academic-editor',
          agent_name: 'Academic Editor',
          accent: '#3B82F6',
        },
        {
          path: '/demo/birmingham_violence_eval/figures/fig1_event_study.svg',
          name: 'fig1_event_study.svg',
          ext: '.svg',
          kind: 'figure',
          size: 42810,
          mtime: ts - 12,
          project: 'birmingham_violence_eval',
          subfolder: 'figures',
          agent_id: 'scientific-figure-designer',
          agent_name: 'Scientific Figure Designer',
          accent: '#FB923C',
        },
        {
          path: '/demo/ppie_pirit_governance/ppie_pirit_tracker.md',
          name: 'ppie_pirit_tracker.md',
          ext: '.md',
          kind: 'draft',
          size: 6240,
          mtime: ts - 25,
          project: 'ppie_pirit_governance',
          subfolder: '',
          agent_id: 'ppie-officer',
          agent_name: 'PPIE Officer',
          accent: '#EC4899',
        },
      ];
      return {
        id: `demo-10-${ts}`,
        ts,
        from: 'academic-editor',
        to: 'pi',
        kind: 'reply',
        model_tier: 'full',
        text: 'Final .docx manuscript, joint display, NIHR PPIE lay summary, Vancouver refs, and Reviewer #2 rebuttal table ready.',
      };
    },
  },
  {
    delayMs: 14500,
    apply: (snap, ts) => {
      const pi = snap.agents.find((a) => a.id === 'pi')!;
      const comms = snap.agents.find((a) => a.id === 'comms-manager')!;
      const web = snap.agents.find((a) => a.id === 'web-newsletter-designer')!;
      const vid = snap.agents.find((a) => a.id === 'video-reels-producer')!;
      pi.status = 'working';
      pi.activity = 'Briefing Floor 2 Studio';
      comms.status = 'working';
      comms.model_tier = 'full';
      comms.activity = 'Translating Evidence Card';
      comms.tools_used = ['brand_kit.py', 'Evidence Boundaries Card'];
      comms.last_ts = ts;
      web.status = 'working';
      web.model_tier = 'full';
      web.activity = 'Building Brevo HTML';
      web.tools_used = ['newsletter_preflight.py'];
      web.last_ts = ts;
      vid.status = 'working';
      vid.model_tier = 'full';
      vid.activity = 'Scripting 45s Reel';
      vid.tools_used = ['ig-reel', 'video_edit_toolkit.py'];
      vid.last_ts = ts;
      comms.message_count++;
      return {
        id: `demo-11-${ts}`,
        ts,
        from: 'pi',
        to: 'comms-manager',
        kind: 'delegate',
        model_tier: 'full',
        text: 'Floor 1 -> Floor 2 handoff: build Brevo newsletter, 45s Reel script, and carousel from the approved Evidence Boundaries Card.',
      };
    },
  },
  {
    delayMs: 16200,
    apply: (snap, ts) => {
      const comms = snap.agents.find((a) => a.id === 'comms-manager')!;
      const web = snap.agents.find((a) => a.id === 'web-newsletter-designer')!;
      const vid = snap.agents.find((a) => a.id === 'video-reels-producer')!;
      const qa = snap.agents.find((a) => a.id === 'fact-language-checker')!;
      const pi = snap.agents.find((a) => a.id === 'pi')!;
      comms.status = 'done';
      comms.activity = 'Campaign pack ready';
      web.status = 'done';
      web.activity = 'Brevo pre-flight PASS';
      vid.status = 'done';
      vid.activity = 'Script & safe-zones ready';
      qa.status = 'done';
      qa.model_tier = 'full';
      qa.activity = 'Words Matter QA PASS';
      qa.tools_used = ['language_audit.py', 'lab_library.py'];
      qa.last_ts = ts;
      pi.status = 'done';
      pi.activity = 'Research & Comms ready!';
      qa.message_count++;
      if (snap.files) {
        snap.files.push({
          path: '/demo/birmingham_violence_eval/04_approved_renders/newsletter_brevo_preview.html',
          name: 'newsletter_brevo_preview.html',
          ext: '.html',
          kind: 'report',
          size: 14200,
          mtime: ts,
          project: 'birmingham_violence_eval',
          subfolder: '04_approved_renders',
          agent_id: 'web-newsletter-designer',
          agent_name: 'Web & Newsletter Designer',
          accent: '#38BDF8',
        });
      }
      return {
        id: `demo-12-${ts}`,
        ts,
        from: 'fact-language-checker',
        to: 'comms-manager',
        kind: 'message',
        model_tier: 'full',
        text: 'PASS: T2 causal verbs verified against Lab Library, zero orphan numbers, Words Matter non-stigmatising language & UK signposting confirmed.',
      };
    },
  },
];

export class DemoController {
  private timers: number[] = [];
  private snapshot: LabSnapshot = createIdleSnapshot();
  private running = false;

  isRunning(): boolean {
    return this.running;
  }

  start(onUpdate: (snap: LabSnapshot, newMsg: LabMessage | null) => void): void {
    this.stop();
    this.running = true;
    const runCycle = () => {
      if (!this.running) return;
      this.snapshot = createIdleSnapshot();
      this.snapshot.session_title = 'Demo: Birmingham Youth Violence Prevention Evaluation';
      this.snapshot.active_focus = 'Starting multi-agent lab simulation…';
      onUpdate(structuredClone(this.snapshot), null);

      DEMO_SCRIPT.forEach((beat) => {
        const id = window.setTimeout(() => {
          if (!this.running) return;
          const nowSec = Date.now() / 1000;
          const msg = beat.apply(this.snapshot, nowSec);
          if (msg) {
            this.snapshot.messages.push(msg);
          }
          this.snapshot.server_time = nowSec;
          this.snapshot.stats.active_specialists = this.snapshot.agents.filter(
            (a) => a.id !== 'pi' && a.status === 'working',
          ).length;
          this.snapshot.stats.completed_specialists = this.snapshot.agents.filter(
            (a) => a.id !== 'pi' && a.status === 'done',
          ).length;
          this.snapshot.stats.total_messages = this.snapshot.messages.length;
          onUpdate(structuredClone(this.snapshot), msg);
        }, beat.delayMs);
        this.timers.push(id);
      });

      const loopTimer = window.setTimeout(() => {
        if (this.running) runCycle();
      }, 21200);
      this.timers.push(loopTimer);
    };

    runCycle();
  }

  stop(): void {
    this.running = false;
    for (const t of this.timers) {
      window.clearTimeout(t);
    }
    this.timers = [];
  }
}
