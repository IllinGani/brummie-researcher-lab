import type {
  AnimatedPacket,
  ArrivalRipple,
  CompletionSparkle,
  LabAgent,
  SpeechBubble,
} from './types';

export const VIRTUAL_W = 512;
export const VIRTUAL_H = 316;

interface StationLayout {
  id: string;
  x: number;
  y: number;
  skin: string;
  hair: string;
  hairStyle: 'short' | 'bun' | 'curly' | 'parted' | 'bob' | 'spiky';
  glasses?: boolean;
  headset?: boolean;
  labelLines: string[];
  prop:
    | 'pi'
    | 'redpen'
    | 'docx'
    | 'clipboard'
    | 'sticky'
    | 'palette'
    | 'ppie'
    | 'phreview'
    | 'did'
    | 'quantstats'
    | 'mixed';
}

/**
 * Spatial adjacency layout:
 * - Top Publishing & Governance cluster: Peer Reviewer #2, Academic Editor, Lab Administrator
 * - Right Community & Triangulation cluster: Qualitative Researcher, PPIE Officer (adjacent to
 *   Lab Administrator, Qualitative, Mixed Methods, and Quantitative & Statistician), Mixed Methods Researcher
 * - Bottom Empirical & Policy cluster: Public Health & Systematic Reviewer, Economist (next to Quant),
 *   Quantitative & Statistician (between Economist & Mixed Methods, adjacent to PPIE), Mixed Methods Researcher
 * - Left Visualisation hub: Scientific Figure Designer (bridging Empirical/Policy & Publishing)
 */
export const STATIONS: Record<string, StationLayout> = {
  pi: {
    id: 'pi',
    x: 256,
    y: 158,
    skin: '#D69E72',
    hair: '#1E293B',
    hairStyle: 'short',
    labelLines: ['Principal Investigator'],
    prop: 'pi',
  },
  // --- Top Wing ---
  'peer-reviewer': {
    id: 'peer-reviewer',
    x: 72,
    y: 86,
    skin: '#ECC4A0',
    hair: '#64748B',
    hairStyle: 'parted',
    glasses: true,
    labelLines: ['Peer Reviewer #2'],
    prop: 'redpen',
  },
  'academic-editor': {
    id: 'academic-editor',
    x: 192,
    y: 80,
    skin: '#D69E72',
    hair: '#3F2718',
    hairStyle: 'bun',
    labelLines: ['Academic Editor'],
    prop: 'docx',
  },
  'lab-administrator': {
    id: 'lab-administrator',
    x: 320,
    y: 80,
    skin: '#F1C29B',
    hair: '#4B3621',
    hairStyle: 'bun',
    glasses: true,
    labelLines: ['Lab Administrator'],
    prop: 'clipboard',
  },
  'qualitative-researcher': {
    id: 'qualitative-researcher',
    x: 440,
    y: 86,
    skin: '#E0AC84',
    hair: '#312E81',
    hairStyle: 'bob',
    headset: true,
    labelLines: ['Qualitative', 'Researcher'],
    prop: 'sticky',
  },
  // --- Middle Flanks ---
  'scientific-figure-designer': {
    id: 'scientific-figure-designer',
    x: 72,
    y: 164,
    skin: '#A5694F',
    hair: '#4C1D95',
    hairStyle: 'curly',
    labelLines: ['Scientific Figure', 'Designer'],
    prop: 'palette',
  },
  'ppie-officer': {
    id: 'ppie-officer',
    x: 440,
    y: 164,
    skin: '#C98A5B',
    hair: '#1C1917',
    hairStyle: 'curly',
    labelLines: ['PPIE Officer'],
    prop: 'ppie',
  },
  // --- Bottom Wing ---
  'public-health-reviewer': {
    id: 'public-health-reviewer',
    x: 72,
    y: 244,
    skin: '#8D5524',
    hair: '#111827',
    hairStyle: 'curly',
    glasses: true,
    labelLines: ['Public Health &', 'Systematic Reviewer'],
    prop: 'phreview',
  },
  economist: {
    id: 'economist',
    x: 192,
    y: 250,
    skin: '#C68642',
    hair: '#1F2937',
    hairStyle: 'short',
    glasses: true,
    labelLines: ['Economist'],
    prop: 'did',
  },
  'quantitative-statistician': {
    id: 'quantitative-statistician',
    x: 320,
    y: 250,
    skin: '#F3CFAF',
    hair: '#78350F',
    hairStyle: 'spiky',
    glasses: true,
    labelLines: ['Quantitative &', 'Statistician'],
    prop: 'quantstats',
  },
  'mixed-methods-researcher': {
    id: 'mixed-methods-researcher',
    x: 440,
    y: 244,
    skin: '#F1C29B',
    hair: '#1E293B',
    hairStyle: 'parted',
    headset: true,
    labelLines: ['Mixed Methods', 'Researcher'],
    prop: 'mixed',
  },
};

export interface RenderState {
  agents: Map<string, LabAgent>;
  packets: AnimatedPacket[];
  ripples: ArrivalRipple[];
  sparkles: CompletionSparkle[];
  bubbles: SpeechBubble[];
  selectedId: string | null;
  hoveredId: string | null;
  libraryCount: number;
  libraryHovered: boolean;
  libraryActive: boolean;
  lightMode: boolean;
}

const LIBRARY_BOX = { x: 348, y: 7, w: 56, h: 36 };
const LIBRARY_ANCHOR = { x: 376, y: 26 };

interface CatWaypoint {
  x: number;
  y: number;
  neighbors: number[];
}

// Open hardwood corridor graph looping around the central rug & between all 3 wings
const CAT_WAYPOINTS: CatWaypoint[] = [
  { x: 132, y: 122, neighbors: [1, 3] }, // nw
  { x: 256, y: 118, neighbors: [0, 2] }, // n
  { x: 380, y: 122, neighbors: [1, 4] }, // ne
  { x: 140, y: 166, neighbors: [0, 5, 8] }, // w
  { x: 372, y: 166, neighbors: [2, 7, 9] }, // e
  { x: 134, y: 206, neighbors: [3, 6] }, // sw
  { x: 256, y: 206, neighbors: [5, 7, 8, 9] }, // s
  { x: 378, y: 206, neighbors: [4, 6] }, // se
  { x: 214, y: 184, neighbors: [3, 6] }, // rug-l
  { x: 298, y: 184, neighbors: [4, 6] }, // rug-r
];

const CAT_PURRS = ['Purr~', 'Meow!', '*head bonk*', 'Mrrp!'];

export class PixelLabRenderer {
  private ctx: CanvasRenderingContext2D;
  private offscreen: HTMLCanvasElement;
  private octx: CanvasRenderingContext2D;

  // Animated ginger office cat state
  private catX = 214;
  private catY = 184;
  private catFacing: 1 | -1 = 1;
  private catMode: 'run' | 'sit' | 'zoom' = 'run';
  private catCurrentWp = 8;
  private catTargetWp = 6;
  private catLastMs = 0;
  private catPauseUntilMs = 0;
  private catPetUntilMs = 0;
  private catPetText = 'Purr~';
  private catStride = 0;

  constructor(private canvas: HTMLCanvasElement) {
    const ctx = canvas.getContext('2d');
    if (!ctx) throw new Error('Could not initialize 2D context');
    this.ctx = ctx;

    this.offscreen = document.createElement('canvas');
    this.offscreen.width = VIRTUAL_W;
    this.offscreen.height = VIRTUAL_H;
    const octx = this.offscreen.getContext('2d');
    if (!octx) throw new Error('Could not initialize offscreen 2D context');
    this.octx = octx;
    this.octx.imageSmoothingEnabled = false;
  }

  getAgentAtClientPoint(clientX: number, clientY: number): string | null {
    const rect = this.canvas.getBoundingClientRect();
    if (rect.width === 0 || rect.height === 0) return null;
    const vx = ((clientX - rect.left) / rect.width) * VIRTUAL_W;
    const vy = ((clientY - rect.top) / rect.height) * VIRTUAL_H;

    let bestId: string | null = null;
    let bestDist = 34;
    for (const st of Object.values(STATIONS)) {
      const dx = vx - st.x;
      const dy = vy - st.y;
      const dist = Math.hypot(dx, dy);
      const hitRadius = st.id === 'pi' ? 36 : 30;
      if (dist < hitRadius && dist < bestDist) {
        bestDist = dist;
        bestId = st.id;
      }
    }
    return bestId;
  }

  isLibraryAtClientPoint(clientX: number, clientY: number): boolean {
    const rect = this.canvas.getBoundingClientRect();
    if (rect.width === 0 || rect.height === 0) return false;
    const vx = ((clientX - rect.left) / rect.width) * VIRTUAL_W;
    const vy = ((clientY - rect.top) / rect.height) * VIRTUAL_H;
    return (
      vx >= LIBRARY_BOX.x - 4 &&
      vx <= LIBRARY_BOX.x + LIBRARY_BOX.w + 4 &&
      vy >= LIBRARY_BOX.y - 2 &&
      vy <= LIBRARY_BOX.y + LIBRARY_BOX.h + 4
    );
  }

  isCatAtClientPoint(clientX: number, clientY: number): boolean {
    const rect = this.canvas.getBoundingClientRect();
    if (rect.width === 0 || rect.height === 0) return false;
    const vx = ((clientX - rect.left) / rect.width) * VIRTUAL_W;
    const vy = ((clientY - rect.top) / rect.height) * VIRTUAL_H;
    return Math.hypot(vx - this.catX, vy - (this.catY - 4)) < 15;
  }

  petCat(nowMs: number): string {
    const msg = CAT_PURRS[Math.floor(Math.random() * CAT_PURRS.length)];
    this.catPetText = msg;
    this.catPetUntilMs = nowMs + 2200;
    // Happy zoomie lap after being petted!
    this.catMode = 'zoom';
    this.catPauseUntilMs = 0;
    const cur = CAT_WAYPOINTS[this.catTargetWp] || CAT_WAYPOINTS[0];
    this.catTargetWp = cur.neighbors[Math.floor(Math.random() * cur.neighbors.length)];
    return msg;
  }

  private updateOfficeCat(state: RenderState, nowMs: number): void {
    if (this.catLastMs === 0) {
      this.catLastMs = nowMs;
      return;
    }
    const dt = Math.min(0.08, Math.max(0, (nowMs - this.catLastMs) / 1000));
    this.catLastMs = nowMs;

    if (this.catMode === 'sit') {
      if (nowMs >= this.catPauseUntilMs) {
        this.pickNextCatTarget(state);
      }
      return;
    }

    const target = CAT_WAYPOINTS[this.catTargetWp] || CAT_WAYPOINTS[0];
    const dx = target.x - this.catX;
    const dy = target.y - this.catY;
    const dist = Math.hypot(dx, dy);
    const speed = this.catMode === 'zoom' ? 76 : 44;

    if (Math.abs(dx) > 1.2) {
      this.catFacing = dx >= 0 ? 1 : -1;
    }

    if (dist <= speed * dt + 0.8) {
      this.catX = target.x;
      this.catY = target.y;
      this.catCurrentWp = this.catTargetWp;
      // Pause for a cute sit occasionally, unless mid-zoomies
      if (this.catMode !== 'zoom' && Math.random() < 0.42) {
        this.catMode = 'sit';
        this.catPauseUntilMs = nowMs + 1800 + Math.random() * 1900;
      } else {
        this.pickNextCatTarget(state);
      }
    } else {
      this.catX += (dx / dist) * speed * dt;
      this.catY += (dy / dist) * speed * dt;
      this.catStride += dt * (this.catMode === 'zoom' ? 15 : 9.5);
    }
  }

  private pickNextCatTarget(state: RenderState): void {
    const cur = CAT_WAYPOINTS[this.catCurrentWp] || CAT_WAYPOINTS[0];
    const neighbors = cur.neighbors;

    // If any specialist is working, occasionally bias toward their desk corridor to "supervise"
    const workingStations: StationLayout[] = [];
    for (const st of Object.values(STATIONS)) {
      if (st.id === 'pi') continue;
      const ag = state.agents.get(st.id);
      if (ag?.status === 'working') workingStations.push(st);
    }

    let nextIdx = neighbors[Math.floor(Math.random() * neighbors.length)];
    if (workingStations.length > 0 && Math.random() < 0.6) {
      const focus = workingStations[Math.floor(Math.random() * workingStations.length)];
      let bestDist = Infinity;
      for (const idx of neighbors) {
        const wp = CAT_WAYPOINTS[idx];
        const d = Math.hypot(wp.x - focus.x, wp.y - focus.y);
        if (d < bestDist) {
          bestDist = d;
          nextIdx = idx;
        }
      }
    }

    this.catTargetWp = nextIdx;
    // Occasional playful zoomie sprint (~14% chance)
    this.catMode = Math.random() < 0.14 ? 'zoom' : 'run';
  }

  private drawOfficeCat(g: CanvasRenderingContext2D, t: number, nowMs: number): void {
    const cx = Math.round(this.catX);
    const cy = Math.round(this.catY);
    const dir = this.catFacing;
    const isSitting = this.catMode === 'sit';
    const isZooming = this.catMode === 'zoom';
    const petActive = nowMs < this.catPetUntilMs;

    // Helper that mirrors offsets horizontally based on facing direction
    const p = (ox: number, oy: number, w: number, h: number, color: string) => {
      const rx = dir === 1 ? cx + ox : cx - ox - w;
      this.px(g, rx, cy + oy, w, h, color);
    };

    const ginger = '#F97316';
    const gingerLight = '#FB923C';
    const stripe = '#C2410C';
    const cream = '#FEF3C7';
    const sock = '#FFFBEB';
    const pink = '#FDA4AF';
    const eye = '#0F172A';
    const collar = '#14B8A6';

    // Happy bounce when petted, gentle stride bob when running
    const petBounce = petActive ? -Math.round(Math.abs(Math.sin(t * 14)) * 3) : 0;
    const runBob = isSitting ? 0 : Math.round(Math.sin(this.catStride * 2) * 0.7);
    const by = petBounce + runBob;

    // Ground shadow
    g.fillStyle = 'rgba(0, 0, 0, 0.24)';
    g.fillRect(cx - 6, cy + 1, 12, 3);

    // Occasional cute blink
    const blinking = Math.sin(t * 1.9) > 0.96;

    if (isSitting) {
      // Curled swishing tail behind/beside body
      const tailWag = Math.round(Math.sin(t * 4.5));
      p(-7, -2 + tailWag, 3, 2, ginger);
      p(-8, -4 + tailWag, 2, 3, gingerLight);
      p(-7, -5 + tailWag, 2, 1, cream);

      // Seated plump ginger body
      p(-4, -5 + by, 7, 6, ginger);
      p(-3, -4 + by, 1, 3, stripe);
      p(-1, -4 + by, 1, 3, stripe);
      p(1, -3 + by, 3, 4, cream); // fluffy chest

      // Tucked front paws with white socks
      p(0, 0 + by, 2, 2, sock);
      p(2, 0 + by, 2, 2, sock);

      // Teal Brummie Lab collar + tiny gold bell
      p(-1, -5 + by, 5, 1, collar);
      p(2, -4 + by, 1, 1, '#FBBF24');

      // Cute round head & pointed ears
      p(-2, -10 + by, 7, 5, ginger);
      p(-1, -10 + by, 5, 1, gingerLight);
      p(-2, -12 + by, 2, 2, ginger);
      p(-1, -11 + by, 1, 1, pink);
      p(3, -12 + by, 2, 2, ginger);
      p(3, -11 + by, 1, 1, pink);

      // Tabby forehead mark, cream muzzle, eyes & pink nose
      p(1, -10 + by, 1, 1, stripe);
      p(1, -7 + by, 4, 2, cream);
      p(4, -7 + by, 1, 1, pink);
      if (blinking) {
        p(0, -8 + by, 1, 1, stripe);
        p(3, -8 + by, 1, 1, stripe);
      } else {
        p(0, -8 + by, 1, 1, eye);
        p(3, -8 + by, 1, 1, eye);
      }
    } else {
      // Animated waving upright tail
      const tailWag = Math.round(Math.sin(t * (isZooming ? 16 : 9)));
      p(-8, -6 + by, 2, 3, ginger);
      p(-9 + tailWag, -9 + by, 2, 3, gingerLight);
      p(-9 + tailWag, -10 + by, 2, 1, cream);

      // Trotting tabby body
      p(-6, -5 + by, 10, 4, ginger);
      p(-5, -5 + by, 8, 1, gingerLight);
      p(-4, -5 + by, 1, 2, stripe);
      p(-1, -5 + by, 1, 2, stripe);
      p(2, -5 + by, 1, 2, stripe);
      p(-4, -2 + by, 7, 1, cream);

      // Animated 4-frame trotting legs with white socks
      const phase = Math.floor(this.catStride) % 4;
      const backLegA = phase === 0 || phase === 3 ? 0 : -1;
      const backLegB = phase === 1 || phase === 2 ? 0 : -1;
      const frontLegA = phase === 1 || phase === 2 ? 0 : -1;
      const frontLegB = phase === 0 || phase === 3 ? 0 : -1;

      p(-6 + backLegA, -1 + by, 2, 2, ginger);
      p(-6 + backLegA, 1 + by, 2, 1, sock);
      p(-3 + backLegB, -1 + by, 2, 2, stripe);
      p(-3 + backLegB, 1 + by, 2, 1, sock);
      p(1 + frontLegA, -1 + by, 2, 2, ginger);
      p(1 + frontLegA, 1 + by, 2, 1, sock);
      p(3 + frontLegB, -1 + by, 2, 2, gingerLight);
      p(3 + frontLegB, 1 + by, 2, 1, sock);

      // Teal lab collar + gold tag
      p(2, -5 + by, 2, 3, collar);
      p(4, -3 + by, 1, 1, '#FBBF24');

      // Cute forward-leaning head + pointed ears
      p(3, -9 + by, 6, 5, ginger);
      p(4, -9 + by, 4, 1, gingerLight);
      p(3, -11 + by, 2, 2, ginger);
      p(4, -10 + by, 1, 1, pink);
      p(7, -11 + by, 2, 2, ginger);
      p(7, -10 + by, 1, 1, pink);

      // Cream cheeks, pink nose, bright dark eye
      p(6, -6 + by, 3, 2, cream);
      p(8, -6 + by, 1, 1, pink);
      if (blinking) {
        p(6, -7 + by, 1, 1, stripe);
      } else {
        p(6, -7 + by, 1, 1, eye);
      }
    }

    // Floating pixel heart when petted!
    if (petActive) {
      const progress = 1 - (this.catPetUntilMs - nowMs) / 2200;
      const hy = cy - 15 - Math.round(progress * 10);
      const hx = cx - 2;
      g.fillStyle = '#FB7185';
      g.fillRect(hx, hy, 2, 2);
      g.fillRect(hx + 3, hy, 2, 2);
      g.fillRect(hx, hy + 1, 5, 2);
      g.fillRect(hx + 1, hy + 3, 3, 1);
      g.fillRect(hx + 2, hy + 4, 1, 1);
    }
  }

  render(state: RenderState, nowMs: number): void {
    const g = this.octx;
    const t = nowMs / 1000;

    // Advance the office ginger cat smoothly
    this.updateOfficeCat(state, nowMs);

    // 1. Room background & pixel tile floor
    this.drawRoom(g, t, state);

    // 1b. Subtle wing floor mats for the 3 research clusters
    this.drawWingMats(g, state.lightMode);

    // 2. Subtle floor circuit pathways connecting PI Hub to every station
    this.drawFloorCircuits(g, state, t);

    // 3. Central rug under PI Hub
    this.drawCentralRug(g, state.lightMode);

    // 4. Arrival ripples on the floor
    this.drawRipples(g, state.ripples, nowMs);

    // 5. Sort stations AND the office ginger cat back-to-front by Y so depth overlaps naturally
    const orderedStations = Object.values(STATIONS).sort((a, b) => a.y - b.y);
    let catDrawn = false;
    for (const st of orderedStations) {
      if (!catDrawn && this.catY < st.y + 4) {
        this.drawOfficeCat(g, t, nowMs);
        catDrawn = true;
      }
      const agent = state.agents.get(st.id);
      if (!agent) continue;
      this.drawStation(
        g,
        st,
        agent,
        t,
        state.selectedId === st.id,
        state.hoveredId === st.id,
      );
    }
    if (!catDrawn) {
      this.drawOfficeCat(g, t, nowMs);
    }

    // 6. Flying animated pixel message packets & completion sparkle pops
    this.drawPackets(g, state.packets, t);
    this.drawSparkles(g, state.sparkles, nowMs);

    // Sync main canvas backing store to native DPR so overlays stay Retina-sharp
    const dpr = Math.max(1, Math.min(3, window.devicePixelRatio || 1));
    const rect = this.canvas.getBoundingClientRect();
    const cssW = rect.width > 20 ? rect.width : VIRTUAL_W * 2;
    const cssH = rect.height > 20 ? rect.height : VIRTUAL_H * 2;
    const targetW = Math.round(cssW * dpr);
    const targetH = Math.round(cssH * dpr);
    if (this.canvas.width !== targetW || this.canvas.height !== targetH) {
      this.canvas.width = targetW;
      this.canvas.height = targetH;
    }

    // Blit crisp pixelated art buffer onto main canvas
    this.ctx.setTransform(1, 0, 0, 1, 0, 0);
    this.ctx.imageSmoothingEnabled = false;
    this.ctx.clearRect(0, 0, this.canvas.width, this.canvas.height);
    this.ctx.drawImage(
      this.offscreen,
      0,
      0,
      VIRTUAL_W,
      VIRTUAL_H,
      0,
      0,
      this.canvas.width,
      this.canvas.height,
    );

    // 7. Render crisp high-DPI typography (whiteboard header, full station tags, speech bubbles)
    this.ctx.save();
    this.ctx.scale(dpr, dpr);
    this.ctx.imageSmoothingEnabled = true;
    this.drawCrispOverlays(this.ctx, state, cssW, cssH, nowMs);
    this.ctx.restore();
  }

  private px(
    g: CanvasRenderingContext2D,
    x: number,
    y: number,
    w: number,
    h: number,
    color: string,
  ): void {
    g.fillStyle = color;
    g.fillRect(Math.round(x), Math.round(y), Math.round(w), Math.round(h));
  }

  private drawRoom(g: CanvasRenderingContext2D, t: number, state: RenderState): void {
    const lightMode = state.lightMode;
    const wallTop = lightMode ? '#163A56' : '#0E2438';
    const wallMid = lightMode ? '#1B4666' : '#12344D';
    const wallTrim = '#0B1928';

    this.px(g, 0, 0, VIRTUAL_W, 44, wallMid);
    this.px(g, 0, 0, VIRTUAL_W, 8, wallTop);
    // Warm timber wainscoting & skirting board
    this.px(g, 0, 39, VIRTUAL_W, 3, '#6B462C');
    this.px(g, 0, 42, VIRTUAL_W, 2, '#4A2F1D');
    this.px(g, 0, 44, VIRTUAL_W, 2, wallTrim);

    // Warm staggered pixel-art hardwood plank floor
    const planks = lightMode
      ? ['#845B3C', '#7A5335', '#8C6242', '#734D31']
      : ['#5D3F29', '#543824', '#65452D', '#4E3320'];
    const seamCol = lightMode ? '#5A3B24' : '#3A2516';
    const grainHi = lightMode ? 'rgba(255,235,205,0.09)' : 'rgba(255,228,196,0.06)';
    const plankH = 8;
    const plankW = 48;

    for (let row = 0, y = 46; y < VIRTUAL_H; row++, y += plankH) {
      const offset = (row % 3) * 16;
      for (let col = -1; col <= Math.ceil(VIRTUAL_W / plankW) + 1; col++) {
        const px0 = col * plankW + offset;
        const tone = planks[Math.abs(row * 5 + col * 3) % planks.length];
        this.px(g, px0, y, plankW, plankH, tone);
        // Subtle wood-grain highlight & plank shadow
        this.px(g, px0 + 2, y + 2, plankW - 8, 1, grainHi);
        this.px(g, px0 + 10, y + 5, Math.max(8, plankW - 22), 1, grainHi);
        // Vertical end joint between planks
        this.px(g, px0, y, 1, plankH, seamCol);
      }
      // Horizontal plank groove
      this.px(g, 0, y + plankH - 1, VIRTUAL_W, 1, seamCol);
    }

    // Outer room border frame
    this.px(g, 0, 0, VIRTUAL_W, 2, '#07131F');
    this.px(g, 0, VIRTUAL_H - 2, VIRTUAL_W, 2, '#07131F');
    this.px(g, 0, 0, 2, VIRTUAL_H, '#07131F');
    this.px(g, VIRTUAL_W - 2, 0, 2, VIRTUAL_H, '#07131F');

    // --- Birmingham Skyline Window (top left wall, time-of-day dynamic sky!) ---
    const hour = new Date().getHours();
    const skyPhase =
      hour >= 6 && hour < 11
        ? 'morning'
        : hour >= 11 && hour < 17
          ? 'day'
          : hour >= 17 && hour < 21
            ? 'sunset'
            : 'night';

    const skyPalettes = {
      morning: { top: '#38BDF8', mid: '#93C5FD', low: '#FDE68A', sil: '#1E3A5F', beam: 'rgba(253,230,138,0.06)' },
      day: { top: '#0284C7', mid: '#38BDF8', low: '#BAE6FD', sil: '#1E3A5F', beam: 'rgba(186,230,253,0.055)' },
      sunset: { top: '#312E81', mid: '#BE185D', low: '#FB923C', sil: '#17153B', beam: 'rgba(251,146,60,0.06)' },
      night: { top: '#070D19', mid: '#0F1E36', low: '#1E3A5F', sil: '#060B14', beam: 'rgba(56,189,248,0.045)' },
    } as const;
    const sky = skyPalettes[skyPhase];

    const wx = 18;
    const wy = 9;
    const ww = 104;
    const wh = 28;
    this.px(g, wx - 2, wy - 2, ww + 4, wh + 4, '#0A1926');
    this.px(g, wx, wy, ww, 11, sky.top);
    this.px(g, wx, wy + 11, ww, 9, sky.mid);
    this.px(g, wx, wy + 20, ww, 8, sky.low);

    // Subtle slanted window light beam falling onto top-left floor tiles
    g.save();
    g.fillStyle = sky.beam;
    g.beginPath();
    g.moveTo(wx, 46);
    g.lineTo(wx + ww, 46);
    g.lineTo(wx + ww + 26, 116);
    g.lineTo(wx + 12, 116);
    g.closePath();
    g.fill();
    g.restore();

    const c1 = ((t * 3) % (ww + 16)) - 12;
    const c2 = ((t * 2 + 52) % (ww + 16)) - 12;
    g.save();
    g.beginPath();
    g.rect(wx, wy, ww, wh);
    g.clip();

    if (skyPhase === 'night') {
      // Twinkling pixel stars & crescent moon
      const stars: [number, number][] = [
        [8, 3], [22, 6], [39, 3], [52, 7], [76, 4], [90, 6], [98, 3],
      ];
      stars.forEach(([sx0, sy0], i) => {
        const bright = Math.floor(t * 2 + i) % 3 !== 0;
        this.px(g, wx + sx0, wy + sy0, 1, 1, bright ? '#F8FAFC' : '#64748B');
      });
      this.px(g, wx + 82, wy + 3, 5, 5, '#FEF08A');
      this.px(g, wx + 84, wy + 3, 4, 4, sky.top);
    } else {
      const cloudCol = skyPhase === 'sunset' ? 'rgba(254,215,170,0.75)' : 'rgba(248,250,252,0.78)';
      this.px(g, wx + c1, wy + 4, 10, 3, cloudCol);
      this.px(g, wx + c1 + 2, wy + 2, 6, 2, cloudCol);
      this.px(g, wx + c2, wy + 8, 8, 2, 'rgba(248,250,252,0.5)');
    }

    const sil = sky.sil;
    const litWin = skyPhase === 'night' || skyPhase === 'sunset';
    // Library of Birmingham
    this.px(g, wx + 12, wy + 17, 16, 11, sil);
    this.px(g, wx + 15, wy + 13, 10, 4, sil);
    this.px(g, wx + 17, wy + 10, 6, 3, '#D97706');
    this.px(g, wx + 14, wy + 20, 2, 2, litWin ? '#FDE047' : '#FBBF24');
    this.px(g, wx + 19, wy + 20, 2, 2, litWin ? '#FDE047' : '#FBBF24');
    this.px(g, wx + 24, wy + 20, 2, 2, litWin ? '#FDE047' : '#FBBF24');
    // Rotunda
    this.px(g, wx + 40, wy + 11, 10, 17, sil);
    for (let ry = 13; ry <= 24; ry += 3) {
      this.px(g, wx + 42, wy + ry, 6, 1, litWin ? '#FDE047' : '#FDE68A');
    }
    // BT Tower Birmingham
    this.px(g, wx + 64, wy + 9, 4, 19, sil);
    this.px(g, wx + 63, wy + 12, 6, 3, '#334155');
    this.px(g, wx + 65, wy + 5, 2, 4, '#64748B');
    if (Math.floor(t * 2) % 2 === 0) {
      this.px(g, wx + 65, wy + 4, 2, 1, '#F43F5E');
    }
    this.px(g, wx + 78, wy + 18, 9, 10, sil);
    this.px(g, wx + 90, wy + 15, 10, 13, sil);
    this.px(g, wx + 92, wy + 18, 2, 2, litWin ? '#38BDF8' : '#7DD3FC');
    this.px(g, wx + 96, wy + 21, 2, 2, '#FBBF24');
    if (litWin) {
      this.px(g, wx + 80, wy + 21, 2, 2, '#FDE047');
      this.px(g, wx + 84, wy + 23, 2, 2, '#38BDF8');
    }
    g.restore();

    this.px(g, wx + 35, wy, 2, wh, '#0A1926');
    this.px(g, wx + 70, wy, 2, wh, '#0A1926');
    this.px(g, wx - 3, wy + wh + 1, ww + 6, 3, '#334155');

    // --- Centre Lab Whiteboard ("BRUMMIE RESEARCHER LAB" + mini causal DAG) ---
    const bx = 174;
    const by = 8;
    const bw = 164;
    const bh = 28;
    this.px(g, bx - 2, by - 2, bw + 4, bh + 4, '#475569');
    this.px(g, bx, by, bw, bh, '#0F1E2E');
    this.px(g, bx + 2, by + 2, bw - 4, bh - 4, '#132A40');

    // Mini flask logo on left of whiteboard
    this.px(g, bx + 8, by + 6, 6, 2, '#F8FAFC');
    this.px(g, bx + 10, by + 8, 2, 5, '#F8FAFC');
    this.px(g, bx + 7, by + 13, 8, 7, '#14B8A6');
    this.px(g, bx + 9, by + 15, 2, 2, '#FBBF24');

    // Mini animated DAG on whiteboard (X -> M -> Y)
    const dagPulse = Math.floor(t * 3) % 3;
    this.px(g, bx + 52, by + 17, 6, 5, dagPulse === 0 ? '#38BDF8' : '#1E4E6E');
    this.px(g, bx + 59, by + 19, 10, 1, '#38BDF8');
    this.px(g, bx + 71, by + 17, 6, 5, dagPulse === 1 ? '#14B8A6' : '#1E4E6E');
    this.px(g, bx + 78, by + 19, 10, 1, '#14B8A6');
    this.px(g, bx + 90, by + 17, 6, 5, dagPulse === 2 ? '#FBBF24' : '#1E4E6E');
    this.px(g, bx + 55, by + 15, 38, 1, 'rgba(244,63,94,0.65)');
    // Status LEDs on right of board
    this.px(g, bx + 142, by + 18, 3, 3, '#10B981');
    this.px(g, bx + 148, by + 18, 3, 3, Math.floor(t * 2) % 2 === 0 ? '#38BDF8' : '#1E3A5F');
    this.px(g, bx + 154, by + 18, 3, 3, '#EC4899');

    // --- Right Wall: Interactive Lab Reference Library Bookshelf + Conical Flask Bench ---
    const fx = 398;
    const fy = 12;
    const lx = LIBRARY_BOX.x;
    const ly = LIBRARY_BOX.y;
    const lw = LIBRARY_BOX.w;
    const lh = LIBRARY_BOX.h;

    // Warm reading-lamp aura above the Lab Library
    const libGlow = state.libraryHovered || state.libraryActive ? 0.28 : 0.12 + 0.03 * Math.sin(t * 2.2);
    g.save();
    g.fillStyle = '#FBBF24';
    g.globalAlpha = libGlow;
    g.beginPath();
    g.ellipse(lx + lw / 2, ly + 8, 28, 12, 0, 0, Math.PI * 2);
    g.fill();
    g.restore();

    // Hover / active highlight frame around the clickable Library Bookshelf
    if (state.libraryHovered || state.libraryActive) {
      this.px(g, lx - 2, ly - 1, lw + 4, lh + 2, state.libraryActive ? '#14B8A6' : '#FBBF24');
    }

    // Oak bookcase body, cornice, and three recessed shelves
    this.px(g, lx - 1, ly, lw + 2, 3, '#7C4D2B');
    this.px(g, lx, ly + 2, lw, lh - 2, '#5C3A21');
    this.px(g, lx + 3, ly + 5, lw - 6, 8, '#26160C');
    this.px(g, lx + 3, ly + 15, lw - 6, 8, '#26160C');
    this.px(g, lx + 3, ly + 25, lw - 6, 8, '#26160C');

    // Tiny brass reading lamp perched on top of bookcase
    this.px(g, lx + lw - 12, ly - 2, 5, 2, '#FBBF24');
    this.px(g, lx + lw - 10, ly, 2, 2, '#D97706');

    // Colourful book spines filling dynamically across 3 shelves (starter manuals + growing catalogue)
    const spinePalette = ['#38BDF8', '#14B8A6', '#F43F5E', '#FBBF24', '#EC4899', '#10B981', '#A78BFA', '#FB923C'];
    const totalSlots = 36; // 12 books per shelf x 3 shelves
    const visibleBooks = Math.min(totalSlots, Math.max(8, 8 + state.libraryCount * 2));
    for (let i = 0; i < visibleBooks; i++) {
      const shelf = Math.floor(i / 12);
      const slot = i % 12;
      const bx0 = lx + 4 + slot * 4;
      const by0 = ly + 5 + shelf * 10;
      const bookH = 6 + ((i * 5 + shelf) % 3); // slight height variation (6-8px)
      const col = spinePalette[(i * 3 + shelf * 2) % spinePalette.length];
      this.px(g, bx0, by0 + (8 - bookH), 3, bookH, col);
      // Tiny cream page/title band on spine
      this.px(g, bx0, by0 + (8 - bookH) + 2, 3, 1, 'rgba(255,251,235,0.45)');
    }

    this.px(g, fx + 12, fy + 16, 78, 14, '#334155');
    this.px(g, fx + 12, fy + 16, 78, 3, '#64748B');
    // Ambient teal glow around bubbling conical flask
    const flaskGlow = 0.14 + 0.06 * Math.sin(t * 3.2);
    g.save();
    g.fillStyle = '#14B8A6';
    g.globalAlpha = flaskGlow;
    g.beginPath();
    g.ellipse(fx + 27, fy + 15, 16, 10, 0, 0, Math.PI * 2);
    g.fill();
    g.restore();

    // Conical flask
    this.px(g, fx + 24, fy + 4, 6, 2, '#E2E8F0');
    this.px(g, fx + 26, fy + 6, 2, 4, '#CBD5E1');
    this.px(g, fx + 23, fy + 10, 8, 7, '#14B8A6');
    this.px(g, fx + 22, fy + 14, 10, 4, '#0D9488');
    const bOff = Math.floor(t * 4) % 8;
    this.px(g, fx + 26, fy + 12 - (bOff % 6), 2, 2, '#FBBF24');
    this.px(g, fx + 28, fy + 9 - ((bOff + 3) % 7), 1, 1, '#38BDF8');

    // Kettle / tea mugs
    this.px(g, fx + 52, fy + 9, 10, 8, '#94A3B8');
    this.px(g, fx + 54, fy + 7, 6, 2, '#CBD5E1');
    this.px(g, fx + 62, fy + 11, 2, 4, '#475569');
    this.px(g, fx + 72, fy + 12, 6, 5, '#F8FAFC');
    this.px(g, fx + 73, fy + 13, 4, 2, '#92400E');
    const steam = Math.floor(t * 3) % 4;
    this.px(g, fx + 74, fy + 9 - steam, 1, 2, 'rgba(248,250,252,0.55)');
    this.px(g, fx + 76, fy + 10 - ((steam + 2) % 4), 1, 2, 'rgba(248,250,252,0.4)');

    // Corner potted pixel plants
    this.drawPlant(g, 10, 48);
    this.drawPlant(g, VIRTUAL_W - 22, 48);
    this.drawPlant(g, 10, VIRTUAL_H - 22);
    this.drawPlant(g, VIRTUAL_W - 22, VIRTUAL_H - 22);
  }

  private drawPlant(g: CanvasRenderingContext2D, x: number, y: number): void {
    this.px(g, x + 2, y + 8, 8, 6, '#B45309');
    this.px(g, x + 1, y + 7, 10, 2, '#D97706');
    this.px(g, x + 3, y + 2, 6, 5, '#15803D');
    this.px(g, x + 1, y + 4, 3, 3, '#22C55E');
    this.px(g, x + 8, y + 3, 3, 4, '#22C55E');
    this.px(g, x + 5, y, 2, 3, '#4ADE80');
  }

  private drawWingMats(g: CanvasRenderingContext2D, lightMode: boolean): void {
    const drawMat = (
      x: number,
      y: number,
      w: number,
      h: number,
      fill: string,
      border: string,
      headerStrip: string,
    ) => {
      // Soft drop shadow on hardwood
      this.px(g, x + 1, y + h, w, 2, 'rgba(0,0,0,0.24)');
      this.px(g, x, y, w, h, fill);
      // Top label header band
      this.px(g, x + 2, y + 2, w - 4, 11, headerStrip);
      // Stitched 1px inset border
      this.px(g, x + 2, y + 2, w - 4, 1, border);
      this.px(g, x + 2, y + h - 3, w - 4, 1, border);
      this.px(g, x + 2, y + 2, 1, h - 4, border);
      this.px(g, x + w - 3, y + 2, 1, h - 4, border);
    };

    const a = lightMode ? 0.56 : 0.64;
    // 1. Publishing & Governance Wing (top-left: Peer Reviewer #2, Academic Editor, Lab Admin)
    drawMat(
      32,
      49,
      328,
      68,
      `rgba(18, 36, 58, ${a})`,
      'rgba(147, 197, 253, 0.36)',
      'rgba(59, 130, 246, 0.24)',
    );
    // 2. Community & Triangulation Wing (right: Qualitative, PPIE Officer, Mixed Methods)
    drawMat(
      388,
      49,
      102,
      244,
      `rgba(46, 22, 46, ${a})`,
      'rgba(244, 114, 182, 0.38)',
      'rgba(236, 72, 153, 0.24)',
    );
    // 3. Empirical & Policy Wing (bottom-left: Public Health & Review, Economist, Quant & Stats)
    drawMat(
      32,
      208,
      328,
      85,
      `rgba(14, 44, 48, ${a})`,
      'rgba(94, 234, 212, 0.36)',
      'rgba(20, 184, 166, 0.24)',
    );
  }

  private drawCentralRug(g: CanvasRenderingContext2D, lightMode: boolean): void {
    const rx = 204;
    const ry = 122;
    const rw = 104;
    const rh = 74;
    this.px(g, rx + 1, ry + rh, rw, 2, 'rgba(0,0,0,0.28)');
    this.px(g, rx, ry, rw, rh, lightMode ? '#14425B' : '#10344A');
    this.px(g, rx + 3, ry + 3, rw - 6, rh - 6, lightMode ? '#164E63' : '#123F54');
    this.px(g, rx + 5, ry + 5, rw - 10, 1, 'rgba(251,191,36,0.55)');
    this.px(g, rx + 5, ry + rh - 6, rw - 10, 1, 'rgba(251,191,36,0.55)');
    this.px(g, rx + 5, ry + 5, 1, rh - 10, 'rgba(251,191,36,0.55)');
    this.px(g, rx + rw - 6, ry + 5, 1, rh - 10, 'rgba(251,191,36,0.55)');
  }

  private drawFloorCircuits(
    g: CanvasRenderingContext2D,
    state: RenderState,
    t: number,
  ): void {
    const pi = STATIONS.pi;
    const activeLinks = new Set<string>();
    for (const p of state.packets) {
      activeLinks.add(`${p.fromId}->${p.toId}`);
      activeLinks.add(`${p.toId}->${p.fromId}`);
    }

    // Subtle cluster floor lines showing natural peer neighbourhoods
    const peerClusters: [string, string][] = [
      ['peer-reviewer', 'academic-editor'],
      ['academic-editor', 'lab-administrator'],
      ['lab-administrator', 'ppie-officer'],
      ['qualitative-researcher', 'ppie-officer'],
      ['ppie-officer', 'mixed-methods-researcher'],
      ['ppie-officer', 'quantitative-statistician'],
      ['quantitative-statistician', 'mixed-methods-researcher'],
      ['economist', 'quantitative-statistician'],
      ['public-health-reviewer', 'economist'],
    ];

    for (const [aId, bId] of peerClusters) {
      const a = STATIONS[aId];
      const b = STATIONS[bId];
      if (!a || !b) continue;
      g.save();
      g.beginPath();
      g.setLineDash([2, 5]);
      g.moveTo(a.x, a.y);
      g.lineTo(b.x, b.y);
      g.lineWidth = 1;
      g.strokeStyle = 'rgba(148, 163, 184, 0.11)';
      g.stroke();
      g.restore();
    }

    // Hub-and-spoke lines to PI Hub
    for (const st of Object.values(STATIONS)) {
      if (st.id === 'pi') continue;
      const agent = state.agents.get(st.id);
      const isWorking = agent?.status === 'working';
      const isActiveLink = activeLinks.has(`pi->${st.id}`);

      g.save();
      g.beginPath();
      g.setLineDash([3, 4]);
      g.lineDashOffset = isWorking || isActiveLink ? -t * 14 : 0;
      g.moveTo(pi.x, pi.y);
      g.lineTo(st.x, st.y);
      g.lineWidth = isActiveLink ? 2 : 1;
      g.strokeStyle = isActiveLink
        ? agent?.accent || '#38BDF8'
        : isWorking
          ? `${agent?.accent || '#38BDF8'}88`
          : 'rgba(148, 163, 184, 0.13)';
      g.stroke();
      g.restore();
    }

    // Highlight active peer-to-peer packet paths
    for (const p of state.packets) {
      if (p.fromId !== 'pi' && p.toId !== 'pi') {
        const a = STATIONS[p.fromId];
        const b = STATIONS[p.toId];
        if (!a || !b) continue;
        g.save();
        g.beginPath();
        g.setLineDash([3, 3]);
        g.lineDashOffset = -t * 18;
        g.moveTo(a.x, a.y);
        g.lineTo(b.x, b.y);
        g.lineWidth = 2;
        g.strokeStyle = p.color;
        g.stroke();
        g.restore();
      }
    }
  }

  private drawRipples(
    g: CanvasRenderingContext2D,
    ripples: ArrivalRipple[],
    nowMs: number,
  ): void {
    for (const r of ripples) {
      const st = STATIONS[r.agentId];
      if (!st) continue;
      const prog = Math.min(1, (nowMs - r.startedAt) / r.durationMs);
      const radius = 10 + prog * 24;
      const alpha = Math.max(0, 1 - prog);
      g.save();
      g.strokeStyle = r.color;
      g.globalAlpha = alpha * 0.85;
      g.lineWidth = 2;
      g.beginPath();
      g.ellipse(st.x, st.y + 4, radius, radius * 0.6, 0, 0, Math.PI * 2);
      g.stroke();
      g.restore();
    }
  }

  private drawStation(
    g: CanvasRenderingContext2D,
    st: StationLayout,
    agent: LabAgent,
    t: number,
    selected: boolean,
    hovered: boolean,
  ): void {
    const isPI = st.id === 'pi';
    const isWorking = agent.status === 'working';
    const isDone = agent.status === 'done';

    const deskW = isPI ? 54 : 40;
    const deskH = isPI ? 20 : 16;
    const dx = st.x - deskW / 2;
    const dy = st.y - 2;

    if (isWorking) {
      // Soft monitor light cone cast onto desk and floor in front of active specialist
      const glowAlpha = 0.14 + 0.05 * Math.sin(t * 5.5 + st.x);
      g.save();
      g.fillStyle = agent.accent;
      g.globalAlpha = glowAlpha;
      g.beginPath();
      g.moveTo(st.x - 10, dy + 2);
      g.lineTo(st.x + 10, dy + 2);
      g.lineTo(st.x + (isPI ? 34 : 26), dy + deskH + 14);
      g.lineTo(st.x - (isPI ? 34 : 26), dy + deskH + 14);
      g.closePath();
      g.fill();
      g.restore();
    }

    if (isWorking || isDone || selected || hovered) {
      const pulse = isWorking ? 0.25 + 0.15 * Math.sin(t * 6) : 0.2;
      g.save();
      g.fillStyle = isDone ? '#10B981' : agent.accent;
      g.globalAlpha = selected ? 0.32 : pulse;
      g.beginPath();
      g.ellipse(
        st.x,
        st.y + 7,
        isPI ? 34 : 25,
        isPI ? 18 : 13,
        0,
        0,
        Math.PI * 2,
      );
      g.fill();
      g.restore();
    }

    if (selected || hovered) {
      const col = selected ? '#F8FAFC' : agent.accent;
      const bw = isPI ? 32 : 24;
      const bh = isPI ? 22 : 20;
      const bx0 = st.x - bw;
      const by0 = st.y - bh;
      const bx1 = st.x + bw;
      const by1 = st.y + bh - 4;
      this.px(g, bx0, by0, 5, 1, col);
      this.px(g, bx0, by0, 1, 5, col);
      this.px(g, bx1 - 5, by0, 5, 1, col);
      this.px(g, bx1 - 1, by0, 1, 5, col);
      this.px(g, bx0, by1, 5, 1, col);
      this.px(g, bx0, by1 - 4, 1, 5, col);
      this.px(g, bx1 - 5, by1, 5, 1, col);
      this.px(g, bx1 - 1, by1 - 4, 1, 5, col);
    }

    // Chair back
    this.px(g, st.x - 6, st.y - 20, 12, 9, '#334155');
    this.px(g, st.x - 5, st.y - 19, 10, 7, '#475569');

    // Pixel Researcher Sprite
    const bob = isWorking
      ? Math.floor(t * 8) % 2
      : Math.floor(t * 1.4 + st.x) % 2 === 0
        ? 0
        : 1;
    const bounce = isDone ? (Math.floor(t * 5) % 2 === 0 ? -1 : 0) : 0;
    const cy = st.y - 17 + bob * (isWorking ? 0 : 1) + bounce;

    this.px(g, st.x - 6, cy + 7, 12, 9, '#F1F5F9');
    this.px(g, st.x - 3, cy + 7, 6, 9, agent.accent);
    if (isPI) {
      this.px(g, st.x - 7, cy + 7, 14, 9, '#12344D');
      this.px(g, st.x - 2, cy + 7, 4, 7, '#38BDF8');
      this.px(g, st.x - 1, cy + 8, 2, 5, '#FBBF24');
    }

    // Head & Hair
    this.px(g, st.x - 4, cy - 1, 8, 8, st.skin);
    this.px(g, st.x - 5, cy - 3, 10, 3, st.hair);
    if (st.hairStyle === 'bun') {
      this.px(g, st.x - 2, cy - 5, 4, 2, st.hair);
      this.px(g, st.x - 5, cy - 1, 1, 4, st.hair);
      this.px(g, st.x + 4, cy - 1, 1, 4, st.hair);
    } else if (st.hairStyle === 'curly') {
      this.px(g, st.x - 6, cy - 2, 2, 5, st.hair);
      this.px(g, st.x + 4, cy - 2, 2, 5, st.hair);
      this.px(g, st.x - 4, cy - 4, 8, 2, st.hair);
    } else if (st.hairStyle === 'bob') {
      this.px(g, st.x - 5, cy - 1, 1, 7, st.hair);
      this.px(g, st.x + 4, cy - 1, 1, 7, st.hair);
    } else if (st.hairStyle === 'spiky') {
      this.px(g, st.x - 4, cy - 4, 2, 2, st.hair);
      this.px(g, st.x - 1, cy - 5, 2, 2, st.hair);
      this.px(g, st.x + 2, cy - 4, 2, 2, st.hair);
    } else {
      this.px(g, st.x - 5, cy - 1, 1, 3, st.hair);
      this.px(g, st.x + 4, cy - 1, 1, 3, st.hair);
    }

    // Blinking eyes
    const blinking = Math.floor(t * 0.7 + st.x * 0.13) % 7 === 0 && t % 1 < 0.12;
    if (!blinking) {
      this.px(g, st.x - 3, cy + 2, 1, 2, '#0F172A');
      this.px(g, st.x + 2, cy + 2, 1, 2, '#0F172A');
    } else {
      this.px(g, st.x - 3, cy + 3, 2, 1, '#0F172A');
      this.px(g, st.x + 1, cy + 3, 2, 1, '#0F172A');
    }

    if (st.glasses) {
      this.px(g, st.x - 4, cy + 1, 3, 3, 'rgba(56,189,248,0.35)');
      this.px(g, st.x + 1, cy + 1, 3, 3, 'rgba(56,189,248,0.35)');
      this.px(g, st.x - 1, cy + 2, 2, 1, '#1E293B');
    }
    if (st.headset) {
      this.px(g, st.x - 6, cy + 1, 2, 4, '#38BDF8');
      this.px(g, st.x + 4, cy + 1, 2, 4, '#38BDF8');
      this.px(g, st.x - 5, cy - 4, 10, 1, '#94A3B8');
    }

    if (isWorking) {
      const handA = Math.floor(t * 10) % 2 === 0 ? 0 : -1;
      const handB = handA === 0 ? -1 : 0;
      this.px(g, st.x - 7, cy + 12 + handA, 3, 2, st.skin);
      this.px(g, st.x + 4, cy + 12 + handB, 3, 2, st.skin);
    } else if (!isDone) {
      // Relaxed staggered idle coffee/tea sip micro-animation
      const sipCycle = (t + (st.x * 0.07 + st.y * 0.05)) % 22;
      if (sipCycle < 1.8) {
        this.px(g, st.x + 5, cy + 6, 3, 3, '#F8FAFC');
        this.px(g, st.x + 6, cy + 6, 1, 1, '#92400E');
        const steamOff = Math.floor(t * 4) % 3;
        this.px(g, st.x + 6, cy + 3 - steamOff, 1, 2, 'rgba(248,250,252,0.6)');
      }
    }

    // Desk
    this.px(g, dx + 2, dy + deskH, deskW - 4, 3, 'rgba(0,0,0,0.38)');
    this.px(g, dx, dy, deskW, deskH, isPI ? '#7C4D2B' : '#475569');
    this.px(g, dx + 1, dy + 1, deskW - 2, deskH - 4, isPI ? '#9A6338' : '#64748B');
    this.px(g, dx, dy + deskH - 3, deskW, 3, isPI ? '#5C371D' : '#334155');
    this.px(g, dx + 2, dy + deskH - 2, deskW - 4, 1, agent.accent);

    this.drawDeskProps(g, st, dx, dy, deskW, agent, t, isWorking);

    // Status badge / tool-specific pixel cue above character
    if (isWorking) {
      const bx = st.x + 10;
      const by = cy - 5 + (Math.floor(t * 4) % 2);
      const act = (agent.activity || '').toLowerCase();
      this.px(g, bx, by, 8, 8, '#0F172A');
      this.px(g, bx + 1, by + 1, 6, 6, agent.accent);

      if (act.includes('search') || act.includes('prisma') || act.includes('pubmed') || act.includes('review')) {
        // Tiny pixel magnifying glass
        this.px(g, bx + 2, by + 2, 3, 3, '#FFFFFF');
        this.px(g, bx + 3, by + 3, 1, 1, agent.accent);
        this.px(g, bx + 5, by + 5, 2, 2, '#0F172A');
      } else if (act.includes('edit') || act.includes('write') || act.includes('draft') || act.includes('docx') || act.includes('polish')) {
        // Tiny pixel document page
        this.px(g, bx + 2, by + 1, 4, 6, '#FFFFFF');
        this.px(g, bx + 3, by + 3, 2, 1, '#0F172A');
        this.px(g, bx + 3, by + 5, 2, 1, '#0F172A');
      } else if (act.includes('run') || act.includes('did') || act.includes('code') || act.includes('test') || act.includes('check')) {
        // Tiny blinking terminal cursor
        this.px(g, bx + 2, by + 2, 4, 4, '#0F172A');
        if (Math.floor(t * 6) % 2 === 0) {
          this.px(g, bx + 3, by + 3, 2, 2, '#4ADE80');
        }
      } else {
        const spin = Math.floor(t * 6) % 4;
        const dotPos = [
          [2, 2],
          [4, 2],
          [4, 4],
          [2, 4],
        ][spin];
        this.px(g, bx + dotPos[0], by + dotPos[1], 2, 2, '#0F172A');
      }
    } else if (isDone) {
      const bx = st.x + 10;
      const by = cy - 5;
      this.px(g, bx, by, 8, 8, '#064E3B');
      this.px(g, bx + 1, by + 1, 6, 6, '#10B981');
      this.px(g, bx + 2, by + 4, 1, 1, '#FFFFFF');
      this.px(g, bx + 3, by + 5, 1, 1, '#FFFFFF');
      this.px(g, bx + 4, by + 4, 1, 1, '#FFFFFF');
      this.px(g, bx + 5, by + 3, 1, 1, '#FFFFFF');
    }
  }

  private drawDeskProps(
    g: CanvasRenderingContext2D,
    st: StationLayout,
    dx: number,
    dy: number,
    deskW: number,
    agent: LabAgent,
    t: number,
    isWorking: boolean,
  ): void {
    const monGlow = isWorking ? agent.accent : '#1E293B';
    const scanline = Math.floor(t * 6) % 4;

    if (st.prop === 'pi') {
      this.px(g, dx + 7, dy - 3, 15, 9, '#0F172A');
      this.px(g, dx + 8, dy - 2, 13, 7, isWorking ? '#0EA5E9' : '#1E3A5F');
      this.px(g, dx + 24, dy - 3, 15, 9, '#0F172A');
      this.px(g, dx + 25, dy - 2, 13, 7, isWorking ? '#14B8A6' : '#1E3A5F');
      if (isWorking) {
        this.px(g, dx + 9, dy - 1 + scanline, 9, 1, '#E0F2FE');
        this.px(g, dx + 26, dy - 1 + ((scanline + 2) % 4), 9, 1, '#CCFBF1');
      }
      this.px(g, dx + 43, dy + 4, 4, 4, '#F8FAFC');
      this.px(g, dx + 44, dy + 4, 2, 2, '#92400E');
      return;
    }

    // Standard left monitor
    this.px(g, dx + 4, dy - 3, 14, 9, '#0F172A');
    this.px(g, dx + 5, dy - 2, 12, 7, isWorking ? '#0B2239' : '#172334');

    if (st.prop === 'did') {
      // Economist: event-study plot + Green Book
      this.px(g, dx + 6, dy + 2, 10, 1, '#475569');
      this.px(g, dx + 7, dy + 1, 2, 1, '#FBBF24');
      this.px(g, dx + 10, dy + 1, 2, 1, '#FBBF24');
      this.px(g, dx + 12, dy + 3, 2, 1, '#10B981');
      this.px(g, dx + 14, dy + 4, 2, 1, '#10B981');
      this.px(g, dx + 25, dy + 3, 9, 6, '#15803D');
      this.px(g, dx + 26, dy + 4, 7, 1, '#FBBF24');
    } else if (st.prop === 'phreview') {
      // Public Health & Systematic Reviewer: IMD ward heatmap + PRISMA paper stack
      this.px(g, dx + 6, dy - 1, 4, 3, '#14B8A6');
      this.px(g, dx + 10, dy - 1, 3, 3, '#F43F5E');
      this.px(g, dx + 13, dy - 1, 3, 3, '#FBBF24');
      this.px(g, dx + 6, dy + 2, 5, 2, '#38BDF8');
      this.px(g, dx + 11, dy + 2, 5, 2, '#14B8A6');
      this.px(g, dx + 24, dy + 2, 10, 7, '#F8FAFC');
      this.px(g, dx + 25, dy + 4, 8, 1, '#0D9488');
      this.px(g, dx + 25, dy + 6, 6, 1, '#94A3B8');
    } else if (st.prop === 'quantstats') {
      // Quantitative & Statistician: dual monitors (code pipeline + bell curve / DAG)
      this.px(g, dx + 6, dy - 1, 7, 1, '#10B981');
      this.px(g, dx + 6, dy + 1, 9, 1, '#34D399');
      this.px(g, dx + 6, dy + 3, 5, 1, isWorking ? '#FBBF24' : '#10B981');
      this.px(g, dx + 21, dy - 2, 13, 8, '#0F172A');
      this.px(g, dx + 22, dy - 1, 11, 6, '#1E1B4B');
      this.px(g, dx + 23, dy + 3, 2, 1, '#818CF8');
      this.px(g, dx + 25, dy + 1, 4, 2, '#A5B4FC');
      this.px(g, dx + 29, dy + 3, 2, 1, '#818CF8');
    } else if (st.prop === 'mixed') {
      // Mixed Methods Researcher: Quant (emerald) + Qual (violet) merging into Joint Display (cyan)
      this.px(g, dx + 6, dy - 1, 4, 3, '#10B981');
      this.px(g, dx + 12, dy - 1, 4, 3, '#A78BFA');
      this.px(g, dx + 9, dy + 1, 4, 3, '#06B6D4');
      // Joint display grid notebook on desk
      this.px(g, dx + 23, dy + 2, 11, 7, '#F8FAFC');
      this.px(g, dx + 24, dy + 3, 4, 2, '#10B981');
      this.px(g, dx + 29, dy + 3, 4, 2, '#A78BFA');
      this.px(g, dx + 24, dy + 6, 9, 2, '#06B6D4');
    } else if (st.prop === 'ppie') {
      // PPIE Officer: Community speech bubbles + welcoming heart/people card + twin tea mugs
      this.px(g, dx + 6, dy - 1, 5, 3, '#EC4899');
      this.px(g, dx + 11, dy + 1, 5, 3, '#FBBF24');
      this.px(g, dx + 7, dy + 2, 4, 2, '#F472B6');
      // Community engagement board / twin mugs
      this.px(g, dx + 22, dy + 2, 9, 7, '#FDF2F8');
      this.px(g, dx + 24, dy + 4, 2, 2, '#EC4899');
      this.px(g, dx + 27, dy + 4, 2, 2, '#EC4899');
      this.px(g, dx + 25, dy + 6, 3, 2, '#EC4899');
      this.px(g, dx + 33, dy + 4, 4, 4, '#F8FAFC');
      this.px(g, dx + 34, dy + 4, 2, 2, '#92400E');
    } else if (st.prop === 'sticky') {
      // Qualitative Researcher: sticky notes cluster
      this.px(g, dx + 6, dy - 1, 4, 3, '#A78BFA');
      this.px(g, dx + 11, dy, 4, 3, '#FDE047');
      this.px(g, dx + 23, dy + 2, 4, 4, '#FDE047');
      this.px(g, dx + 28, dy + 2, 4, 4, '#C4B5FD');
      this.px(g, dx + 25, dy + 5, 4, 4, '#6EE7B7');
    } else if (st.prop === 'palette') {
      // Scientific Figure Designer: colour swatches & drawing tablet
      this.px(g, dx + 6, dy - 1, 3, 2, '#FB923C');
      this.px(g, dx + 10, dy - 1, 3, 2, '#38BDF8');
      this.px(g, dx + 6, dy + 2, 7, 2, '#14B8A6');
      this.px(g, dx + 23, dy + 2, 11, 7, '#1E293B');
      this.px(g, dx + 24, dy + 3, 9, 5, '#334155');
      this.px(g, dx + 25, dy + 5, 5, 1, '#FB923C');
    } else if (st.prop === 'redpen') {
      // Peer Reviewer #2: red markup + Rev #2 mug
      this.px(g, dx + 6, dy - 1, 9, 1, '#CBD5E1');
      this.px(g, dx + 6, dy + 1, 7, 1, '#F43F5E');
      this.px(g, dx + 6, dy + 3, 8, 1, '#F43F5E');
      this.px(g, dx + 27, dy + 3, 5, 5, '#F43F5E');
      this.px(g, dx + 24, dy + 6, 3, 1, '#FB7185');
    } else if (st.prop === 'docx') {
      // Academic Editor: Word .docx blue document + manuscript stack
      this.px(g, dx + 6, dy - 1, 10, 5, '#1D4ED8');
      this.px(g, dx + 7, dy, 8, 1, '#DBEAFE');
      this.px(g, dx + 7, dy + 2, 6, 1, '#93C5FD');
      this.px(g, dx + 24, dy + 2, 9, 7, '#F8FAFC');
      this.px(g, dx + 25, dy + 3, 7, 1, '#3B82F6');
      this.px(g, dx + 25, dy + 5, 6, 1, '#64748B');
    } else {
      // Lab Administrator: calendar & clipboard
      this.px(g, dx + 6, dy - 1, 10, 5, '#334155');
      this.px(g, dx + 7, dy, 3, 2, '#F59E0B');
      this.px(g, dx + 11, dy, 3, 2, '#10B981');
      this.px(g, dx + 25, dy + 2, 8, 7, '#B45309');
      this.px(g, dx + 26, dy + 3, 6, 5, '#FEF3C7');
    }

    if (isWorking) {
      this.px(g, dx + 5 + scanline * 2, dy - 2, 3, 1, monGlow);
    }

    if (deskW > 36 && st.prop !== 'redpen' && st.prop !== 'ppie') {
      this.px(g, dx + deskW - 5, dy + 1, 2, 2, isWorking ? '#10B981' : '#334155');
    }
  }

  private drawPackets(
    g: CanvasRenderingContext2D,
    packets: AnimatedPacket[],
    t: number,
  ): void {
    for (const p of packets) {
      const src =
        p.fromId === 'library' ? LIBRARY_ANCHOR : STATIONS[p.fromId] || STATIONS.pi;
      const dst =
        p.toId === 'library' ? LIBRARY_ANCHOR : STATIONS[p.toId] || STATIONS.pi;
      const u = p.progress;
      const ease = u < 0.5 ? 2 * u * u : 1 - Math.pow(-2 * u + 2, 2) / 2;

      const arcHeight = 24;
      const x = src.x + (dst.x - src.x) * ease;
      const y = src.y + (dst.y - src.y) * ease - Math.sin(ease * Math.PI) * arcHeight;

      for (let i = 1; i <= 4; i++) {
        const tu = Math.max(0, ease - i * 0.055);
        const tx = src.x + (dst.x - src.x) * tu;
        const ty = src.y + (dst.y - src.y) * tu - Math.sin(tu * Math.PI) * arcHeight;
        g.save();
        g.globalAlpha = 0.65 - i * 0.13;
        this.px(g, tx - 1, ty - 1, 3 - Math.floor(i / 2), 3 - Math.floor(i / 2), p.color);
        g.restore();
      }

      const bob = Math.sin(t * 20) * 0.6;
      const ex = Math.round(x - 5);
      const ey = Math.round(y - 4 + bob);
      g.save();
      g.globalAlpha = 0.35;
      this.px(g, ex - 2, ey - 2, 14, 12, p.color);
      g.restore();

      if (p.kind === 'library') {
        // Cute flying hardcover reference book packet
        this.px(g, ex, ey, 9, 9, '#0F172A');
        this.px(g, ex + 1, ey + 1, 7, 7, '#14B8A6');
        this.px(g, ex + 1, ey + 1, 2, 7, '#0F766E');
        this.px(g, ex + 3, ey + 2, 4, 2, '#FEF3C7');
        this.px(g, ex + 2, ey + 7, 6, 1, '#F8FAFC');
      } else {
        this.px(g, ex, ey, 10, 8, '#0F172A');
        this.px(g, ex + 1, ey + 1, 8, 6, '#F8FAFC');
        this.px(g, ex + 1, ey + 1, 8, 1, p.color);
        this.px(g, ex + 2, ey + 2, 2, 1, '#94A3B8');
        this.px(g, ex + 6, ey + 2, 2, 1, '#94A3B8');
        this.px(g, ex + 4, ey + 3, 2, 2, p.color);
      }
    }
  }

  private drawSparkles(
    g: CanvasRenderingContext2D,
    sparkles: CompletionSparkle[],
    nowMs: number,
  ): void {
    const dirs: [number, number][] = [
      [-1, -1.2], [-0.4, -1.6], [0.4, -1.6], [1, -1.2],
      [-1.3, -0.3], [1.3, -0.3], [-0.8, 0.5], [0.8, 0.5],
    ];
    for (const sp of sparkles) {
      const st = STATIONS[sp.agentId];
      if (!st) continue;
      const prog = Math.min(1, (nowMs - sp.startedAt) / sp.durationMs);
      const alpha = Math.max(0, 1 - prog);
      const dist = 6 + prog * 18;
      g.save();
      g.globalAlpha = alpha;
      dirs.forEach(([dx, dy], idx) => {
        const px0 = st.x + dx * dist;
        const py0 = st.y - 16 + dy * dist + prog * prog * 8;
        const col = idx % 3 === 0 ? '#10B981' : idx % 3 === 1 ? '#FBBF24' : sp.color;
        this.px(g, px0, py0, 2, 2, col);
      });
      g.restore();
    }
  }

  private drawCrispOverlays(
    ctx: CanvasRenderingContext2D,
    state: RenderState,
    cssW: number,
    cssH: number,
    nowMs: number,
  ): void {
    const sx = cssW / VIRTUAL_W;
    const sy = cssH / VIRTUAL_H;
    const scale = Math.min(sx, sy);

    // 1. Crisp Whiteboard Title
    const boardFont = Math.max(8, Math.min(13, Math.round(6.6 * scale)));
    ctx.font = `700 ${boardFont}px ui-monospace, SFMono-Regular, Menlo, Monaco, Consolas, monospace`;
    ctx.textAlign = 'center';
    ctx.textBaseline = 'middle';
    ctx.fillStyle = '#F1F5F9';
    ctx.fillText('BRUMMIE RESEARCHER LAB', 256 * sx, 16.5 * sy);

    // 1a. Crisp Lab Library plaque on the Bookshelf
    const libPlaqueFont = Math.max(7, Math.min(9.5, Math.round(4.6 * scale)));
    ctx.font = `700 ${libPlaqueFont}px ui-monospace, SFMono-Regular, Menlo, Monaco, Consolas, monospace`;
    const libLabel = state.libraryCount > 0 ? `LIBRARY (${state.libraryCount})` : 'LIBRARY';
    const lpw = Math.ceil(ctx.measureText(libLabel).width + 8);
    const lph = Math.max(11, Math.round(libPlaqueFont + 4));
    const lpx = Math.round(LIBRARY_ANCHOR.x * sx - lpw / 2);
    const lpy = Math.round((LIBRARY_BOX.y + LIBRARY_BOX.h - 2) * sy);
    ctx.fillStyle = state.libraryActive ? '#0F766E' : 'rgba(15, 23, 42, 0.92)';
    ctx.beginPath();
    ctx.roundRect(lpx, lpy, lpw, lph, 3);
    ctx.fill();
    ctx.strokeStyle = state.libraryHovered || state.libraryActive ? '#FBBF24' : 'rgba(251, 191, 36, 0.5)';
    ctx.lineWidth = 1;
    ctx.stroke();
    ctx.fillStyle = '#FEF3C7';
    ctx.textAlign = 'center';
    ctx.textBaseline = 'middle';
    ctx.fillText(libLabel, lpx + lpw / 2, lpy + lph / 2 + 0.5);

    if (state.libraryHovered) {
      const tipFont = Math.max(8.5, Math.min(11, Math.round(5.6 * scale)));
      ctx.font = `600 ${tipFont}px -apple-system, BlinkMacSystemFont, "Segoe UI", system-ui, sans-serif`;
      const tip = `Lab Library (${state.libraryCount} refs) · Click to browse`;
      const tw = Math.ceil(ctx.measureText(tip).width + 14);
      const th = Math.max(16, Math.round(tipFont + 7));
      const tx = Math.max(6, Math.min(cssW - tw - 6, Math.round(LIBRARY_ANCHOR.x * sx - tw / 2)));
      const ty = Math.round((LIBRARY_BOX.y + LIBRARY_BOX.h + 11) * sy);
      ctx.fillStyle = '#F8FAFC';
      ctx.beginPath();
      ctx.roundRect(tx, ty, tw, th, 5);
      ctx.fill();
      ctx.strokeStyle = '#0F172A';
      ctx.lineWidth = 1.25;
      ctx.stroke();
      ctx.fillStyle = '#0F172A';
      ctx.fillText(tip, tx + tw / 2, ty + th / 2 + 0.5);
    }

    // 1b. Crisp Wing Name Headers tucked into each mat's top strip
    const wingFont = Math.max(7.5, Math.min(10.5, Math.round(4.9 * scale)));
    ctx.font = `700 ${wingFont}px ui-monospace, SFMono-Regular, Menlo, Monaco, Consolas, monospace`;
    ctx.textBaseline = 'middle';

    ctx.textAlign = 'left';
    ctx.fillStyle = '#BFDBFE';
    ctx.fillText('PUBLISHING & GOVERNANCE WING', 38 * sx, 56.5 * sy);

    ctx.fillStyle = '#99F6E4';
    ctx.fillText('EMPIRICAL & POLICY WING', 38 * sx, 215.5 * sy);

    ctx.textAlign = 'center';
    ctx.fillStyle = '#FBCFE8';
    ctx.fillText('COMMUNITY & PPIE', 439 * sx, 56.5 * sy);

    // 2. Crisp Full-Name Multi-Line Station Badges
    const tagFont = Math.max(8.5, Math.min(12, Math.round(5.9 * scale)));
    const lineH = Math.round(tagFont * 1.18);
    ctx.font = `700 ${tagFont}px -apple-system, BlinkMacSystemFont, "Segoe UI", system-ui, sans-serif`;
    ctx.textAlign = 'center';
    ctx.textBaseline = 'middle';

    for (const st of Object.values(STATIONS)) {
      const agent = state.agents.get(st.id);
      if (!agent) continue;

      const isPI = st.id === 'pi';
      const isWorking = agent.status === 'working';
      const isDone = agent.status === 'done';
      const isSelected = state.selectedId === st.id;

      const lines = st.labelLines;
      let maxLineW = 0;
      for (const ln of lines) {
        maxLineW = Math.max(maxLineW, ctx.measureText(ln).width);
      }

      const padX = Math.max(6, Math.round(4 * scale));
      const padY = Math.max(3, Math.round(2 * scale));
      const dotSpace = Math.max(7, Math.round(5 * scale));
      const badgeW = Math.ceil(maxLineW + padX * 2 + dotSpace);
      const badgeH = Math.ceil(lines.length * lineH + padY * 2);
      const deskH = isPI ? 20 : 16;

      let cx = st.x * sx;
      const topY = (st.y - 2 + deskH + 2.5) * sy;
      cx = Math.max(badgeW / 2 + 4, Math.min(cssW - badgeW / 2 - 4, cx));
      const bx = Math.round(cx - badgeW / 2);
      const by = Math.round(Math.min(cssH - badgeH - 3, topY));

      const accent = isDone ? '#10B981' : agent.accent;

      ctx.fillStyle = isWorking || isSelected
        ? 'rgba(10, 19, 34, 0.96)'
        : 'rgba(10, 19, 34, 0.90)';
      ctx.beginPath();
      ctx.roundRect(bx, by, badgeW, badgeH, 4);
      ctx.fill();

      ctx.strokeStyle = isSelected
        ? '#F8FAFC'
        : isWorking
          ? accent
          : 'rgba(148, 163, 184, 0.36)';
      ctx.lineWidth = isSelected || isWorking ? 1.25 : 1;
      ctx.stroke();

      // Status dot on left
      const dotR = Math.max(2.1, Math.min(3.1, tagFont * 0.25));
      ctx.fillStyle = isWorking || isDone ? accent : '#64748B';
      ctx.beginPath();
      ctx.arc(bx + padX + 1, by + badgeH / 2, dotR, 0, Math.PI * 2);
      ctx.fill();

      // Full-name text lines
      ctx.fillStyle = isWorking || isSelected ? '#FFFFFF' : '#E2E8F0';
      const textCenterX = bx + padX + dotSpace + (badgeW - padX * 2 - dotSpace) / 2;
      const firstLineY = by + padY + lineH / 2;
      lines.forEach((ln, idx) => {
        ctx.fillText(ln, textCenterX, firstLineY + idx * lineH + 0.5);
      });
    }

    // 3. Crisp High-DPI Live Working Action Pills + Temporary Message Speech Bubbles
    const messageBubbles: SpeechBubble[] = state.bubbles.filter((b) => b.expiresAt > nowMs);
    const msgAgentIds = new Set(messageBubbles.map((b) => b.agentId));

    // Add persistent compact dark action pills for any actively working sprite without a message bubble
    interface OverlayBubble {
      agentId: string;
      text: string;
      color: string;
      kind: 'message' | 'working' | 'hover';
    }
    const items: OverlayBubble[] = [];

    for (const st of Object.values(STATIONS)) {
      const ag = state.agents.get(st.id);
      if (!ag) continue;
      if (msgAgentIds.has(st.id)) continue;
      if (ag.status === 'working' && ag.activity) {
        items.push({
          agentId: ag.id,
          text: ag.activity,
          color: ag.accent,
          kind: 'working',
        });
      }
    }

    if (
      state.hoveredId &&
      !msgAgentIds.has(state.hoveredId) &&
      !items.some((i) => i.agentId === state.hoveredId)
    ) {
      const ag = state.agents.get(state.hoveredId);
      if (ag) {
        const hoverText =
          ag.status === 'idle'
            ? `${ag.name} · Click to inspect`
            : `${ag.activity || ag.name} · Click`;
        items.push({
          agentId: ag.id,
          text: hoverText,
          color: ag.accent,
          kind: 'hover',
        });
      }
    }

    for (const b of messageBubbles.slice(-3)) {
      items.push({
        agentId: b.agentId,
        text: b.text,
        color: b.color,
        kind: 'message',
      });
    }

    const placedBoxes: { x: number; y: number; w: number; h: number }[] = [];
    const pulseOn = Math.floor(nowMs / 450) % 2 === 0;

    for (const item of items) {
      const st = STATIONS[item.agentId];
      if (!st) continue;

      const isWorkingPill = item.kind === 'working';
      const maxChars = isWorkingPill ? 24 : 34;
      const text =
        item.text.length > maxChars ? item.text.slice(0, maxChars - 1) + '…' : item.text;

      const bubbleFont = isWorkingPill
        ? Math.max(8.5, Math.min(11, Math.round(5.6 * scale)))
        : Math.max(9.5, Math.min(12.5, Math.round(6.3 * scale)));
      ctx.font = `600 ${bubbleFont}px -apple-system, BlinkMacSystemFont, "Segoe UI", system-ui, sans-serif`;
      ctx.textAlign = 'left';
      ctx.textBaseline = 'middle';

      const tw = ctx.measureText(text).width;
      const bw = Math.ceil(tw + (isWorkingPill ? 20 : 18));
      const bh = isWorkingPill
        ? Math.max(16, Math.round(bubbleFont + 8))
        : Math.max(20, Math.round(bubbleFont + 10));

      let bx = Math.round(st.x * sx - bw / 2);
      bx = Math.max(6, Math.min(cssW - bw - 6, bx));
      let by = Math.max(5, Math.round((st.y - 36) * sy - bh * 0.35));

      // Gentle vertical anti-overlap nudge if two neighbouring desks are active
      for (const prev of placedBoxes) {
        const overlapX = bx < prev.x + prev.w + 4 && bx + bw + 4 > prev.x;
        const overlapY = by < prev.y + prev.h + 3 && by + bh + 3 > prev.y;
        if (overlapX && overlapY) {
          by = Math.max(4, prev.y - bh - 4);
        }
      }
      placedBoxes.push({ x: bx, y: by, w: bw, h: bh });

      const tipX = Math.max(bx + 9, Math.min(bx + bw - 9, st.x * sx));

      if (isWorkingPill) {
        // Sleek dark live-action pill with pulsing coloured dot
        ctx.fillStyle = 'rgba(0, 0, 0, 0.32)';
        ctx.beginPath();
        ctx.roundRect(bx + 1, by + 2, bw, bh, 999);
        ctx.fill();

        ctx.fillStyle = 'rgba(11, 22, 39, 0.94)';
        ctx.beginPath();
        ctx.roundRect(bx, by, bw, bh, 999);
        ctx.fill();
        ctx.strokeStyle = item.color;
        ctx.lineWidth = 1.15;
        ctx.stroke();

        // Subtle pointer tick
        ctx.fillStyle = 'rgba(11, 22, 39, 0.94)';
        ctx.beginPath();
        ctx.moveTo(tipX - 3, by + bh - 0.5);
        ctx.lineTo(tipX + 3, by + bh - 0.5);
        ctx.lineTo(tipX, by + bh + 3.5);
        ctx.closePath();
        ctx.fill();

        // Pulsing status dot
        ctx.fillStyle = item.color;
        ctx.globalAlpha = pulseOn ? 1 : 0.45;
        ctx.beginPath();
        ctx.arc(bx + 8, by + bh / 2, 2.5, 0, Math.PI * 2);
        ctx.fill();
        ctx.globalAlpha = 1;

        ctx.fillStyle = '#F1F5F9';
        ctx.fillText(text, bx + 14, by + bh / 2 + 0.5);
      } else {
        // Crisp white message / hover speech bubble
        ctx.fillStyle = 'rgba(0, 0, 0, 0.35)';
        ctx.beginPath();
        ctx.roundRect(bx + 1, by + 2, bw, bh, 5);
        ctx.fill();

        ctx.fillStyle = '#F8FAFC';
        ctx.beginPath();
        ctx.roundRect(bx, by, bw, bh, 5);
        ctx.fill();
        ctx.strokeStyle = '#0F172A';
        ctx.lineWidth = 1.5;
        ctx.stroke();

        ctx.fillStyle = item.color;
        ctx.beginPath();
        ctx.roundRect(bx + 1, by + 1, 4, bh - 2, [4, 0, 0, 4]);
        ctx.fill();

        ctx.fillStyle = '#F8FAFC';
        ctx.beginPath();
        ctx.moveTo(tipX - 4, by + bh - 1);
        ctx.lineTo(tipX + 4, by + bh - 1);
        ctx.lineTo(tipX, by + bh + 5);
        ctx.closePath();
        ctx.fill();
        ctx.strokeStyle = '#0F172A';
        ctx.lineWidth = 1.2;
        ctx.beginPath();
        ctx.moveTo(tipX - 4, by + bh);
        ctx.lineTo(tipX, by + bh + 5);
        ctx.lineTo(tipX + 4, by + bh);
        ctx.stroke();

        ctx.fillStyle = '#0F172A';
        ctx.fillText(text, bx + 10, by + bh / 2 + 0.5);
      }
    }

    // 4. Cute crisp micro-bubble above the ginger office cat when petted
    if (nowMs < this.catPetUntilMs) {
      const catFont = Math.max(8.5, Math.min(11, Math.round(5.6 * scale)));
      ctx.font = `700 ${catFont}px -apple-system, BlinkMacSystemFont, "Segoe UI", system-ui, sans-serif`;
      ctx.textAlign = 'center';
      ctx.textBaseline = 'middle';
      const label = this.catPetText;
      const bw = Math.ceil(ctx.measureText(label).width + 14);
      const bh = Math.max(15, Math.round(catFont + 7));
      const bx = Math.max(6, Math.min(cssW - bw - 6, Math.round(this.catX * sx - bw / 2)));
      const by = Math.max(6, Math.round((this.catY - 22) * sy - bh));

      ctx.fillStyle = '#FFF7ED';
      ctx.beginPath();
      ctx.roundRect(bx, by, bw, bh, 999);
      ctx.fill();
      ctx.strokeStyle = '#F97316';
      ctx.lineWidth = 1.25;
      ctx.stroke();

      ctx.fillStyle = '#9A3412';
      ctx.fillText(label, bx + bw / 2, by + bh / 2 + 0.5);
    }
  }
}
