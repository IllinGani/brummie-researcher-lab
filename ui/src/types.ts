export type AgentStatus = 'idle' | 'working' | 'done';

export interface LabAgent {
  id: string;
  name: string;
  short: string;
  accent: string;
  floor?: 1 | 2;
  department?: 'research' | 'comms';
  wing?: string;
  skills?: string[];
  specialty: string;
  status: AgentStatus;
  activity: string;
  role: string;
  model_tier?: string;
  current_task: string;
  last_ts: number;
  message_count: number;
  tools_used: string[];
}

export interface BrandKitSummary {
  slug: string;
  display_name: string;
  handle: string;
  strictness: string;
  primary: string;
  secondary: string;
  accent: string;
  platform: string;
  rulepacks: string[];
  remotion_licensed: boolean;
  source: 'local' | 'template';
}

export interface LabMessage {
  id: string;
  ts: number;
  from: string;
  from_label?: string;
  to: string;
  to_label?: string;
  kind: 'delegate' | 'message' | 'reply' | 'library';
  model_tier?: string;
  text: string;
  full_text?: string;
}

export interface LibraryEntry {
  citekey: string;
  title: string;
  authors: string[];
  year: string;
  journal: string;
  doi: string;
  pmid: string;
  url: string;
  web_url?: string;
  tags: string[];
  projects: string[];
  verified: boolean;
  notes: string;
  pdf_path: string;
  added_by: string;
  vancouver: string;
  apa: string;
}

export interface LabLibrarySnapshot {
  dir: string;
  total: number;
  verified: number;
  projects: string[];
  tags: string[];
  entries: LibraryEntry[];
}

export interface LabSessionSummary {
  id: string;
  title: string;
  last_seen: number;
  subagent_count: number;
}

export interface LabFile {
  path: string;
  name: string;
  ext: string;
  kind: 'report' | 'figure' | 'draft' | 'data' | 'code';
  department?: 'research' | 'comms';
  size: number;
  mtime: number;
  project?: string;
  subfolder?: string;
  agent_id: string;
  agent_name: string;
  accent: string;
}

export interface LabSnapshot {
  server_time: number;
  active_session_id: string;
  session_title: string;
  active_focus: string;
  sessions: LabSessionSummary[];
  stats: {
    active_specialists: number;
    floor1_active?: number;
    floor2_active?: number;
    completed_specialists: number;
    total_specialists: number;
    total_messages: number;
  };
  agents: LabAgent[];
  messages: LabMessage[];
  files?: LabFile[];
  library?: LabLibrarySnapshot;
  brands?: BrandKitSummary[];
}

export interface AnimatedPacket {
  id: string;
  fromId: string;
  toId: string;
  color: string;
  kind: 'delegate' | 'message' | 'reply' | 'library';
  label: string;
  progress: number; // 0 -> 1
  durationMs: number;
  startedAt: number;
}

export interface ArrivalRipple {
  agentId: string;
  color: string;
  startedAt: number;
  durationMs: number;
}

export interface SpeechBubble {
  agentId: string;
  text: string;
  color: string;
  expiresAt: number;
}

export interface CompletionSparkle {
  agentId: string;
  color: string;
  startedAt: number;
  durationMs: number;
}
