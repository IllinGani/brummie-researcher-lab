export type AgentStatus = 'idle' | 'working' | 'done';

export interface LabAgent {
  id: string;
  name: string;
  short: string;
  accent: string;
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

export interface LabMessage {
  id: string;
  ts: number;
  from: string;
  from_label?: string;
  to: string;
  to_label?: string;
  kind: 'delegate' | 'message' | 'reply';
  model_tier?: string;
  text: string;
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
    completed_specialists: number;
    total_specialists: number;
    total_messages: number;
  };
  agents: LabAgent[];
  messages: LabMessage[];
  files?: LabFile[];
}

export interface AnimatedPacket {
  id: string;
  fromId: string;
  toId: string;
  color: string;
  kind: 'delegate' | 'message' | 'reply';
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
