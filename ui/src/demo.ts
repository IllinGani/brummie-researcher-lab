import type { LabAgent, LabMessage, LabSnapshot } from './types';

export function createIdleSnapshot(): LabSnapshot {
  const agents: LabAgent[] = [
    {
      id: 'pi',
      name: 'Principal Investigator',
      short: 'Principal Investigator',
      accent: '#38BDF8',
      specialty: 'Lab Coordinator & Synthesis (illingani.co.uk)',
      status: 'idle',
      activity: 'Ready to coordinate',
      role: 'Principal Investigator',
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
      specialty: 'Reviewer #2 critique, bias audits & rebuttal tables',
      status: 'idle',
      activity: 'At station',
      role: 'Peer Reviewer #2',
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
      specialty: 'Prose polish, Word .docx & Vancouver refs',
      status: 'idle',
      activity: 'At station',
      role: 'Academic Editor',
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
      specialty: 'Timelines, ethics, GDPR, PPIE logistics & packs',
      status: 'idle',
      activity: 'At station',
      role: 'Lab Administrator',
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
      specialty: 'Thematic & framework analysis, COREQ/SRQR',
      status: 'idle',
      activity: 'At station',
      role: 'Qualitative Researcher',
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
      specialty: 'Publication plots, PRISMA/DAGs & joint displays',
      status: 'idle',
      activity: 'At station',
      role: 'Scientific Figure Designer',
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
      specialty: 'Patient & public involvement, real-world impact & GRIPP2',
      status: 'idle',
      activity: 'At station',
      role: 'PPIE Officer',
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
      specialty: 'Epidemiology, inequalities, PRISMA 2020, RoB & GRADE',
      status: 'idle',
      activity: 'At station',
      role: 'Public Health & Systematic Reviewer',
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
      specialty: 'DiD, PSM, IV/RDD & HM Treasury Green Book CBA',
      status: 'idle',
      activity: 'At station',
      role: 'Economist',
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
      specialty: 'Data pipelines, Table 1, SAPs, DAGs, models & MICE',
      status: 'idle',
      activity: 'At station',
      role: 'Quantitative & Statistician',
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
      specialty: 'Quant + qual triangulation, joint displays & GRAMMS',
      status: 'idle',
      activity: 'At station',
      role: 'Mixed Methods Researcher',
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
      completed_specialists: 0,
      total_specialists: 10,
      total_messages: 0,
    },
    agents,
    messages: [],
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
      ph.activity = 'Running PRISMA & IMD audit';
      ph.current_task = 'Synthesise violence-prevention evidence and frame IMD decile equity across West Midlands wards.';
      ph.tools_used = ['PubMed MeSH check', 'IMD 2019 equity'];
      ph.last_ts = ts;
      ph.message_count++;
      pi.message_count++;
      return {
        id: `demo-1-${ts}`,
        ts,
        from: 'pi',
        to: 'public-health-reviewer',
        kind: 'delegate',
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
      admin.activity = 'Logging PPIE & ethics';
      admin.tools_used = ['NIHR payment budget', 'GDPR checklist'];
      admin.last_ts = ts;
      fig.status = 'working';
      fig.activity = 'Rendering 600 DPI plots';
      fig.tools_used = ['Event-study SVG', 'Joint display fig'];
      fig.last_ts = ts;
      ppie.message_count++;
      admin.message_count++;
      return {
        id: `demo-8-${ts}`,
        ts,
        from: 'ppie-officer',
        to: 'lab-administrator',
        kind: 'message',
        text: 'Recommended youth advisory workshops with VCSE hubs and NIHR contributor honoraria; sharing drafts/ppie_plan.md for governance tracker.',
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
      return {
        id: `demo-10-${ts}`,
        ts,
        from: 'academic-editor',
        to: 'pi',
        kind: 'reply',
        text: 'Final .docx manuscript, joint display, NIHR PPIE lay summary, Vancouver refs, and Reviewer #2 rebuttal table ready.',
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
      }, 17200);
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
