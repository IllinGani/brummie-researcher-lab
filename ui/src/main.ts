import './styles.css';
import {
  App,
  applyDocumentTheme,
  applyHostStyleVariables,
} from '@modelcontextprotocol/ext-apps';
import { z } from 'zod';
import { createIdleSnapshot, DemoController } from './demo';
import { PixelLabRenderer, VIRTUAL_H, VIRTUAL_W } from './pixelLabRenderer';
import type {
  AnimatedPacket,
  ArrivalRipple,
  CompletionSparkle,
  LabAgent,
  LabFile,
  LabLibrarySnapshot,
  LabMessage,
  LabSnapshot,
  LibraryEntry,
  SpeechBubble,
} from './types';

let snapshot: LabSnapshot = createIdleSnapshot();
let liveSnapshot: LabSnapshot = createIdleSnapshot();
let selectedAgentId: string = 'pi';
let hoveredAgentId: string | null = null;
let libraryHovered = false;
let activeTab: 'comms' | 'files' | 'library' | 'inspector' = 'comms';
let selectedProjectFilter: string = 'all';
let librarySearchQuery = '';
let libraryTagFilter = 'all';
let libraryVerifiedOnly = false;
let libraryVisibleLimit = 80;
let lastPanelKey = '';
let lastPanelTab = '';
let lastRosterKey = '';
let selectedSessionId: string | null = null;
let lightMode = false;
let pollInFlight = false;
let connectedToHost = false;
let replayRunning = false;
let replayTimers: number[] = [];
let replayStepText = '';

const seenMessageIds = new Set<string>();
const prevStatuses = new Map<string, string>();
const packets: AnimatedPacket[] = [];
const ripples: ArrivalRipple[] = [];
const sparkles: CompletionSparkle[] = [];
const bubbles: SpeechBubble[] = [];

const demo = new DemoController();

const root = document.getElementById('app')!;
root.innerHTML = `
  <div class="lab-shell">
    <header class="lab-header">
      <div class="lab-brand">
        <div class="lab-flask-badge" aria-hidden="true">
          <svg viewBox="0 0 24 24" width="14" height="14">
            <path d="M9 3h6M10 3v5L5.5 17.5A2 2 0 0 0 7.3 20h9.4a2 2 0 0 0 1.8-2.5L14 8V3" fill="none" stroke="#F8FAFC" stroke-width="2" stroke-linecap="round" stroke-linejoin="round"/>
            <path d="M7.5 15.5c2-1 4 1 6 0 1-.5 2-.5 3 0l1.2 2.4c.3.6-.1 1.3-.8 1.3H7.1c-.7 0-1.1-.7-.8-1.3l1.2-2.4z" fill="#14B8A6"/>
          </svg>
        </div>
        <div class="lab-title-group">
          <div class="lab-title" id="lab-title">Brummie Researcher Lab</div>
          <div class="lab-subtitle" id="lab-subtitle">Waiting for lab activity…</div>
        </div>
      </div>
      <div class="lab-controls">
        <span class="status-pill" id="status-pill">
          <span class="status-dot"></span>
          <span id="status-text">IDLE</span>
        </span>
        <select class="session-select" id="session-select" title="Switch tracked session"></select>
        <button class="btn" id="replay-btn" type="button" title="Replay recorded communications from this session">Replay</button>
        <button class="btn" id="demo-btn" type="button">Demo</button>
        <button class="btn" id="clear-btn" type="button" title="Clear local activity log">Clear</button>
      </div>
    </header>

    <main class="lab-body">
      <section class="stage-col">
        <div class="canvas-wrap">
          <canvas id="lab-canvas" class="lab-canvas"></canvas>
        </div>
        <div class="roster-strip" id="roster-strip"></div>
      </section>

      <aside class="side-col">
        <div class="tabs">
          <div class="tab-buttons">
            <button class="tab-btn active" id="tab-comms" type="button">Comms</button>
            <button class="tab-btn" id="tab-files" type="button">Files</button>
            <button class="tab-btn" id="tab-library" type="button">Library</button>
            <button class="tab-btn" id="tab-inspector" type="button">Inspector</button>
          </div>
          <span class="tab-meta" id="tab-meta">0 msgs</span>
        </div>
        <div class="panel-scroll" id="panel-scroll"></div>
      </aside>
    </main>
    <div class="lab-toast" id="lab-toast"></div>
  </div>
`;

const titleEl = document.getElementById('lab-title')!;
const subtitleEl = document.getElementById('lab-subtitle')!;
const statusPillEl = document.getElementById('status-pill')!;
const statusTextEl = document.getElementById('status-text')!;
const sessionSelectEl = document.getElementById('session-select') as HTMLSelectElement;
const replayBtn = document.getElementById('replay-btn') as HTMLButtonElement;
const demoBtn = document.getElementById('demo-btn') as HTMLButtonElement;
const clearBtn = document.getElementById('clear-btn') as HTMLButtonElement;
const rosterStripEl = document.getElementById('roster-strip')!;
const tabCommsBtn = document.getElementById('tab-comms') as HTMLButtonElement;
const tabFilesBtn = document.getElementById('tab-files') as HTMLButtonElement;
const tabLibraryBtn = document.getElementById('tab-library') as HTMLButtonElement;
const tabInspectorBtn = document.getElementById('tab-inspector') as HTMLButtonElement;
const tabMetaEl = document.getElementById('tab-meta')!;
const panelScrollEl = document.getElementById('panel-scroll')!;
const toastEl = document.getElementById('lab-toast')!;
let toastTimer: number | null = null;

function showToast(msg: string): void {
  toastEl.textContent = msg;
  toastEl.classList.add('show');
  if (toastTimer !== null) window.clearTimeout(toastTimer);
  toastTimer = window.setTimeout(() => {
    toastEl.classList.remove('show');
  }, 2400);
}

function formatBytes(bytes: number): string {
  if (!bytes || bytes <= 0) return '';
  if (bytes < 1024) return `${bytes} B`;
  if (bytes < 1024 * 1024) return `${(bytes / 1024).toFixed(1)} KB`;
  return `${(bytes / (1024 * 1024)).toFixed(1)} MB`;
}

const ToggleAuxPaneResult = z.object({ isError: z.boolean().optional() }).passthrough();
const NATIVE_FIRST_EXTS = new Set(['.docx', '.pdf', '.xlsx', '.xls']);

async function openLabDeliverable(filePath: string, reveal: boolean): Promise<void> {
  if (!connectedToHost) {
    showToast('Available inside Antigravity');
    return;
  }
  const ext = (filePath.match(/\.[^./\\]+$/)?.[0] || '').toLowerCase();

  // For non-binary files when opening (not revealing), try Antigravity side-pane fileView first
  if (!reveal && !NATIVE_FIRST_EXTS.has(ext)) {
    try {
      const uri = `file://${encodeURI(filePath)}`;
      const res = await app.request(
        {
          method: 'com.google.antigravity/toggle-aux-pane',
          params: { tabType: 'fileView', uri },
        } as unknown as Parameters<App['request']>[0],
        ToggleAuxPaneResult,
      );
      if (!res?.isError) {
        showToast('Opened in Antigravity side pane');
        return;
      }
    } catch {
      // Fall through cleanly to native OS open via server tool
    }
  }

  try {
    const res = await app.callServerTool({
      name: 'open_lab_file',
      arguments: { path: filePath, reveal },
    });
    const sc = res?.structuredContent as { ok?: boolean; error?: string } | undefined;
    if (sc?.ok) {
      showToast(reveal ? 'Revealed in Finder' : 'Opened report');
    } else {
      showToast(sc?.error || 'Could not open file (restart lab MCP server if just updated)');
    }
  } catch {
    showToast('Restart Brummie Lab MCP server to enable file opening');
  }
}
const canvasEl = document.getElementById('lab-canvas') as HTMLCanvasElement;
const canvasWrapEl = canvasEl.parentElement as HTMLElement;

function fitCanvasBox(): void {
  const rect = canvasWrapEl.getBoundingClientRect();
  const availW = Math.max(200, rect.width - 12);
  const availH = Math.max(140, rect.height - 12);
  const ratio = VIRTUAL_W / VIRTUAL_H;
  let w = availW;
  let h = w / ratio;
  if (h > availH) {
    h = availH;
    w = h * ratio;
  }
  canvasEl.style.width = `${Math.floor(w)}px`;
  canvasEl.style.height = `${Math.floor(h)}px`;
}

fitCanvasBox();
new ResizeObserver(() => fitCanvasBox()).observe(canvasWrapEl);

const renderer = new PixelLabRenderer(canvasEl);

function getAgentMap(snap: LabSnapshot): Map<string, LabAgent> {
  const m = new Map<string, LabAgent>();
  for (const a of snap.agents) {
    m.set(a.id, a);
  }
  return m;
}

function escapeHtml(str: string): string {
  return str
    .replace(/&/g, '&amp;')
    .replace(/</g, '&lt;')
    .replace(/>/g, '&gt;')
    .replace(/"/g, '&quot;');
}

function formatTime(ts: number): string {
  if (!ts) return '';
  const d = new Date(ts * 1000);
  return d.toLocaleTimeString([], { hour: '2-digit', minute: '2-digit', second: '2-digit' });
}

function spawnMessageAnimation(msg: LabMessage, agentMap: Map<string, LabAgent>): void {
  const fromAgent = agentMap.get(msg.from);
  const color = msg.kind === 'library' ? '#14B8A6' : fromAgent?.accent || '#38BDF8';
  const now = performance.now();

  if (msg.from !== msg.to) {
    packets.push({
      id: msg.id,
      fromId: msg.from,
      toId: msg.to,
      color,
      kind: msg.kind,
      label: msg.text,
      progress: 0,
      durationMs: 1150,
      startedAt: now,
    });
  }

  // Pop a short pixel speech bubble on sender (when sender is a station desk)
  if (msg.from !== 'library') {
    const toLabel = msg.to === 'library' ? 'Lab Library' : msg.to_label || agentMap.get(msg.to)?.short || msg.to;
    const shortBubble =
      msg.kind === 'library'
        ? `Filed in Library`
        : msg.kind === 'delegate'
          ? `Briefing ${toLabel}`
          : msg.kind === 'reply'
            ? `Sent report to PI`
            : `Messaged ${toLabel}`;

    bubbles.push({
      agentId: msg.from,
      text: shortBubble,
      color,
      expiresAt: now + 2600,
    });
  }
}

const LEGACY_ID_MAP: Record<string, string> = {
  statistician: 'quantitative-statistician',
  'quantitative-researcher': 'quantitative-statistician',
  'systematic-reviewer': 'public-health-reviewer',
  'public-health-specialist': 'public-health-reviewer',
};

function mapAgentId(id: string, roleLabel?: string): string {
  const lbl = (roleLabel || '').toLowerCase();
  if (lbl.includes('ppie') || lbl.includes('public involvement')) return 'ppie-officer';
  if (lbl.includes('mixed method')) return 'mixed-methods-researcher';
  if (lbl.includes('public health') || lbl.includes('systematic review')) return 'public-health-reviewer';
  if (lbl.includes('peer review') || lbl.includes('reviewer #2')) return 'peer-reviewer';
  if (lbl.includes('academic editor')) return 'academic-editor';
  if (lbl.includes('lab admin')) return 'lab-administrator';
  if (lbl.includes('economist')) return 'economist';
  if (lbl.includes('qualitative')) return 'qualitative-researcher';
  if (lbl.includes('figure')) return 'scientific-figure-designer';
  if (lbl.includes('statistician') || lbl.includes('quantitative')) return 'quantitative-statistician';
  return LEGACY_ID_MAP[id] || id;
}

function normalizeSnapshot(raw: LabSnapshot): LabSnapshot {
  const base = createIdleSnapshot();
  const byId = new Map<string, LabAgent>();
  for (const a of base.agents) {
    byId.set(a.id, a);
  }

  for (const incoming of raw.agents || []) {
    const mappedId = mapAgentId(incoming.id, incoming.role);
    const target = byId.get(mappedId);
    if (!target) continue;
    // Merge status preferring active > done > idle when two legacy roles merge
    const rank = { idle: 0, done: 1, working: 2 } as const;
    if (rank[incoming.status] >= rank[target.status]) {
      target.status = incoming.status;
      if (incoming.activity) target.activity = incoming.activity;
    }
    if (incoming.current_task) target.current_task = incoming.current_task;
    if (incoming.wing) target.wing = incoming.wing;
    if (incoming.skills && incoming.skills.length > 0) target.skills = [...incoming.skills];
    if (incoming.model_tier) target.model_tier = incoming.model_tier;
    if (incoming.last_ts > target.last_ts) {
      target.last_ts = incoming.last_ts;
      if (incoming.role) target.role = incoming.role;
    }
    target.message_count += incoming.message_count || 0;
    for (const tool of incoming.tools_used || []) {
      if (!target.tools_used.includes(tool)) {
        target.tools_used.push(tool);
      }
    }
    target.tools_used = target.tools_used.slice(-6);
  }

  const seenDedup = new Set<string>();
  const mappedMessages: LabMessage[] = [];
  for (const m of raw.messages || []) {
    const from = mapAgentId(m.from, m.from_label);
    const to = mapAgentId(m.to, m.to_label);
    const dedupKey = `${from}->${to}:${(m.text || '').slice(0, 48)}`;
    if (seenDedup.has(dedupKey)) continue;
    seenDedup.add(dedupKey);
    mappedMessages.push({ ...m, from, to });
  }

  const agentsList = Array.from(byId.values());
  return {
    ...raw,
    agents: agentsList,
    messages: mappedMessages,
    stats: {
      active_specialists: agentsList.filter((a) => a.id !== 'pi' && a.status === 'working').length,
      completed_specialists: agentsList.filter((a) => a.id !== 'pi' && a.status === 'done').length,
      total_specialists: 10,
      total_messages: mappedMessages.length,
    },
  };
}

function applySnapshot(nextSnap: LabSnapshot, triggerAnimations: boolean): void {
  snapshot = normalizeSnapshot(nextSnap);
  const agentMap = getAgentMap(snapshot);
  const now = performance.now();

  for (const ag of snapshot.agents) {
    const prev = prevStatuses.get(ag.id);
    if (triggerAnimations && prev === 'working' && ag.status === 'done') {
      sparkles.push({
        agentId: ag.id,
        color: ag.accent,
        startedAt: now,
        durationMs: 950,
      });
    }
    prevStatuses.set(ag.id, ag.status);
  }

  for (const msg of snapshot.messages) {
    if (!seenMessageIds.has(msg.id)) {
      seenMessageIds.add(msg.id);
      if (triggerAnimations) {
        spawnMessageAnimation(msg, agentMap);
      }
    }
  }

  renderChrome();
}

function renderChrome(): void {
  const agentMap = getAgentMap(snapshot);

  titleEl.textContent = snapshot.session_title || 'Brummie Researcher Lab';
  subtitleEl.textContent =
    snapshot.active_focus ||
    `${snapshot.stats.active_specialists} working · ${snapshot.stats.completed_specialists} completed · click any desk to inspect`;

  // Status pill
  statusPillEl.classList.remove('live', 'demo', 'replay');
  if (replayRunning) {
    statusPillEl.classList.add('replay');
    statusTextEl.textContent = replayStepText || 'REPLAY';
  } else if (demo.isRunning()) {
    statusPillEl.classList.add('demo');
    statusTextEl.textContent = `DEMO · ${snapshot.stats.active_specialists}/10`;
  } else if (snapshot.stats.active_specialists > 0) {
    statusPillEl.classList.add('live');
    statusTextEl.textContent = `LIVE · ${snapshot.stats.active_specialists}/10`;
  } else if (snapshot.stats.total_messages > 0) {
    statusPillEl.classList.add('live');
    statusTextEl.textContent = 'SYNCED';
  } else {
    statusTextEl.textContent = 'IDLE';
  }

  replayBtn.disabled = !replayRunning && liveSnapshot.messages.length === 0;
  replayBtn.classList.toggle('active', replayRunning);
  replayBtn.textContent = replayRunning ? 'Stop Replay' : 'Replay';

  // Session dropdown
  const prevVal = sessionSelectEl.value;
  sessionSelectEl.innerHTML = '';
  if (snapshot.sessions.length === 0) {
    const opt = document.createElement('option');
    opt.value = '';
    opt.textContent = demo.isRunning() ? 'Demo scenario' : 'No tracked sessions';
    sessionSelectEl.appendChild(opt);
    sessionSelectEl.disabled = true;
  } else {
    sessionSelectEl.disabled = demo.isRunning() || replayRunning;
    for (const s of snapshot.sessions) {
      const opt = document.createElement('option');
      opt.value = s.id;
      opt.textContent = s.title || s.id.slice(0, 8);
      if (s.id === (selectedSessionId || snapshot.active_session_id)) {
        opt.selected = true;
      }
      sessionSelectEl.appendChild(opt);
    }
    if (prevVal && snapshot.sessions.some((s) => s.id === prevVal)) {
      sessionSelectEl.value = prevVal;
    }
  }

  // Roster chips (only re-render when status/selection/tier actually changed so horizontal scroll stays put)
  const rosterKey = snapshot.agents
    .map((a) => `${a.id}:${a.status}:${a.model_tier || ''}:${selectedAgentId === a.id ? 1 : 0}`)
    .join('|');
  if (rosterKey !== lastRosterKey) {
    lastRosterKey = rosterKey;
    const prevRosterScroll = rosterStripEl.scrollLeft;
    rosterStripEl.innerHTML = snapshot.agents
      .map((a) => {
        const dotColor =
          a.status === 'working'
            ? a.accent
            : a.status === 'done'
              ? '#10B981'
              : '#475569';
        const classes = [
          'roster-chip',
          selectedAgentId === a.id ? 'selected' : '',
          a.status === 'working' ? 'working' : '',
        ]
          .filter(Boolean)
          .join(' ');
        const tierBadge =
          a.model_tier === 'flash'
            ? '<span class="chip-tier flash">F</span>'
            : a.model_tier === 'lite'
              ? '<span class="chip-tier lite">L</span>'
              : '';
        return `<button class="${classes}" data-agent="${escapeHtml(a.id)}" style="--chip-accent:${a.accent}" type="button" title="Click to inspect ${escapeHtml(a.name)}">
          <span class="chip-dot" style="background:${dotColor}"></span>
          <span>${escapeHtml(a.name)}</span>
          ${tierBadge}
        </button>`;
      })
      .join('');
    rosterStripEl.scrollLeft = prevRosterScroll;
  }

  const files = snapshot.files || [];
  const libTotal = snapshot.library?.total || 0;
  tabFilesBtn.textContent = files.length > 0 ? `Files (${files.length})` : 'Files';
  tabLibraryBtn.textContent = libTotal > 0 ? `Library (${libTotal})` : 'Library';
  tabMetaEl.textContent =
    activeTab === 'files'
      ? `${files.length} files`
      : activeTab === 'library'
        ? `${snapshot.library?.verified || 0}/${libTotal} verified`
        : `${snapshot.messages.length} comms`;
  tabCommsBtn.classList.toggle('active', activeTab === 'comms');
  tabFilesBtn.classList.toggle('active', activeTab === 'files');
  tabLibraryBtn.classList.toggle('active', activeTab === 'library');
  tabInspectorBtn.classList.toggle('active', activeTab === 'inspector');

  // Compute panel content key so 1.2s polling NEVER wipes scrollTop when tab data hasn't changed
  let panelKey = '';
  if (activeTab === 'comms') {
    const lastMsg = snapshot.messages[snapshot.messages.length - 1];
    panelKey = `comms:${snapshot.messages.length}:${lastMsg?.id || ''}:${lastMsg?.ts || 0}`;
  } else if (activeTab === 'files') {
    panelKey = `files:${selectedProjectFilter}:${files.map((f) => `${f.path}@${f.mtime}`).join('|')}`;
  } else if (activeTab === 'library') {
    const entries = snapshot.library?.entries || [];
    const headSig = entries.slice(0, 3).map((e) => `${e.citekey}:${e.verified ? 1 : 0}`).join(',');
    panelKey = `library:${libTotal}:${snapshot.library?.verified || 0}:${headSig}:${librarySearchQuery}:${libraryTagFilter}:${libraryVerifiedOnly ? 1 : 0}:${libraryVisibleLimit}`;
  } else {
    const ag = agentMap.get(selectedAgentId) || snapshot.agents[0];
    const afCount = files.filter((f) => f.agent_id === ag?.id).length;
    panelKey = `inspector:${ag?.id || ''}:${ag?.status || ''}:${ag?.activity || ''}:${ag?.message_count || 0}:${(ag?.tools_used || []).join(',')}:${afCount}`;
  }

  if (panelKey === lastPanelKey) {
    return;
  }
  const sameTab = lastPanelTab === activeTab;
  const prevScrollTop = sameTab ? panelScrollEl.scrollTop : 0;
  lastPanelKey = panelKey;
  lastPanelTab = activeTab;

  if (activeTab === 'comms') {
    renderCommsFeed(agentMap);
  } else if (activeTab === 'files') {
    renderFilesList(files);
  } else if (activeTab === 'library') {
    renderLibraryPanel(snapshot.library);
  } else {
    renderInspector(agentMap);
  }

  if (sameTab) {
    panelScrollEl.scrollTop = prevScrollTop;
  } else {
    panelScrollEl.scrollTop = 0;
  }
}

function renderModelBadge(tier?: string): string {
  const t = (tier || '').toLowerCase();
  if (!t) return '';
  if (t === 'flash') return '<span class="model-pill flash" title="Smart tiering: Flash model">FLASH</span>';
  if (t === 'lite' || t === 'flash_lite') return '<span class="model-pill lite" title="Smart tiering: Flash Lite model">LITE</span>';
  if (t === 'pro') return '<span class="model-pill pro" title="Full reasoning: Pro model">PRO</span>';
  if (t === 'full' || t === 'inherit') return '<span class="model-pill full" title="Full reasoning (inherited main model)">FULL</span>';
  return `<span class="model-pill full">${escapeHtml(t.toUpperCase())}</span>`;
}

function getFileProject(f: LabFile): string {
  if (f.project) return f.project;
  const parts = f.path.split('/').filter(Boolean);
  if (parts.length >= 2) return parts[parts.length - 2];
  return 'workspace';
}

function renderFileCard(f: LabFile): string {
  const pillLabel =
    f.ext === '.docx'
      ? 'WORD'
      : f.ext === '.pdf'
        ? 'PDF'
        : f.kind.toUpperCase();
  const openLabel = f.ext === '.docx' ? 'Open in Word' : 'Open';
  const proj = getFileProject(f);
  const locLabel = f.subfolder ? `${proj} / ${f.subfolder}` : proj;
  const isFresh = Boolean(f.mtime && snapshot.server_time && snapshot.server_time - f.mtime < 600);
  return `<div class="file-card" style="--file-accent:${f.accent || '#38BDF8'}">
    <div class="file-top">
      <div class="file-name">${escapeHtml(f.name)}</div>
      <div class="file-pills">
        ${isFresh ? '<span class="file-new-badge">NEW</span>' : ''}
        <span class="file-kind-pill ${escapeHtml(f.kind)}">${escapeHtml(pillLabel)}</span>
      </div>
    </div>
    <div class="file-meta">
      <button class="inline-agent-btn" type="button" data-inspect-agent="${escapeHtml(f.agent_id)}" style="color:${f.accent || '#38BDF8'}">${escapeHtml(f.agent_name)}</button>
      <span class="file-project-badge" title="Project folder">${escapeHtml(locLabel)}</span>
      ${f.size ? `<span>· ${formatBytes(f.size)}</span>` : ''}
    </div>
    <div class="file-actions">
      <button class="btn-sm primary" type="button" data-open-path="${escapeHtml(f.path)}">${openLabel}</button>
      <button class="btn-sm" type="button" data-reveal-path="${escapeHtml(f.path)}">Finder</button>
    </div>
  </div>`;
}

function renderFilesList(files: LabFile[]): void {
  if (files.length === 0) {
    panelScrollEl.innerHTML = `
      <div class="empty-state">
        <p>No reports or deliverables recorded yet for this session.</p>
        <p>When your lab generates Word reports (<code>.docx</code>), drafts, figures, or scripts, they will appear here with one-click Open and Finder buttons.</p>
      </div>
    `;
    return;
  }

  // Group projects sorted by most recently updated file (pushing generic scratch bucket last)
  const projMeta = new Map<string, { count: number; latest: number }>();
  for (const f of files) {
    const p = getFileProject(f);
    const cur = projMeta.get(p) || { count: 0, latest: 0 };
    cur.count += 1;
    cur.latest = Math.max(cur.latest, f.mtime || 0);
    projMeta.set(p, cur);
  }
  const projects = Array.from(projMeta.entries()).sort((a, b) => {
    if (a[0] === 'session-scratch' && b[0] !== 'session-scratch') return 1;
    if (b[0] === 'session-scratch' && a[0] !== 'session-scratch') return -1;
    return b[1].latest - a[1].latest;
  });

  if (selectedProjectFilter !== 'all' && !projMeta.has(selectedProjectFilter)) {
    selectedProjectFilter = 'all';
  }

  const visibleFiles =
    selectedProjectFilter === 'all'
      ? files
      : files.filter((f) => getFileProject(f) === selectedProjectFilter);

  const filterBar =
    projects.length > 1
      ? `<div class="project-filter-bar" role="tablist" aria-label="Filter files by project">
          <button class="project-pill ${selectedProjectFilter === 'all' ? 'active' : ''}" type="button" data-project-filter="all">
            All (${files.length})
          </button>
          ${projects
            .map(
              ([proj, info]) =>
                `<button class="project-pill ${selectedProjectFilter === proj ? 'active' : ''}" type="button" data-project-filter="${escapeHtml(proj)}" title="Show files in ${escapeHtml(proj)}">
                  ${escapeHtml(proj)} (${info.count})
                </button>`,
            )
            .join('')}
        </div>`
      : '';

  tabMetaEl.textContent =
    selectedProjectFilter === 'all'
      ? `${files.length} files`
      : `${visibleFiles.length}/${files.length} files`;

  panelScrollEl.innerHTML = `${filterBar}${visibleFiles.map((f) => renderFileCard(f)).join('')}`;
}

async function copyCitationText(text: string, label: string): Promise<void> {
  try {
    await navigator.clipboard.writeText(text);
    showToast(`Copied ${label} citation`);
  } catch {
    // Fallback textarea copy inside sandboxed iframes
    const ta = document.createElement('textarea');
    ta.value = text;
    ta.style.position = 'fixed';
    ta.style.opacity = '0';
    document.body.appendChild(ta);
    ta.select();
    try {
      document.execCommand('copy');
      showToast(`Copied ${label} citation`);
    } catch {
      showToast('Could not copy to clipboard');
    }
    document.body.removeChild(ta);
  }
}

function getEntryWebUrl(e: LibraryEntry): string {
  if (e.web_url) return e.web_url;
  if (e.doi) return `https://doi.org/${e.doi}`;
  if (e.pmid) return `https://pubmed.ncbi.nlm.nih.gov/${e.pmid}/`;
  if (e.url && /^https?:\/\//i.test(e.url)) return e.url;
  return '';
}

async function openLibraryUrl(url: string): Promise<void> {
  if (!url) return;
  if (!connectedToHost) {
    window.open(url, '_blank', 'noopener,noreferrer');
    showToast('Opened reference in browser');
    return;
  }
  try {
    const res = await app.callServerTool({
      name: 'open_library_url',
      arguments: { url },
    });
    const sc = res?.structuredContent as { ok?: boolean; error?: string } | undefined;
    if (sc?.ok) {
      showToast('Opened reference in browser');
      return;
    }
    showToast(sc?.error || 'Could not open reference URL');
  } catch {
    try {
      await app.openLink({ url });
      showToast('Opened reference in browser');
    } catch {
      showToast('Restart Brummie Lab MCP server to enable browser links');
    }
  }
}

function renderLibraryCard(e: LibraryEntry): string {
  const firstAuth = e.authors.length
    ? e.authors.length > 2
      ? `${e.authors[0]} et al.`
      : e.authors.join(' & ')
    : 'Unknown author';
  const tags = [...(e.projects || []), ...(e.tags || [])];
  const tagsHtml = tags.length
    ? `<div class="lib-tags">${tags
        .slice(0, 6)
        .map((t) => `<span class="lib-tag">${escapeHtml(t)}</span>`)
        .join('')}</div>`
    : '';
  const badge = e.verified
    ? '<span class="lib-badge verified">VERIFIED</span>'
    : '<span class="lib-badge unverified">CHECK</span>';
  const webUrl = getEntryWebUrl(e);
  const titleHtml = webUrl
    ? `<button class="lib-title-btn" type="button" data-open-url="${escapeHtml(webUrl)}" title="Open in browser: ${escapeHtml(webUrl)}">${escapeHtml(e.title)}</button>`
    : `<div class="lib-title">${escapeHtml(e.title)}</div>`;
  return `<div class="lib-card">
    <div class="lib-card-top">
      ${titleHtml}
      ${badge}
    </div>
    <div class="lib-meta">
      <span>${escapeHtml(firstAuth)}</span>
      ${e.year ? `<span>· ${escapeHtml(e.year)}</span>` : ''}
      ${e.journal ? `<span>· <em>${escapeHtml(e.journal)}</em></span>` : ''}
      <span class="lib-citekey">@${escapeHtml(e.citekey)}</span>
    </div>
    ${e.notes ? `<div class="lib-notes">${escapeHtml(e.notes)}</div>` : ''}
    ${tagsHtml}
    <div class="file-actions">
      ${webUrl ? `<button class="btn-sm primary" type="button" data-open-url="${escapeHtml(webUrl)}">Open in Browser</button>` : ''}
      <button class="btn-sm ${webUrl ? '' : 'primary'}" type="button" data-copy-vancouver="${escapeHtml(e.citekey)}">Copy Vancouver</button>
      <button class="btn-sm" type="button" data-copy-apa="${escapeHtml(e.citekey)}">Copy APA</button>
      ${e.pdf_path ? `<button class="btn-sm" type="button" data-open-path="${escapeHtml(e.pdf_path)}">Open PDF</button>` : ''}
    </div>
  </div>`;
}

function renderLibraryPanel(lib?: LabLibrarySnapshot): void {
  const entries = lib?.entries || [];
  if (entries.length === 0) {
    panelScrollEl.innerHTML = `
      <div class="empty-state">
        <p><strong>Your shared Lab Reference Library is ready.</strong></p>
        <p>Export your Mendeley library as <code>.ris</code> or <code>.bib</code> and ask the <strong>Lab Administrator</strong> to import, tag, and verify it into <code>~/.gemini/brummie-lab-library/</code>.</p>
        <p>Every specialist in the lab will then search and cite verified papers from this bookshelf automatically.</p>
      </div>
    `;
    return;
  }

  const allFacets = Array.from(new Set([...(lib?.projects || []), ...(lib?.tags || [])])).slice(0, 12);
  if (libraryTagFilter !== 'all' && !allFacets.includes(libraryTagFilter)) {
    libraryTagFilter = 'all';
  }

  const q = librarySearchQuery.trim().toLowerCase();
  const filtered = entries.filter((e) => {
    if (libraryVerifiedOnly && !e.verified) return false;
    if (
      libraryTagFilter !== 'all' &&
      !(e.projects || []).includes(libraryTagFilter) &&
      !(e.tags || []).includes(libraryTagFilter)
    ) {
      return false;
    }
    if (q) {
      const hay = `${e.citekey} ${e.title} ${e.authors.join(' ')} ${e.journal} ${e.year} ${e.doi} ${e.notes} ${(e.tags || []).join(' ')} ${(e.projects || []).join(' ')}`.toLowerCase();
      return q.split(/\s+/).every((tok) => hay.includes(tok));
    }
    return true;
  });

  const facetBar = `
    <div class="lib-controls">
      <input class="lib-search-input" id="lib-search-input" type="search" placeholder="Search title, author, tag, @citekey…" value="${escapeHtml(librarySearchQuery)}" />
      <div class="project-filter-bar">
        <button class="project-pill ${libraryTagFilter === 'all' && !libraryVerifiedOnly ? 'active' : ''}" type="button" data-lib-tag="all">All (${entries.length})</button>
        <button class="project-pill ${libraryVerifiedOnly ? 'active' : ''}" type="button" data-lib-verified="toggle">Verified (${lib?.verified || 0})</button>
        ${allFacets
          .map(
            (t) =>
              `<button class="project-pill ${libraryTagFilter === t ? 'active' : ''}" type="button" data-lib-tag="${escapeHtml(t)}">${escapeHtml(t)}</button>`,
          )
          .join('')}
      </div>
    </div>
  `;

  const shown = filtered.slice(0, libraryVisibleLimit);
  const moreBtnHtml =
    filtered.length > shown.length
      ? `<div class="file-actions" style="justify-content:center;padding:6px 0 10px">
          <button class="btn-sm primary" type="button" data-lib-more="100">Load 100 more (${shown.length} of ${filtered.length})</button>
          <button class="btn-sm" type="button" data-lib-more="all">Show all</button>
        </div>`
      : '';

  const bodyHtml =
    shown.length > 0
      ? `${shown.map((e) => renderLibraryCard(e)).join('')}${moreBtnHtml}`
      : `<div class="empty-state"><p>No references match that filter.</p></div>`;

  // Preserve search focus & cursor if user is actively typing
  const hadFocus = document.activeElement?.id === 'lib-search-input';
  const selStart = hadFocus ? (document.activeElement as HTMLInputElement).selectionStart : null;

  panelScrollEl.innerHTML = `${facetBar}${bodyHtml}`;
  tabMetaEl.textContent = `${filtered.length}/${entries.length} refs`;

  const input = document.getElementById('lib-search-input') as HTMLInputElement | null;
  if (input) {
    input.addEventListener('input', () => {
      librarySearchQuery = input.value;
      libraryVisibleLimit = 80;
      lastPanelKey = '';
      renderChrome();
    });
    if (hadFocus) {
      input.focus();
      if (selStart !== null) input.setSelectionRange(selStart, selStart);
    }
  }
}

function formatRouteName(
  agentMap: Map<string, LabAgent>,
  deskId: string,
  roleLabel?: string,
): string {
  const ag = agentMap.get(deskId);
  const full = ag?.name || deskId;
  if (
    roleLabel &&
    roleLabel.toLowerCase() !== full.toLowerCase() &&
    roleLabel.toLowerCase() !== (ag?.short || '').toLowerCase() &&
    roleLabel.toLowerCase() !== deskId.toLowerCase()
  ) {
    return `${full} (${roleLabel})`;
  }
  return full;
}

function renderCommsFeed(agentMap: Map<string, LabAgent>): void {
  if (snapshot.messages.length === 0) {
    panelScrollEl.innerHTML = `
      <div class="empty-state">
        <p>No subagent communications recorded yet for this session.</p>
        <p>Ask the PI to delegate to your specialists (e.g. Economist, Statistician, Peer Reviewer) or click <strong>Demo</strong> above to watch the lab in action.</p>
      </div>
    `;
    return;
  }

  const ordered = [...snapshot.messages].reverse();
  panelScrollEl.innerHTML = ordered
    .map((m) => {
      const src = agentMap.get(m.from);
      const accent = src?.accent || '#38BDF8';
      const fromName = formatRouteName(agentMap, m.from, m.from_label);
      const toName = formatRouteName(agentMap, m.to, m.to_label);
      const kindLabel =
        m.kind === 'library'
          ? 'Library'
          : m.kind === 'delegate'
            ? 'Brief'
            : m.kind === 'reply'
              ? 'Report'
              : 'Msg';
      const tierHtml = renderModelBadge(m.model_tier);
      const fromHtml =
        m.from === 'library'
          ? `<button class="inline-agent-btn" type="button" data-open-library="1" style="color:#14B8A6">Lab Library</button>`
          : `<button class="inline-agent-btn" type="button" data-inspect-agent="${escapeHtml(m.from)}" style="color:${accent}">${escapeHtml(fromName)}</button>`;
      const toHtml =
        m.to === 'library'
          ? `<button class="inline-agent-btn" type="button" data-open-library="1" style="color:#14B8A6">Lab Library</button>`
          : `<button class="inline-agent-btn" type="button" data-inspect-agent="${escapeHtml(m.to)}">${escapeHtml(toName)}</button>`;
      return `<div class="comm-card" style="--comm-accent:${m.kind === 'library' ? '#14B8A6' : accent}">
        <div class="comm-head">
          <span class="comm-route">
            ${fromHtml}
            <span>→</span>
            ${toHtml}
            <span class="comm-tag">${kindLabel}</span>
            ${tierHtml}
          </span>
          <span class="comm-time">${formatTime(m.ts)}</span>
        </div>
        <div class="comm-body">${escapeHtml(m.text || '(no text)')}</div>
      </div>`;
    })
    .join('');
}

function renderInspector(agentMap: Map<string, LabAgent>): void {
  const ag = agentMap.get(selectedAgentId) || snapshot.agents[0];
  if (!ag) return;

  const related = snapshot.messages
    .filter((m) => m.from === ag.id || m.to === ag.id)
    .slice(-12)
    .reverse();

  const statusBadgeColor =
    ag.status === 'working'
      ? ag.accent
      : ag.status === 'done'
        ? '#10B981'
        : '#64748b';

  const skillsHtml =
    ag.skills && ag.skills.length > 0
      ? `<div>
          <div class="inspector-section-label">Active SOP Skills</div>
          <div class="skill-pills">${ag.skills
            .map((s) => `<span class="skill-pill">${escapeHtml(s)}</span>`)
            .join('')}</div>
        </div>`
      : '';

  const toolsHtml = ag.tools_used.length
    ? `<div class="tool-pills">${ag.tools_used
        .map((t) => `<span class="tool-pill">${escapeHtml(t)}</span>`)
        .join('')}</div>`
    : `<div class="inspector-spec">No recent tool calls</div>`;

  const msgsHtml = related.length
    ? related
        .map((m) => {
          const fromName = agentMap.get(m.from)?.short || m.from;
          const toName = agentMap.get(m.to)?.short || m.to;
          const tierHtml = renderModelBadge(m.model_tier);
          return `<div class="comm-card" style="--comm-accent:${ag.accent}">
            <div class="comm-head">
              <span class="comm-route">
                <button class="inline-agent-btn" type="button" data-inspect-agent="${escapeHtml(m.from)}">${escapeHtml(fromName)}</button>
                <span>→</span>
                <button class="inline-agent-btn" type="button" data-inspect-agent="${escapeHtml(m.to)}">${escapeHtml(toName)}</button>
                ${tierHtml}
              </span>
              <span class="comm-time">${formatTime(m.ts)}</span>
            </div>
            <div class="comm-body">${escapeHtml(m.text)}</div>
          </div>`;
        })
        .join('')
    : `<div class="inspector-spec">No direct messages logged for ${escapeHtml(ag.name)} yet.</div>`;

  const agentFiles = (snapshot.files || []).filter((f) => f.agent_id === ag.id);
  const filesHtml = agentFiles.length
    ? `<div class="inspector-section-label" style="margin-top:4px">Desk Deliverables (${agentFiles.length})</div>
       ${agentFiles.map((f) => renderFileCard(f)).join('')}`
    : '';

  const tierBadge = renderModelBadge(ag.model_tier);
  const wingBadge = ag.wing ? `<span class="wing-badge">${escapeHtml(ag.wing)}</span>` : '';

  panelScrollEl.innerHTML = `
    <div class="inspector-card" style="--inspector-accent:${ag.accent}">
      <div class="inspector-top">
        <div>
          <div class="inspector-name" style="color:${ag.accent}">${escapeHtml(ag.name)}</div>
          <div class="inspector-badges">${wingBadge}${tierBadge}</div>
          <div class="inspector-spec">${escapeHtml(ag.specialty)}</div>
        </div>
        <span class="status-pill" style="border-color:${statusBadgeColor}">
          <span class="status-dot" style="background:${statusBadgeColor}"></span>
          <span>${escapeHtml(ag.status.toUpperCase())}</span>
        </span>
      </div>
      ${skillsHtml}
      <div>
        <div class="inspector-section-label">Current Activity</div>
        <div>${escapeHtml(ag.activity || 'Idle')}</div>
      </div>
      ${
        ag.current_task
          ? `<div>
              <div class="inspector-section-label">Active Brief</div>
              <div class="comm-body">${escapeHtml(ag.current_task)}</div>
            </div>`
          : ''
      }
      <div>
        <div class="inspector-section-label">Recent Actions</div>
        ${toolsHtml}
      </div>
    </div>
    ${filesHtml}
    <div class="inspector-section-label" style="margin-top:4px">Recent Handoffs & Comms (${related.length})</div>
    ${msgsHtml}
  `;
}

// Canvas interactions
canvasEl.addEventListener('mousemove', (ev) => {
  const overCat = renderer.isCatAtClientPoint(ev.clientX, ev.clientY);
  const overLib = !overCat && renderer.isLibraryAtClientPoint(ev.clientX, ev.clientY);
  const hit = overCat || overLib ? null : renderer.getAgentAtClientPoint(ev.clientX, ev.clientY);
  libraryHovered = overLib;
  hoveredAgentId = hit;
  canvasEl.style.cursor = overCat || overLib || hit ? 'pointer' : 'default';
});

canvasEl.addEventListener('mouseleave', () => {
  hoveredAgentId = null;
  libraryHovered = false;
});

canvasEl.addEventListener('click', (ev) => {
  if (renderer.isCatAtClientPoint(ev.clientX, ev.clientY)) {
    const purr = renderer.petCat(performance.now());
    showToast(`Lab cat: ${purr}`);
    return;
  }
  if (renderer.isLibraryAtClientPoint(ev.clientX, ev.clientY)) {
    activeTab = 'library';
    renderChrome();
    return;
  }
  const hit = renderer.getAgentAtClientPoint(ev.clientX, ev.clientY);
  if (hit) {
    selectedAgentId = hit;
    activeTab = 'inspector';
    renderChrome();
  }
});

rosterStripEl.addEventListener('click', (ev) => {
  const btn = (ev.target as HTMLElement).closest<HTMLButtonElement>('[data-agent]');
  if (!btn) return;
  const id = btn.dataset.agent;
  if (id) {
    selectedAgentId = id;
    activeTab = 'inspector';
    renderChrome();
  }
});

tabCommsBtn.addEventListener('click', () => {
  activeTab = 'comms';
  renderChrome();
});

tabFilesBtn.addEventListener('click', () => {
  activeTab = 'files';
  renderChrome();
});

tabLibraryBtn.addEventListener('click', () => {
  activeTab = 'library';
  renderChrome();
});

tabInspectorBtn.addEventListener('click', () => {
  activeTab = 'inspector';
  renderChrome();
});

panelScrollEl.addEventListener('click', (ev) => {
  const openLibBtn = (ev.target as HTMLElement).closest<HTMLButtonElement>('[data-open-library]');
  if (openLibBtn) {
    activeTab = 'library';
    renderChrome();
    return;
  }
  const libMoreBtn = (ev.target as HTMLElement).closest<HTMLButtonElement>('[data-lib-more]');
  if (libMoreBtn?.dataset.libMore) {
    libraryVisibleLimit =
      libMoreBtn.dataset.libMore === 'all' ? 5000 : libraryVisibleLimit + 100;
    lastPanelKey = '';
    renderChrome();
    return;
  }
  const libTagBtn = (ev.target as HTMLElement).closest<HTMLButtonElement>('[data-lib-tag]');
  if (libTagBtn?.dataset.libTag) {
    libraryTagFilter = libTagBtn.dataset.libTag;
    libraryVisibleLimit = 80;
    if (libraryTagFilter === 'all') libraryVerifiedOnly = false;
    lastPanelKey = '';
    panelScrollEl.scrollTop = 0;
    renderChrome();
    return;
  }
  const libVerBtn = (ev.target as HTMLElement).closest<HTMLButtonElement>('[data-lib-verified]');
  if (libVerBtn) {
    libraryVerifiedOnly = !libraryVerifiedOnly;
    libraryVisibleLimit = 80;
    lastPanelKey = '';
    panelScrollEl.scrollTop = 0;
    renderChrome();
    return;
  }
  const openUrlBtn = (ev.target as HTMLElement).closest<HTMLButtonElement>('[data-open-url]');
  if (openUrlBtn?.dataset.openUrl) {
    void openLibraryUrl(openUrlBtn.dataset.openUrl);
    return;
  }
  const copyVancBtn = (ev.target as HTMLElement).closest<HTMLButtonElement>('[data-copy-vancouver]');
  if (copyVancBtn?.dataset.copyVancouver) {
    const entry = (snapshot.library?.entries || []).find((e) => e.citekey === copyVancBtn.dataset.copyVancouver);
    if (entry) void copyCitationText(entry.vancouver, 'Vancouver');
    return;
  }
  const copyApaBtn = (ev.target as HTMLElement).closest<HTMLButtonElement>('[data-copy-apa]');
  if (copyApaBtn?.dataset.copyApa) {
    const entry = (snapshot.library?.entries || []).find((e) => e.citekey === copyApaBtn.dataset.copyApa);
    if (entry) void copyCitationText(entry.apa, 'APA');
    return;
  }
  const filterBtn = (ev.target as HTMLElement).closest<HTMLButtonElement>('[data-project-filter]');
  if (filterBtn?.dataset.projectFilter) {
    selectedProjectFilter = filterBtn.dataset.projectFilter;
    renderChrome();
    return;
  }
  const inspectBtn = (ev.target as HTMLElement).closest<HTMLButtonElement>('[data-inspect-agent]');
  if (inspectBtn?.dataset.inspectAgent) {
    selectedAgentId = inspectBtn.dataset.inspectAgent;
    activeTab = 'inspector';
    renderChrome();
    return;
  }
  const openBtn = (ev.target as HTMLElement).closest<HTMLButtonElement>('[data-open-path]');
  if (openBtn?.dataset.openPath) {
    void openLabDeliverable(openBtn.dataset.openPath, false);
    return;
  }
  const revealBtn = (ev.target as HTMLElement).closest<HTMLButtonElement>('[data-reveal-path]');
  if (revealBtn?.dataset.revealPath) {
    void openLabDeliverable(revealBtn.dataset.revealPath, true);
  }
});

sessionSelectEl.addEventListener('change', () => {
  selectedSessionId = sessionSelectEl.value || null;
  seenMessageIds.clear();
  void pollServer(false);
});

function stopReplay(restoreLive: boolean): void {
  for (const t of replayTimers) {
    window.clearTimeout(t);
  }
  replayTimers = [];
  replayRunning = false;
  replayStepText = '';
  if (restoreLive) {
    seenMessageIds.clear();
    packets.length = 0;
    bubbles.length = 0;
    applySnapshot(structuredClone(liveSnapshot), false);
  }
}

function extractLatestRunMessages(allMsgs: LabMessage[]): LabMessage[] {
  if (allMsgs.length <= 1) return allMsgs;
  // Split runs on idle gaps > 10 minutes so multi-task chats replay the most recent run cleanly
  let startIdx = 0;
  for (let i = allMsgs.length - 1; i > 0; i--) {
    const gap = (allMsgs[i].ts || 0) - (allMsgs[i - 1].ts || 0);
    if (gap > 600) {
      startIdx = i;
      break;
    }
  }
  return allMsgs.slice(startIdx);
}

function startReplay(): void {
  const normalizedLive = normalizeSnapshot(liveSnapshot);
  const sourceMsgs = extractLatestRunMessages(normalizedLive.messages);
  if (sourceMsgs.length === 0) return;

  if (demo.isRunning()) {
    demo.stop();
    demoBtn.classList.remove('active');
    demoBtn.textContent = 'Demo';
  }
  stopReplay(false);

  replayRunning = true;
  seenMessageIds.clear();
  packets.length = 0;
  bubbles.length = 0;

  const base = createIdleSnapshot();
  base.active_session_id = normalizedLive.active_session_id;
  base.session_title = normalizedLive.session_title;
  base.active_focus = `Replaying latest run (${sourceMsgs.length} communications)…`;
  base.sessions = structuredClone(normalizedLive.sessions);

  const total = sourceMsgs.length;
  const stepMs = total > 24 ? 650 : total > 12 ? 850 : 1050;
  const workingDesks = new Set<string>();

  replayStepText = `REPLAY 0/${total}`;
  applySnapshot(structuredClone(base), false);

  sourceMsgs.forEach((msg, index) => {
    const tId = window.setTimeout(() => {
      if (!replayRunning) return;
      const src = base.agents.find((a) => a.id === msg.from);
      const dst = base.agents.find((a) => a.id === msg.to);
      if (src) {
        src.message_count++;
        src.last_ts = msg.ts;
        if (msg.from_label) src.role = msg.from_label;
        if (msg.kind === 'reply' && src.id !== 'pi') {
          src.status = 'done';
          src.activity = `${src.role}: reported back`;
          workingDesks.delete(src.id);
        } else {
          src.status = 'working';
          src.activity = msg.kind === 'delegate' ? `Briefing ${msg.to_label || msg.to}` : 'Messaging peer';
        }
      }
      if (dst) {
        dst.message_count++;
        dst.last_ts = msg.ts;
        if (msg.to_label && dst.id !== 'pi') dst.role = msg.to_label;
        if (msg.kind === 'delegate' || (msg.kind === 'message' && dst.id !== 'pi')) {
          dst.status = 'working';
          dst.current_task = msg.text;
          dst.activity = msg.to_label ? `${msg.to_label}: working…` : 'Working on brief…';
          workingDesks.add(dst.id);
        } else if (dst.id === 'pi') {
          dst.status = 'working';
          dst.activity = 'Reviewing report…';
        }
      }

      base.messages.push(msg);
      base.stats.active_specialists = base.agents.filter(
        (a) => a.id !== 'pi' && a.status === 'working',
      ).length;
      base.stats.completed_specialists = base.agents.filter(
        (a) => a.id !== 'pi' && a.status === 'done',
      ).length;
      base.stats.total_messages = base.messages.length;
      replayStepText = `REPLAY ${index + 1}/${total}`;
      applySnapshot(structuredClone(base), true);
    }, 250 + index * stepMs);
    replayTimers.push(tId);
  });

  const endTimer = window.setTimeout(() => {
    if (!replayRunning) return;
    for (const a of base.agents) {
      if (a.status === 'working') {
        a.status = a.id === 'pi' ? 'idle' : 'done';
        a.activity = a.id === 'pi' ? 'Replay complete' : 'Completed';
      }
    }
    base.active_focus = `Replay finished (${total} communications)`;
    replayStepText = 'REPLAY DONE';
    applySnapshot(structuredClone(base), false);

    const restoreTimer = window.setTimeout(() => {
      if (replayRunning) stopReplay(true);
    }, 3200);
    replayTimers.push(restoreTimer);
  }, 450 + total * stepMs);
  replayTimers.push(endTimer);
}

replayBtn.addEventListener('click', () => {
  if (replayRunning) {
    stopReplay(true);
  } else {
    startReplay();
  }
});

demoBtn.addEventListener('click', () => {
  if (replayRunning) {
    stopReplay(false);
  }
  if (demo.isRunning()) {
    demo.stop();
    demoBtn.classList.remove('active');
    demoBtn.textContent = 'Demo';
    seenMessageIds.clear();
    applySnapshot(structuredClone(liveSnapshot), false);
    void pollServer(false);
  } else {
    demoBtn.classList.add('active');
    demoBtn.textContent = 'Stop Demo';
    seenMessageIds.clear();
    packets.length = 0;
    bubbles.length = 0;
    demo.start((demoSnap, newMsg) => {
      if (newMsg) {
        applySnapshot(demoSnap, true);
      } else {
        seenMessageIds.clear();
        applySnapshot(demoSnap, false);
      }
    });
  }
});

// Animation Loop (60fps)
function tick(nowMs: number): void {
  const agentMap = getAgentMap(snapshot);

  // Advance flying packets
  for (let i = packets.length - 1; i >= 0; i--) {
    const p = packets[i];
    p.progress = Math.min(1, (nowMs - p.startedAt) / p.durationMs);
    if (p.progress >= 1) {
      packets.splice(i, 1);
      ripples.push({
        agentId: p.toId,
        color: p.color,
        startedAt: nowMs,
        durationMs: 700,
      });
      const receiver = agentMap.get(p.toId);
      if (receiver) {
        bubbles.push({
          agentId: p.toId,
          text: receiver.activity || 'Received!',
          color: receiver.accent,
          expiresAt: nowMs + 2800,
        });
      }
    }
  }

  // Prune expired ripples, sparkles & bubbles
  for (let i = ripples.length - 1; i >= 0; i--) {
    if (nowMs - ripples[i].startedAt >= ripples[i].durationMs) {
      ripples.splice(i, 1);
    }
  }
  for (let i = sparkles.length - 1; i >= 0; i--) {
    if (nowMs - sparkles[i].startedAt >= sparkles[i].durationMs) {
      sparkles.splice(i, 1);
    }
  }
  for (let i = bubbles.length - 1; i >= 0; i--) {
    if (bubbles[i].expiresAt <= nowMs) {
      bubbles.splice(i, 1);
    }
  }

  renderer.render(
    {
      agents: agentMap,
      packets,
      ripples,
      sparkles,
      bubbles,
      selectedId: selectedAgentId,
      hoveredId: hoveredAgentId,
      libraryCount: snapshot.library?.total || 0,
      libraryHovered,
      libraryActive: activeTab === 'library',
      lightMode,
    },
    nowMs,
  );

  requestAnimationFrame(tick);
}
requestAnimationFrame(tick);

// --- MCP Apps Host Connection ---
const app = new App({ name: 'Brummie Researcher Lab', version: '1.6.1' }, {});

function applyHostContext(ctx: ReturnType<App['getHostContext']>): void {
  if (!ctx) return;
  if (ctx.theme) {
    applyDocumentTheme(ctx.theme);
    lightMode = ctx.theme === 'light';
  }
  if (ctx.styles?.variables) {
    applyHostStyleVariables(ctx.styles.variables);
  }
}

app.ontoolinput = () => {
  // Keep canvas live while waiting for result
};

app.ontoolresult = (result) => {
  const sc = result?.structuredContent as LabSnapshot | undefined;
  if (sc && Array.isArray(sc.agents)) {
    liveSnapshot = structuredClone(sc);
    if (!demo.isRunning() && !replayRunning) {
      const isInitial = seenMessageIds.size === 0;
      applySnapshot(sc, !isInitial);
    }
  }
};

app.onhostcontextchanged = (ctx) => {
  applyHostContext(ctx);
};

async function pollServer(animateNew: boolean): Promise<void> {
  if (!connectedToHost || pollInFlight || demo.isRunning() || replayRunning) return;
  pollInFlight = true;
  try {
    const res = await app.callServerTool({
      name: 'get_lab_state',
      arguments: selectedSessionId ? { session_id: selectedSessionId } : {},
    });
    const sc = res?.structuredContent as LabSnapshot | undefined;
    if (sc && Array.isArray(sc.agents)) {
      liveSnapshot = structuredClone(sc);
      if (!demo.isRunning() && !replayRunning) {
        applySnapshot(sc, animateNew);
      }
    }
  } catch {
    // Transient poll errors are ignored cleanly
  } finally {
    pollInFlight = false;
  }
}

clearBtn.addEventListener('click', async () => {
  if (demo.isRunning() || replayRunning) return;
  if (!connectedToHost) return;
  try {
    const res = await app.callServerTool({ name: 'clear_lab_log', arguments: {} });
    const sc = res?.structuredContent as LabSnapshot | undefined;
    seenMessageIds.clear();
    packets.length = 0;
    bubbles.length = 0;
    if (sc && Array.isArray(sc.agents)) {
      liveSnapshot = structuredClone(sc);
      applySnapshot(sc, false);
    }
  } catch {
    // Ignore
  }
});

async function bootstrap(): Promise<void> {
  renderChrome();
  try {
    await app.connect();
    connectedToHost = true;
    applyHostContext(app.getHostContext());
    const caps = app.getHostCapabilities();
    if (caps?.serverTools) {
      await pollServer(false);
      window.setInterval(() => {
        void pollServer(true);
      }, 1200);
    }
  } catch {
    // Standalone browser preview fallback
    connectedToHost = false;
  }
}

void bootstrap();
