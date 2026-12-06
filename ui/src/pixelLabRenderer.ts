import type {
  AnimatedPacket,
  ArrivalRipple,
  BrandKitSummary,
  CompletionSparkle,
  LabAgent,
  SpeechBubble,
} from './types';

export const VIRTUAL_W = 512;
export const FLAT_W = 824;
export const VIRTUAL_H = 316;

export type LabViewMode = 'floors' | 'flat';

interface StationLayout {
  id: string;
  floor: 1 | 2;
  x: number;
  y: number;
  flatX?: number;
  flatY?: number;
  skin: string;
  hair: string;
  hairStyle: 'short' | 'bun' | 'curly' | 'parted' | 'bob' | 'spiky';
  glasses?: boolean;
  headset?: boolean;
  labelLines: string[];
  shortLabel?: string;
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
    | 'mixed'
    | 'comms'
    | 'webnews'
    | 'videoreels'
    | 'factcheck';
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
    floor: 1,
    x: 256,
    y: 158,
    skin: '#D69E72',
    hair: '#1E293B',
    hairStyle: 'short',
    labelLines: ['Principal Investigator'],
    prop: 'pi',
  },
  // --- Floor 1 Top Wing ---
  'peer-reviewer': {
    id: 'peer-reviewer',
    floor: 1,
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
    floor: 1,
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
    floor: 1,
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
    floor: 1,
    x: 440,
    y: 86,
    skin: '#E0AC84',
    hair: '#312E81',
    hairStyle: 'bob',
    headset: true,
    labelLines: ['Qualitative', 'Researcher'],
    prop: 'sticky',
  },
  // --- Floor 1 Middle Flanks ---
  'scientific-figure-designer': {
    id: 'scientific-figure-designer',
    floor: 1,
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
    floor: 1,
    x: 440,
    y: 164,
    skin: '#C98A5B',
    hair: '#1C1917',
    hairStyle: 'curly',
    labelLines: ['PPIE Officer'],
    prop: 'ppie',
  },
  // --- Floor 1 Bottom Wing ---
  'public-health-reviewer': {
    id: 'public-health-reviewer',
    floor: 1,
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
    floor: 1,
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
    floor: 1,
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
    floor: 1,
    x: 440,
    y: 244,
    skin: '#F1C29B',
    hair: '#1E293B',
    hairStyle: 'parted',
    headset: true,
    labelLines: ['Mixed Methods', 'Researcher'],
    prop: 'mixed',
  },
  // --- Floor 2: Creative Comms Studio ---
  'comms-manager': {
    id: 'comms-manager',
    floor: 2,
    x: 256,
    y: 162,
    flatX: 576,
    flatY: 164,
    skin: '#C98A5B',
    hair: '#1E293B',
    hairStyle: 'parted',
    headset: true,
    labelLines: ['Comms Manager'],
    shortLabel: 'Comms Mgr',
    prop: 'comms',
  },
  'web-newsletter-designer': {
    id: 'web-newsletter-designer',
    floor: 2,
    x: 122,
    y: 92,
    flatX: 748,
    flatY: 84,
    skin: '#ECC4A0',
    hair: '#0F172A',
    hairStyle: 'bob',
    glasses: true,
    labelLines: ['Web & Newsletter', 'Designer'],
    shortLabel: 'Web & News',
    prop: 'webnews',
  },
  'fact-language-checker': {
    id: 'fact-language-checker',
    floor: 2,
    x: 356,
    y: 92,
    flatX: 576,
    flatY: 84,
    skin: '#A5694F',
    hair: '#3F2718',
    hairStyle: 'bun',
    glasses: true,
    labelLines: ['Fact & Language', 'Checker'],
    shortLabel: 'Fact & Lang',
    prop: 'factcheck',
  },
  'video-reels-producer': {
    id: 'video-reels-producer',
    floor: 2,
    x: 186,
    y: 242,
    flatX: 748,
    flatY: 244,
    skin: '#D69E72',
    hair: '#312E81',
    hairStyle: 'spiky',
    headset: true,
    labelLines: ['Video & Reels', 'Producer'],
    shortLabel: 'Video/Reels',
    prop: 'videoreels',
  },
};

export interface RenderState {
  viewMode: LabViewMode;
  activeFloor: 1 | 2;
  agents: Map<string, LabAgent>;
  brands: BrandKitSummary[];
  packets: AnimatedPacket[];
  ripples: ArrivalRipple[];
  sparkles: CompletionSparkle[];
  bubbles: SpeechBubble[];
  selectedId: string | null;
  hoveredId: string | null;
  libraryCount: number;
  libraryHovered: boolean;
  libraryActive: boolean;
  stairsHovered: boolean;
  wallSwitchHovered: boolean;
  brandWallHovered: boolean;
  styleShelfHovered: boolean;
  lightMode: boolean;
}

const LIBRARY_BOX = { x: 348, y: 7, w: 56, h: 36 };
const LIBRARY_ANCHOR = { x: 376, y: 26 };
const STAIRS_F1_BOX = { x: 132, y: 8, w: 34, h: 35 };
const STAIRS_F1_ANCHOR = { x: 149, y: 26 };
const STAIRS_F2_BOX = { x: 446, y: 52, w: 52, h: 44 };
const STAIRS_F2_ANCHOR = { x: 472, y: 74 };
const WALL_SWITCH_F1_BOX = { x: 488, y: 11, w: 18, h: 24 };
const WALL_SWITCH_F2_BOX = { x: 474, y: 11, w: 18, h: 24 };
const BRAND_WALL_BOX = { x: 294, y: 8, w: 62, h: 31 };
const STYLE_SHELF_BOX = { x: 368, y: 8, w: 54, h: 31 };
const FLAT_BRAND_WALL_BOX = { x: 678, y: 8, w: 60, h: 31 };
const FLAT_STYLE_SHELF_BOX = { x: 748, y: 8, w: 54, h: 31 };

function stationPos(st: StationLayout, viewMode: LabViewMode): { x: number; y: number } {
  if (viewMode === 'flat' && st.flatX !== undefined && st.flatY !== undefined) {
    return { x: st.flatX, y: st.flatY };
  }
  return { x: st.x, y: st.y };
}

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

  private _virtualW(viewMode: LabViewMode): number {
    return viewMode === 'flat' ? FLAT_W : VIRTUAL_W;
  }

  getAgentAtClientPoint(
    clientX: number,
    clientY: number,
    floor: 1 | 2 = 1,
    viewMode: LabViewMode = 'floors',
  ): string | null {
    const rect = this.canvas.getBoundingClientRect();
    if (rect.width === 0 || rect.height === 0) return null;
    const vw = this._virtualW(viewMode);
    const vx = ((clientX - rect.left) / rect.width) * vw;
    const vy = ((clientY - rect.top) / rect.height) * VIRTUAL_H;

    let bestId: string | null = null;
    let bestDist = 34;
    for (const st of Object.values(STATIONS)) {
      if (viewMode === 'floors' && st.floor !== floor) continue;
      const pos = stationPos(st, viewMode);
      const dx = vx - pos.x;
      const dy = vy - pos.y;
      const dist = Math.hypot(dx, dy);
      const hitRadius = st.id === 'pi' || st.id === 'comms-manager' ? 36 : 30;
      if (dist < hitRadius && dist < bestDist) {
        bestDist = dist;
        bestId = st.id;
      }
    }
    return bestId;
  }

  private _pointInBox(
    clientX: number,
    clientY: number,
    box: { x: number; y: number; w: number; h: number },
    pad = 4,
    viewMode: LabViewMode = 'floors',
  ): boolean {
    const rect = this.canvas.getBoundingClientRect();
    if (rect.width === 0 || rect.height === 0) return false;
    const vw = this._virtualW(viewMode);
    const vx = ((clientX - rect.left) / rect.width) * vw;
    const vy = ((clientY - rect.top) / rect.height) * VIRTUAL_H;
    return vx >= box.x - pad && vx <= box.x + box.w + pad && vy >= box.y - pad && vy <= box.y + box.h + pad;
  }

  isLibraryAtClientPoint(
    clientX: number,
    clientY: number,
    floor: 1 | 2 = 1,
    viewMode: LabViewMode = 'floors',
  ): boolean {
    if (viewMode === 'floors' && floor !== 1) return false;
    return this._pointInBox(clientX, clientY, LIBRARY_BOX, 4, viewMode);
  }

  isStairsAtClientPoint(
    clientX: number,
    clientY: number,
    floor: 1 | 2 = 1,
    viewMode: LabViewMode = 'floors',
  ): boolean {
    if (viewMode === 'flat') return false;
    return this._pointInBox(clientX, clientY, floor === 1 ? STAIRS_F1_BOX : STAIRS_F2_BOX, 4, viewMode);
  }

  isWallSwitchAtClientPoint(
    clientX: number,
    clientY: number,
    floor: 1 | 2 = 1,
    viewMode: LabViewMode = 'floors',
  ): boolean {
    const box = viewMode === 'flat' || floor === 1 ? WALL_SWITCH_F1_BOX : WALL_SWITCH_F2_BOX;
    return this._pointInBox(clientX, clientY, box, 5, viewMode);
  }

  isBrandWallAtClientPoint(
    clientX: number,
    clientY: number,
    floor: 1 | 2 = 1,
    viewMode: LabViewMode = 'floors',
  ): boolean {
    if (viewMode === 'flat') return this._pointInBox(clientX, clientY, FLAT_BRAND_WALL_BOX, 4, viewMode);
    if (floor !== 2) return false;
    return this._pointInBox(clientX, clientY, BRAND_WALL_BOX, 4, viewMode);
  }

  isStyleShelfAtClientPoint(
    clientX: number,
    clientY: number,
    floor: 1 | 2 = 1,
    viewMode: LabViewMode = 'floors',
  ): boolean {
    if (viewMode === 'flat') return this._pointInBox(clientX, clientY, FLAT_STYLE_SHELF_BOX, 4, viewMode);
    if (floor !== 2) return false;
    return this._pointInBox(clientX, clientY, STYLE_SHELF_BOX, 4, viewMode);
  }

  isCatAtClientPoint(clientX: number, clientY: number, viewMode: LabViewMode = 'floors'): boolean {
    const rect = this.canvas.getBoundingClientRect();
    if (rect.width === 0 || rect.height === 0) return false;
    const vw = this._virtualW(viewMode);
    const vx = ((clientX - rect.left) / rect.width) * vw;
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
    const vw = this._virtualW(state.viewMode);
    if (this.offscreen.width !== vw) {
      this.offscreen.width = vw;
      this.octx.imageSmoothingEnabled = false;
    }
    const g = this.octx;
    const t = nowMs / 1000;

    // Advance the office ginger cat smoothly
    this.updateOfficeCat(state, nowMs);

    // 1. Room background & floor
    if (state.viewMode === 'flat') {
      this.drawRoom(g, t, state);
      this.drawWingMats(g, state.lightMode);
      this.drawFloorCircuits(g, state, t);
      this.drawCentralRug(g, state.lightMode);
      this.drawWingDecorations(g, t, state.lightMode);
      this.drawFlatCommsWing(g, t, state);
      this.drawWallViewSwitch(g, WALL_SWITCH_F1_BOX, 'flat', state.wallSwitchHovered);
    } else if (state.activeFloor === 2) {
      this.drawCommsStudioRoom(g, t, state);
      this.drawCommsStudioMats(g, state.lightMode);
      this.drawFloor2Circuits(g, state, t);
      this.drawCommsStudioDecorations(g, t, state);
      this.drawWallViewSwitch(g, WALL_SWITCH_F2_BOX, 'floors', state.wallSwitchHovered);
    } else {
      this.drawRoom(g, t, state);
      this.drawWingMats(g, state.lightMode);
      this.drawFloorCircuits(g, state, t);
      this.drawCentralRug(g, state.lightMode);
      this.drawWingDecorations(g, t, state.lightMode);
      this.drawWallViewSwitch(g, WALL_SWITCH_F1_BOX, 'floors', state.wallSwitchHovered);
    }

    // 4. Arrival ripples on the active view
    this.drawRipples(g, state.ripples, nowMs, state.activeFloor, state.viewMode);

    // 5. Sort visible stations AND the office ginger cat back-to-front by Y
    const orderedStations = Object.values(STATIONS)
      .filter((s) => state.viewMode === 'flat' || s.floor === state.activeFloor)
      .sort((a, b) => stationPos(a, state.viewMode).y - stationPos(b, state.viewMode).y);
    let catDrawn = false;
    for (const st of orderedStations) {
      const pos = stationPos(st, state.viewMode);
      if (!catDrawn && this.catY < pos.y + 4) {
        this.drawOfficeCat(g, t, nowMs);
        catDrawn = true;
      }
      const agent = state.agents.get(st.id);
      if (!agent) continue;
      const drawSt = pos.x === st.x && pos.y === st.y ? st : { ...st, x: pos.x, y: pos.y };
      this.drawStation(
        g,
        drawSt,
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
    this.drawPackets(g, state.packets, t, state.activeFloor, state.viewMode);
    this.drawSparkles(g, state.sparkles, nowMs, state.activeFloor, state.viewMode);

    // Sync main canvas backing store to native DPR (capped safely under high zoom) so overlays stay Retina-sharp
    const baseDpr = Math.max(1, Math.min(3, window.devicePixelRatio || 1));
    const rect = this.canvas.getBoundingClientRect();
    const cssW = rect.width > 20 ? rect.width : vw * 2;
    const cssH = rect.height > 20 ? rect.height : VIRTUAL_H * 2;
    const dpr = Math.max(1, Math.min(baseDpr, 3200 / Math.max(1, cssW)));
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
      vw,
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

    // --- Floor 1 Staircase Doorway UP to Floor 2 (Comms Studio — hidden in Flat mode!) ---
    if (state.viewMode === 'floors') {
      const sx = STAIRS_F1_BOX.x;
      const sy = STAIRS_F1_BOX.y;
      const sw = STAIRS_F1_BOX.w;
      const sh = STAIRS_F1_BOX.h;
      if (state.stairsHovered) {
        this.px(g, sx - 2, sy - 1, sw + 4, sh + 2, '#F97316');
      }
      this.px(g, sx, sy, sw, sh, '#0F172A');
      this.px(g, sx + 2, sy + 2, sw - 4, sh - 2, '#1E293B');
      for (let step = 0; step < 6; step++) {
        const ty = sy + sh - 5 - step * 4;
        const inset = step * 2;
        this.px(g, sx + 4 + inset, ty, sw - 8 - inset, 2, step % 2 === 0 ? '#94A3B8' : '#64748B');
      }
      this.px(g, sx + 12, sy + 4, sw - 16, 4, 'rgba(249, 115, 22, 0.35)');
      this.px(g, sx + 6, sy + 6, 1, 3, '#FB923C');
      this.px(g, sx + 5, sy + 7, 3, 1, '#FB923C');
    }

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
    // 4. Visualisation Hub (left flank: Scientific Figure Designer)
    drawMat(
      12,
      127,
      108,
      74,
      `rgba(54, 28, 16, ${a})`,
      'rgba(253, 186, 116, 0.38)',
      'rgba(251, 146, 60, 0.24)',
    );
  }

  private drawWingDecorations(
    g: CanvasRenderingContext2D,
    t: number,
    lightMode: boolean,
  ): void {
    const shadow = 'rgba(0, 0, 0, 0.26)';
    const woodDark = '#5C3A21';
    const woodMid = '#854D27';
    const woodTop = '#A1623B';

    // =========================================================================
    // 1. PUBLISHING & GOVERNANCE WING (top mat: x 32..360, y 49..117)
    // =========================================================================

    // 1A. Manuscript Side Table, Glowing Brass Banker's Lamp & Red Wax-Seal Tray (x: 120..146, y: 74..98)
    {
      const tx = 120;
      const ty = 78;
      // Soft lamp light pool on mat
      g.save();
      g.fillStyle = '#FDE047';
      g.globalAlpha = 0.12 + 0.03 * Math.sin(t * 2.5);
      g.beginPath();
      g.ellipse(tx + 19, ty + 3, 12, 8, 0, 0, Math.PI * 2);
      g.fill();
      g.restore();

      // Side table body & shadow
      this.px(g, tx + 1, ty + 16, 24, 2, shadow);
      this.px(g, tx + 2, ty + 12, 2, 5, woodDark);
      this.px(g, tx + 22, ty + 12, 2, 5, woodDark);
      this.px(g, tx, ty + 6, 26, 7, woodMid);
      this.px(g, tx, ty + 6, 26, 2, woodTop);
      this.px(g, tx + 2, ty + 9, 22, 1, woodDark);

      // Stack of peer-reviewed manuscripts + crimson bookmark ribbon
      this.px(g, tx + 2, ty + 1, 9, 6, '#E2E8F0');
      this.px(g, tx + 2, ty + 1, 9, 1, '#FFFFFF');
      this.px(g, tx + 3, ty + 3, 7, 1, '#94A3B8');
      this.px(g, tx + 3, ty + 5, 6, 1, '#94A3B8');
      this.px(g, tx + 9, ty + 2, 1, 6, '#F43F5E'); // ribbon bookmark

      // Tiny crimson "Accepted" stamp & ink pad
      this.px(g, tx + 12, ty + 4, 4, 3, '#BE123C');
      this.px(g, tx + 13, ty + 2, 2, 2, '#92400E');

      // Classic green-and-brass banker's desk lamp
      this.px(g, tx + 18, ty + 5, 5, 2, '#D97706');
      this.px(g, tx + 20, ty + 1, 1, 4, '#FBBF24');
      this.px(g, tx + 17, ty - 2, 7, 3, '#10B981');
      this.px(g, tx + 18, ty - 2, 5, 1, '#34D399');
      this.px(g, tx + 18, ty + 1, 5, 1, '#FEF08A');
    }

    // 1B. Ethics/GDPR Archive Filing Cabinet & Gold Citation Trophy (x: 245..267, y: 69..97)
    {
      const cx = 246;
      const cy = 76;
      this.px(g, cx + 1, cy + 19, 20, 2, shadow);
      // Two-drawer slate archive cabinet
      this.px(g, cx, cy, 20, 19, lightMode ? '#475569' : '#334155');
      this.px(g, cx, cy, 20, 2, '#64748B');
      this.px(g, cx + 2, cy + 3, 16, 6, '#1E293B');
      this.px(g, cx + 7, cy + 5, 6, 2, '#CBD5E1'); // top drawer handle
      this.px(g, cx + 15, cy + 4, 2, 2, '#10B981'); // green GDPR lock light
      this.px(g, cx + 2, cy + 11, 16, 6, '#1E293B');
      this.px(g, cx + 7, cy + 13, 6, 2, '#CBD5E1'); // bottom drawer handle
      // Colour-coded folder tabs peeking from top drawer edge
      this.px(g, cx + 3, cy + 2, 3, 1, '#38BDF8');
      this.px(g, cx + 7, cy + 2, 3, 1, '#FBBF24');
      this.px(g, cx + 11, cy + 2, 3, 1, '#F43F5E');

      // Gold Citation Trophy perched on top of cabinet (team reward!)
      this.px(g, cx + 6, cy - 2, 8, 2, '#78350F'); // plinth
      this.px(g, cx + 9, cy - 4, 2, 2, '#D97706'); // stem
      this.px(g, cx + 7, cy - 8, 6, 4, '#FBBF24'); // cup
      this.px(g, cx + 6, cy - 7, 1, 2, '#F59E0B'); // left handle
      this.px(g, cx + 13, cy - 7, 1, 2, '#F59E0B'); // right handle
      if (Math.floor(t * 2.4) % 3 === 0) {
        this.px(g, cx + 8, cy - 7, 1, 1, '#FEF9C3'); // gentle gold glint
      }
    }

    // =========================================================================
    // 2. COMMUNITY & PPIE WING (right mat: x 388..490, y 49..293)
    // =========================================================================

    // 2A-left. Community Tea & Biscuit Round Table (x: 395..416, y: 122..139)
    {
      const rx = 396;
      const ry = 124;
      this.px(g, rx + 2, ry + 13, 16, 2, shadow);
      this.px(g, rx + 8, ry + 10, 4, 4, woodDark);
      // Warm round table top
      this.px(g, rx + 2, ry + 2, 16, 9, woodMid);
      this.px(g, rx + 4, ry + 1, 12, 11, woodTop);
      this.px(g, rx + 5, ry + 2, 10, 8, '#B47249');
      // Teal teapot + two mugs + custard-cream biscuit plate
      this.px(g, rx + 5, ry + 3, 5, 4, '#14B8A6');
      this.px(g, rx + 6, ry + 2, 3, 1, '#2DD4BF');
      this.px(g, rx + 10, ry + 4, 1, 2, '#0F766E'); // spout
      // Steaming mug & biscuit plate
      this.px(g, rx + 12, ry + 3, 3, 3, '#F8FAFC');
      this.px(g, rx + 13, ry + 4, 1, 1, '#92400E');
      const teaSteam = Math.floor(t * 2.5) % 3;
      this.px(g, rx + 13, ry + 1 - teaSteam, 1, 1, 'rgba(248,250,252,0.65)');
      // Biscuit plate
      this.px(g, rx + 7, ry + 7, 6, 3, '#F1F5F9');
      this.px(g, rx + 8, ry + 8, 2, 1, '#FBBF24');
      this.px(g, rx + 10, ry + 8, 2, 1, '#D97706');
    }

    // 2A-right. Thematic Sticky-Note Pinboard Easel (x: 466..484, y: 118..140)
    {
      const px0 = 467;
      const py0 = 119;
      this.px(g, px0 + 1, py0 + 19, 15, 2, shadow);
      // Easel legs
      this.px(g, px0 + 2, py0 + 14, 2, 6, woodDark);
      this.px(g, px0 + 13, py0 + 14, 2, 6, woodDark);
      // Corkboard frame & backing
      this.px(g, px0, py0, 17, 15, woodMid);
      this.px(g, px0 + 2, py0 + 2, 13, 11, '#D6A46E');
      // Colourful reflexive thematic coding sticky notes
      this.px(g, px0 + 3, py0 + 3, 3, 3, '#F472B6');
      this.px(g, px0 + 7, py0 + 3, 3, 3, '#FDE047');
      this.px(g, px0 + 11, py0 + 4, 3, 3, '#5EEAD4');
      this.px(g, px0 + 4, py0 + 8, 3, 3, '#C4B5FD');
      this.px(g, px0 + 8, py0 + 7, 3, 3, '#FDBA74');
      this.px(g, px0 + 11, py0 + 9, 3, 3, '#F9A8D4');
    }

    // 2B-left. Co-Production Floor Pouffe & Mini Fern (x: 396..415, y: 199..216)
    {
      const cx = 397;
      const cy = 202;
      // Soft rose-plum welcome cushion pouffe
      this.px(g, cx + 1, cy + 11, 13, 2, shadow);
      this.px(g, cx + 1, cy + 3, 13, 8, '#BE185D');
      this.px(g, cx + 2, cy + 2, 11, 8, '#EC4899');
      this.px(g, cx + 3, cy + 3, 9, 4, '#F472B6');
      this.px(g, cx + 6, cy + 5, 3, 2, '#FBCFE8'); // tufted button centre
      // Tiny potted succulent beside pouffe
      this.px(g, cx + 14, cy + 7, 4, 4, '#B45309');
      this.px(g, cx + 14, cy + 4, 4, 3, '#16A34A');
      this.px(g, cx + 15, cy + 3, 2, 2, '#4ADE80');
    }

    // 2B-right. Triangulation Joint-Display Stand (x: 466..484, y: 198..219)
    {
      const tx = 467;
      const ty = 198;
      this.px(g, tx + 1, ty + 19, 15, 2, shadow);
      this.px(g, tx + 2, ty + 14, 2, 6, '#475569');
      this.px(g, tx + 13, ty + 14, 2, 6, '#475569');
      this.px(g, tx, ty, 17, 15, '#334155');
      this.px(g, tx + 1, ty + 1, 15, 13, '#0F172A');
      // Quant pillar (teal) + Qual pillar (pink) -> Meta-inference pillar (gold)
      this.px(g, tx + 2, ty + 3, 3, 9, '#14B8A6');
      this.px(g, tx + 12, ty + 3, 3, 9, '#EC4899');
      this.px(g, tx + 7, ty + 2, 3, 11, '#FBBF24');
      // Converging horizontal arrows
      this.px(g, tx + 5, ty + 7, 2, 1, '#94A3B8');
      this.px(g, tx + 10, ty + 7, 2, 1, '#94A3B8');
    }

    // =========================================================================
    // 3. EMPIRICAL & POLICY WING (bottom mat: x 32..360, y 208..293)
    // =========================================================================

    // 3A. Postcode Inequalities Heatmap & DiD Chart Stand (x: 122..145, y: 233..261)
    {
      const mx = 122;
      const my = 234;
      this.px(g, mx + 2, my + 24, 20, 2, shadow);
      // Tripod stand legs
      this.px(g, mx + 4, my + 18, 2, 7, '#475569');
      this.px(g, mx + 18, my + 18, 2, 7, '#475569');
      this.px(g, mx + 11, my + 18, 2, 6, '#334155');
      // Display board
      this.px(g, mx, my, 24, 19, '#475569');
      this.px(g, mx + 1, my + 1, 22, 17, '#0F172A');
      // Left half: mini IMD deprivation choropleth tiles (Birmingham wards)
      this.px(g, mx + 3, my + 3, 3, 3, '#14B8A6');
      this.px(g, mx + 6, my + 3, 3, 3, '#0D9488');
      this.px(g, mx + 3, my + 6, 3, 3, '#FBBF24');
      this.px(g, mx + 6, my + 6, 3, 3, '#F43F5E');
      this.px(g, mx + 3, my + 9, 3, 3, '#38BDF8');
      this.px(g, mx + 6, my + 9, 3, 3, '#FB923C');
      this.px(g, mx + 4, my + 13, 5, 2, '#10B981');
      // Right half: mini Difference-in-Differences event-study trend lines
      this.px(g, mx + 16, my + 3, 1, 13, 'rgba(248,250,252,0.35)'); // intervention line
      this.px(g, mx + 11, my + 10, 5, 1, '#94A3B8');
      this.px(g, mx + 16, my + 10, 5, 1, '#94A3B8'); // control counterfactual
      this.px(g, mx + 11, my + 12, 5, 1, '#14B8A6');
      this.px(g, mx + 16, my + 9, 2, 1, '#14B8A6');
      this.px(g, mx + 18, my + 6, 3, 1, '#34D399'); // post-policy impact
    }

    // 3B. Compute Server Rack (Blinking LEDs) & Espresso Brewer (x: 245..271, y: 231..261)
    {
      const sx = 246;
      const sy = 232;
      this.px(g, sx + 1, sy + 26, 24, 2, shadow);
      // Compact HPC / MICE / Stata-Python compute tower
      this.px(g, sx, sy, 14, 26, '#1E293B');
      this.px(g, sx, sy, 14, 2, '#475569');
      this.px(g, sx + 1, sy + 3, 12, 21, '#0F172A');
      // 4 blade bays with animated status LEDs
      for (let bay = 0; bay < 4; bay++) {
        const by = sy + 4 + bay * 5;
        this.px(g, sx + 2, by, 10, 4, '#1E293B');
        this.px(g, sx + 3, by + 1, 5, 1, '#334155');
        const blink = Math.floor(t * 4 + bay * 1.7) % 3;
        this.px(g, sx + 9, by + 1, 1, 1, blink === 0 ? '#34D399' : '#065F46');
        this.px(g, sx + 11, by + 1, 1, 1, blink === 1 ? '#38BDF8' : '#FBBF24');
      }
      // Small espresso side-stand right beside compute rack
      this.px(g, sx + 16, sy + 12, 9, 14, woodMid);
      this.px(g, sx + 16, sy + 12, 9, 2, woodTop);
      this.px(g, sx + 17, sy + 6, 7, 6, '#334155'); // espresso machine
      this.px(g, sx + 18, sy + 7, 5, 2, '#64748B');
      this.px(g, sx + 19, sy + 10, 3, 2, '#F8FAFC'); // espresso cup
      this.px(g, sx + 22, sy + 7, 1, 1, '#F43F5E'); // power LED
      const coffeeSteam = Math.floor(t * 3) % 3;
      this.px(g, sx + 20, sy + 4 - coffeeSteam, 1, 1, 'rgba(248,250,252,0.55)');
    }

    // =========================================================================
    // 4. VISUALISATION HUB (left flank mat: x 12..120, y 127..201)
    // =========================================================================

    // 4A. Artist Easel with Okabe-Ito Forest Plot & Swatch Trolley (x: 16..42, y: 147..182)
    {
      const ex = 17;
      const ey = 148;
      this.px(g, ex + 2, ey + 27, 18, 2, shadow);
      // Easel wood A-frame legs
      this.px(g, ex + 4, ey + 18, 2, 9, woodMid);
      this.px(g, ex + 15, ey + 18, 2, 9, woodMid);
      this.px(g, ex + 9, ey - 1, 3, 3, woodDark);
      // Crisp white figure canvas mounted on easel
      this.px(g, ex + 1, ey + 2, 19, 16, '#E2E8F0');
      this.px(g, ex + 2, ey + 3, 17, 14, '#FFFFFF');
      // Mini Okabe-Ito colourblind-safe forest plot on canvas
      this.px(g, ex + 10, ey + 4, 1, 11, '#94A3B8'); // null line
      this.px(g, ex + 5, ey + 6, 6, 1, '#0072B2');
      this.px(g, ex + 7, ey + 5, 2, 3, '#0072B2');
      this.px(g, ex + 8, ey + 9, 7, 1, '#E69F00');
      this.px(g, ex + 11, ey + 8, 2, 3, '#E69F00');
      this.px(g, ex + 4, ey + 12, 6, 1, '#009E73');
      this.px(g, ex + 6, ey + 11, 2, 3, '#009E73');
      // Tiny Okabe-Ito paint-swatch tray tucked below easel
      this.px(g, ex + 2, ey + 19, 17, 4, '#334155');
      this.px(g, ex + 4, ey + 20, 2, 2, '#56B4E9');
      this.px(g, ex + 7, ey + 20, 2, 2, '#E69F00');
      this.px(g, ex + 10, ey + 20, 2, 2, '#009E73');
      this.px(g, ex + 13, ey + 20, 2, 2, '#CC79A7');
      this.px(g, ex + 16, ey + 20, 2, 2, '#D55E00');
    }

    // 4B. Rolled Conference Poster Tube Stand (x: 102..114, y: 152..177)
    {
      const px0 = 103;
      const py0 = 158;
      this.px(g, px0, py0 + 16, 11, 2, shadow);
      // Cylinder umbrella/poster basket
      this.px(g, px0 + 1, py0 + 4, 9, 12, '#475569');
      this.px(g, px0 + 1, py0 + 4, 9, 2, '#64748B');
      this.px(g, px0 + 2, py0 + 14, 7, 2, '#334155');
      // Three rolled colourful conference posters poking out
      this.px(g, px0 + 2, py0 - 3, 2, 8, '#38BDF8');
      this.px(g, px0 + 2, py0 - 3, 2, 1, '#E0F2FE');
      this.px(g, px0 + 5, py0 - 5, 2, 10, '#FB923C');
      this.px(g, px0 + 5, py0 - 5, 2, 1, '#FFEDD5');
      this.px(g, px0 + 8, py0 - 2, 2, 7, '#F472B6');
      this.px(g, px0 + 8, py0 - 2, 2, 1, '#FCE7F3');
    }

    // =========================================================================
    // 5. CENTRAL PI RUG REWARD ACCENTS (cat cushion + thank-you cake stand)
    // =========================================================================

    // Cozy knitted teal cat bed right under waypoint 8 (214, 184) so the ginger cat sits on it!
    {
      const bx = 207;
      const by = 180;
      this.px(g, bx + 1, by + 1, 13, 7, '#0F766E');
      this.px(g, bx, by + 2, 15, 5, '#0F766E');
      this.px(g, bx + 2, by + 2, 11, 5, '#14B8A6');
      this.px(g, bx + 3, by + 3, 9, 3, '#FEF3C7'); // soft cream inner cushion
    }

    // Thank-you celebration cake stand on top-right corner of the PI rug (x: 289..303, y: 128..141)
    {
      const kx = 291;
      const ky = 129;
      this.px(g, kx + 1, ky + 10, 10, 2, shadow);
      // Small wooden stand
      this.px(g, kx + 1, ky + 7, 10, 3, '#CBD5E1');
      this.px(g, kx + 4, ky + 9, 4, 2, '#94A3B8');
      // Sponge cake with cream icing & strawberry on top
      this.px(g, kx + 2, ky + 3, 8, 4, '#FDE68A');
      this.px(g, kx + 2, ky + 3, 8, 2, '#FFFBEB');
      this.px(g, kx + 3, ky + 5, 6, 1, '#FB7185'); // jam layer
      this.px(g, kx + 5, ky + 1, 2, 2, '#F43F5E'); // strawberry
      this.px(g, kx + 6, ky + 1, 1, 1, '#4ADE80'); // leaf
    }
  }

  // ===========================================================================
  // FLOOR 2: CREATIVE COMMS STUDIO (Polished concrete floor, brick wall, cameras, lights)
  // ===========================================================================

  private drawCommsStudioRoom(g: CanvasRenderingContext2D, t: number, state: RenderState): void {
    const lightMode = state.lightMode;

    // 1. Exposed Digbeth / Jewellery Quarter red-brick back wall (y: 0..44)
    this.px(g, 0, 0, VIRTUAL_W, 44, lightMode ? '#7C352B' : '#5E241C');
    this.px(g, 0, 0, VIRTUAL_W, 5, '#18181B'); // dark steel ceiling I-beam
    const brickTones = lightMode
      ? ['#8B3E33', '#7A3329', '#99473A', '#6E2B22']
      : ['#6E2B22', '#5C231B', '#7A3127', '#521E17'];
    const mortar = lightMode ? '#4A1F19' : '#321410';
    for (let row = 0, by = 6; by < 41; row++, by += 6) {
      const off = (row % 2) * 8;
      for (let col = -1; col <= Math.ceil(VIRTUAL_W / 16) + 1; col++) {
        const bx = col * 16 + off;
        const tone = brickTones[Math.abs(row * 7 + col * 3) % brickTones.length];
        this.px(g, bx, by, 15, 5, tone);
        this.px(g, bx + 15, by, 1, 5, mortar);
      }
      this.px(g, 0, by + 5, VIRTUAL_W, 1, mortar);
    }
    // Matte charcoal steel skirting & industrial trim
    this.px(g, 0, 41, VIRTUAL_W, 3, '#27272A');
    this.px(g, 0, 44, VIRTUAL_W, 2, '#09090B');

    // 2. Sleek polished micro-cement charcoal concrete studio floor (NO wooden planks!)
    const slabs = lightMode
      ? ['#3A4150', '#3E4656', '#353C4A', '#424A5B']
      : ['#222731', '#262C37', '#1F242E', '#2A303C'];
    const grout = lightMode ? '#2D3340' : '#161A22';
    const sheen = lightMode ? 'rgba(255,255,255,0.06)' : 'rgba(226,232,240,0.045)';
    const tileW = 64;
    const tileH = 45;
    for (let r = 0, y = 46; y < VIRTUAL_H; r++, y += tileH) {
      const xOff = (r % 2) * 32;
      for (let c = -1; c <= Math.ceil(VIRTUAL_W / tileW) + 1; c++) {
        const sx = c * tileW + xOff;
        const col = slabs[Math.abs(r * 3 + c * 5) % slabs.length];
        this.px(g, sx, y, tileW, tileH, col);
        this.px(g, sx + 8, y + 10, 26, 2, sheen);
        this.px(g, sx + 22, y + 28, 18, 1, sheen);
        this.px(g, sx, y, 1, tileH, grout);
      }
      this.px(g, 0, y + tileH - 1, VIRTUAL_W, 1, grout);
    }

    // Outer frame
    this.px(g, 0, 0, VIRTUAL_W, 2, '#09090B');
    this.px(g, 0, VIRTUAL_H - 2, VIRTUAL_W, 2, '#09090B');
    this.px(g, 0, 0, 2, VIRTUAL_H, '#09090B');
    this.px(g, VIRTUAL_W - 2, 0, 2, VIRTUAL_H, '#09090B');

    // 3. Acoustic Soundproofing Foam Panels (far-left brick wall: x 8..46, y 8..38)
    for (let ay = 9; ay <= 30; ay += 7) {
      for (let ax = 10; ax <= 38; ax += 9) {
        this.px(g, ax, ay, 8, 6, '#18181B');
        this.px(g, ax + 1, ay + 1, 6, 1, '#27272A');
        this.px(g, ax + 1, ay + 3, 6, 1, '#27272A');
        this.px(g, ax + 1, ay + 5, 6, 1, '#3F3F46');
      }
    }

    // 4. Industrial Crittall Loft Window (x: 56..150, y: 8..36)
    const wx = 56;
    const wy = 8;
    const ww = 94;
    const wh = 28;
    this.px(g, wx - 2, wy - 2, ww + 4, wh + 4, '#09090B');
    this.px(g, wx, wy, ww, 10, '#0C4A6E');
    this.px(g, wx, wy + 10, ww, 10, '#0284C7');
    this.px(g, wx, wy + 20, ww, 8, '#38BDF8');
    const cl = ((t * 2.4) % (ww + 14)) - 10;
    g.save();
    g.beginPath();
    g.rect(wx, wy, ww, wh);
    g.clip();
    this.px(g, wx + cl, wy + 4, 12, 3, 'rgba(248,250,252,0.72)');
    this.px(g, wx + 10, wy + 17, 16, 11, '#0F172A');
    this.px(g, wx + 34, wy + 13, 12, 15, '#0F172A');
    this.px(g, wx + 54, wy + 18, 22, 10, '#0F172A');
    this.px(g, wx + 80, wy + 15, 12, 13, '#0F172A');
    this.px(g, wx + 38, wy + 17, 2, 2, '#FBBF24');
    this.px(g, wx + 60, wy + 21, 2, 2, '#38BDF8');
    g.restore();
    this.px(g, wx + 31, wy, 2, wh, '#09090B');
    this.px(g, wx + 62, wy, 2, wh, '#09090B');
    this.px(g, wx, wy + 14, ww, 2, '#09090B');

    // 5. Studio Marquee Sign + Live "ON AIR" Light (x: 164..282, y: 8..36)
    const anyF2Working = Array.from(state.agents.values()).some(
      (a) => (a.floor || 1) === 2 && a.status === 'working',
    );
    const sx0 = 164;
    const sy0 = 8;
    const sw0 = 118;
    const sh0 = 28;
    this.px(g, sx0 - 2, sy0 - 2, sw0 + 4, sh0 + 4, '#27272A');
    this.px(g, sx0, sy0, sw0, sh0, '#09090B');
    this.px(g, sx0 + 2, sy0 + 2, sw0 - 4, sh0 - 4, '#18181B');
    const onAirPulse = anyF2Working ? 0.8 + 0.2 * Math.sin(t * 7) : 0.28;
    g.save();
    g.fillStyle = anyF2Working ? '#F43F5E' : '#F97316';
    g.globalAlpha = onAirPulse * 0.45;
    g.beginPath();
    g.ellipse(sx0 + 16, sy0 + 14, 14, 9, 0, 0, Math.PI * 2);
    g.fill();
    g.restore();
    this.px(g, sx0 + 7, sy0 + 10, 18, 8, anyF2Working ? '#E11D48' : '#7C2D12');
    this.px(g, sx0 + 9, sy0 + 12, 3, 4, anyF2Working ? '#FFE4E6' : '#FDBA74');
    this.px(g, sx0 + 14, sy0 + 13, 8, 2, anyF2Working ? '#FFF1F2' : '#FB923C');

    // 6. Clickable Brand Swatch Moodboard Wall (x: 294..356, y: 8..39)
    const bw = BRAND_WALL_BOX;
    if (state.brandWallHovered) {
      this.px(g, bw.x - 2, bw.y - 1, bw.w + 4, bw.h + 2, '#F97316');
    }
    this.px(g, bw.x, bw.y, bw.w, bw.h, '#18181B');
    this.px(g, bw.x + 2, bw.y + 2, bw.w - 4, bw.h - 4, '#27272A');
    const brands = state.brands && state.brands.length > 0 ? state.brands : [];
    const swatches: string[] = [];
    for (const b of brands.slice(0, 3)) {
      swatches.push(b.primary || '#0F3D5E', b.secondary || '#14B8A6', b.accent || '#F59E0B');
    }
    while (swatches.length < 9) {
      swatches.push(['#0F3D5E', '#14B8A6', '#F59E0B', '#E879F9', '#38BDF8', '#22C55E'][swatches.length % 6]);
    }
    for (let i = 0; i < 9; i++) {
      const colIdx = i % 3;
      const rowIdx = Math.floor(i / 3);
      this.px(g, bw.x + 5 + colIdx * 18, bw.y + 4 + rowIdx * 8, 14, 6, swatches[i]);
      this.px(g, bw.x + 5 + colIdx * 18, bw.y + 9 + rowIdx * 8, 14, 1, 'rgba(255,255,255,0.25)');
    }

    // 7. Clickable Style & Language Guide Shelf ("Words Matter", x: 368..422, y: 8..39)
    const sh = STYLE_SHELF_BOX;
    if (state.styleShelfHovered) {
      this.px(g, sh.x - 2, sh.y - 1, sh.w + 4, sh.h + 2, '#22C55E');
    }
    this.px(g, sh.x, sh.y, sh.w, sh.h, '#18181B');
    this.px(g, sh.x + 2, sh.y + 2, sh.w - 4, 11, '#0F172A');
    this.px(g, sh.x + 2, sh.y + 15, sh.w - 4, 11, '#0F172A');
    const guideColors = ['#22C55E', '#14B8A6', '#38BDF8', '#F59E0B', '#EC4899', '#A78BFA', '#FB923C', '#E2E8F0'];
    for (let i = 0; i < 16; i++) {
      const row = Math.floor(i / 8);
      const col = i % 8;
      this.px(g, sh.x + 4 + col * 6, sh.y + 4 + row * 13, 4, 8, guideColors[(i * 3) % guideColors.length]);
    }

    // 8. Studio Speaker Monitor mounted top-right corner
    this.px(g, 438, 12, 18, 22, '#18181B');
    this.px(g, 440, 14, 14, 18, '#27272A');
    this.px(g, 444, 16, 6, 5, '#52525B');
    this.px(g, 443, 23, 8, 7, '#09090B');
    this.px(g, 445, 25, 4, 3, '#F97316');
  }

  private drawCommsStudioMats(g: CanvasRenderingContext2D, lightMode: boolean): void {
    const drawStudioZone = (
      x: number,
      y: number,
      w: number,
      h: number,
      fill: string,
      border: string,
      strip: string,
    ) => {
      this.px(g, x + 1, y + h, w, 2, 'rgba(0,0,0,0.28)');
      this.px(g, x, y, w, h, fill);
      this.px(g, x + 2, y + 2, w - 4, 11, strip);
      this.px(g, x + 2, y + 2, w - 4, 1, border);
      this.px(g, x + 2, y + h - 3, w - 4, 1, border);
      this.px(g, x + 2, y + 2, 1, h - 4, border);
      this.px(g, x + w - 3, y + 2, 1, h - 4, border);
    };

    const a = lightMode ? 0.48 : 0.58;
    drawStudioZone(20, 52, 210, 74, `rgba(14, 38, 56, ${a})`, 'rgba(56, 189, 248, 0.38)', 'rgba(56, 189, 248, 0.22)');
    drawStudioZone(278, 52, 158, 74, `rgba(14, 46, 36, ${a})`, 'rgba(34, 197, 94, 0.38)', 'rgba(34, 197, 94, 0.22)');
    drawStudioZone(20, 194, 472, 102, `rgba(34, 18, 48, ${a})`, 'rgba(232, 121, 249, 0.36)', 'rgba(232, 121, 249, 0.2)');

    // Central Comms Manager Studio Rug (modern burnt-orange/slate geometric rug)
    const rx = 204;
    const ry = 130;
    const rw = 104;
    const rh = 62;
    this.px(g, rx + 1, ry + rh, rw, 2, 'rgba(0,0,0,0.3)');
    this.px(g, rx, ry, rw, rh, '#27272A');
    this.px(g, rx + 3, ry + 3, rw - 6, rh - 6, '#3B231A');
    this.px(g, rx + 6, ry + 6, rw - 12, 1, 'rgba(249, 115, 22, 0.65)');
    this.px(g, rx + 6, ry + rh - 7, rw - 12, 1, 'rgba(249, 115, 22, 0.65)');
    this.px(g, rx + 6, ry + 6, 1, rh - 12, 'rgba(249, 115, 22, 0.65)');
    this.px(g, rx + rw - 7, ry + 6, 1, rh - 12, 'rgba(249, 115, 22, 0.65)');
  }

  private drawFloor2Circuits(g: CanvasRenderingContext2D, state: RenderState, t: number): void {
    const hub = STATIONS['comms-manager'];
    const activeLinks = new Set<string>();
    for (const p of state.packets) {
      activeLinks.add(`${p.fromId}->${p.toId}`);
      activeLinks.add(`${p.toId}->${p.fromId}`);
    }
    const f2Peers: [string, string][] = [
      ['comms-manager', 'web-newsletter-designer'],
      ['comms-manager', 'fact-language-checker'],
      ['comms-manager', 'video-reels-producer'],
      ['web-newsletter-designer', 'fact-language-checker'],
      ['video-reels-producer', 'fact-language-checker'],
    ];
    for (const [aId, bId] of f2Peers) {
      const a = STATIONS[aId];
      const b = STATIONS[bId];
      if (!a || !b) continue;
      const isActive = activeLinks.has(`${aId}->${bId}`);
      g.save();
      g.strokeStyle = isActive ? '#F97316' : 'rgba(249, 115, 22, 0.2)';
      g.lineWidth = isActive ? 2 : 1;
      g.setLineDash(isActive ? [] : [4, 4]);
      if (isActive) g.lineDashOffset = -t * 14;
      g.beginPath();
      g.moveTo(a.x, a.y + 4);
      g.lineTo(b.x, b.y + 4);
      g.stroke();
      g.restore();
    }
    g.save();
    g.strokeStyle = 'rgba(251, 191, 36, 0.32)';
    g.lineWidth = 1;
    g.setLineDash([3, 3]);
    g.beginPath();
    g.moveTo(STAIRS_F2_ANCHOR.x, STAIRS_F2_ANCHOR.y);
    g.lineTo(hub.x, hub.y);
    g.stroke();
    g.restore();
  }

  private drawCommsStudioDecorations(
    g: CanvasRenderingContext2D,
    t: number,
    state: RenderState,
  ): void {
    const shadow = 'rgba(0, 0, 0, 0.34)';

    // 1. Clickable Industrial Steel Staircase DOWN to Floor 1 (x: 446..498, y: 52..96)
    {
      const st = STAIRS_F2_BOX;
      if (state.stairsHovered) {
        this.px(g, st.x - 2, st.y - 2, st.w + 4, st.h + 4, '#14B8A6');
      }
      this.px(g, st.x, st.y, st.w, st.h, '#09090B');
      this.px(g, st.x + 2, st.y + 2, st.w - 4, st.h - 4, '#18181B');
      for (let i = 0; i < 6; i++) {
        const ty = st.y + 6 + i * 6;
        this.px(g, st.x + 5, ty, st.w - 10, 3, i % 2 === 0 ? '#52525B' : '#3F3F46');
        this.px(g, st.x + 5, ty, st.w - 10, 1, '#A1A1AA');
      }
      this.px(g, st.x + 2, st.y + 3, 2, st.h - 6, '#14B8A6');
      this.px(g, st.x + st.w - 4, st.y + 3, 2, st.h - 6, '#14B8A6');
    }

    // 2. Gaffer Tape Camera Blocking X-Marks & Matte Cable Protectors on Concrete Floor
    const gafferX = (gx: number, gy: number) => {
      this.px(g, gx - 3, gy, 7, 1, '#FACC15');
      this.px(g, gx, gy - 3, 1, 7, '#FACC15');
    };
    gafferX(318, 252);
    gafferX(398, 266);
    this.px(g, 62, 276, 108, 4, '#18181B');
    for (let cx = 68; cx < 166; cx += 14) {
      this.px(g, cx, 277, 4, 2, '#EAB308');
    }

    // 3. Softbox Key Light on Boom Stand casting warm beam (x: 28..56, y: 142..186)
    {
      const lx = 32;
      const ly = 148;
      g.save();
      g.fillStyle = '#FEF08A';
      g.globalAlpha = 0.08 + 0.02 * Math.sin(t * 2.1);
      g.beginPath();
      g.moveTo(lx + 18, ly + 8);
      g.lineTo(lx + 86, ly + 56);
      g.lineTo(lx + 42, ly + 78);
      g.lineTo(lx + 10, ly + 18);
      g.closePath();
      g.fill();
      g.restore();
      this.px(g, lx + 8, ly + 16, 2, 18, '#18181B');
      this.px(g, lx + 3, ly + 32, 12, 2, '#27272A');
      this.px(g, lx + 1, ly + 34, 4, 2, '#09090B');
      this.px(g, lx + 13, ly + 34, 4, 2, '#09090B');
      this.px(g, lx + 2, ly + 2, 16, 14, '#18181B');
      this.px(g, lx + 5, ly + 4, 12, 10, '#FFFBEB');
      this.px(g, lx + 7, ly + 6, 8, 6, '#FEF9C3');
    }

    // 4. Cinema Camera on Matte-Black Tripod with Blinking REC Tally Light (x: 42..78, y: 214..262)
    {
      const cx = 48;
      const cy = 222;
      this.px(g, cx + 2, cy + 34, 24, 3, shadow);
      this.px(g, cx + 12, cy + 16, 2, 18, '#27272A');
      this.px(g, cx + 8, cy + 18, 2, 17, '#18181B');
      this.px(g, cx + 16, cy + 18, 2, 17, '#18181B');
      this.px(g, cx + 5, cy + 33, 3, 2, '#09090B');
      this.px(g, cx + 18, cy + 33, 3, 2, '#09090B');
      this.px(g, cx + 5, cy + 5, 16, 11, '#18181B');
      this.px(g, cx + 7, cy + 2, 10, 3, '#3F3F46');
      this.px(g, cx + 7, cy + 7, 6, 6, '#0F172A');
      this.px(g, cx + 8, cy + 8, 4, 4, '#38BDF8');
      this.px(g, cx + 21, cy + 6, 5, 9, '#09090B');
      this.px(g, cx + 25, cy + 5, 3, 11, '#27272A');
      this.px(g, cx + 26, cy + 8, 1, 5, '#7DD3FC');
      const recOn = Math.floor(t * 2.5) % 2 === 0;
      this.px(g, cx + 18, cy + 6, 2, 2, recOn ? '#F43F5E' : '#881337');
    }

    // 5. Glowing Studio Ring Light on Stand (x: 92..118, y: 204..258)
    {
      const rx = 98;
      const ry = 208;
      g.save();
      g.fillStyle = '#E0F2FE';
      g.globalAlpha = 0.14 + 0.04 * Math.sin(t * 3.2);
      g.beginPath();
      g.ellipse(rx + 8, ry + 8, 18, 16, 0, 0, Math.PI * 2);
      g.fill();
      g.restore();
      this.px(g, rx + 7, ry + 16, 2, 28, '#27272A');
      this.px(g, rx + 2, ry + 43, 12, 2, '#18181B');
      this.px(g, rx + 2, ry, 12, 2, '#F8FAFC');
      this.px(g, rx + 2, ry + 14, 12, 2, '#F8FAFC');
      this.px(g, rx, ry + 2, 2, 12, '#F8FAFC');
      this.px(g, rx + 14, ry + 2, 2, 12, '#F8FAFC');
      this.px(g, rx + 1, ry + 1, 2, 2, '#BAE6FD');
      this.px(g, rx + 13, ry + 1, 2, 2, '#BAE6FD');
      this.px(g, rx + 1, ry + 13, 2, 2, '#BAE6FD');
      this.px(g, rx + 13, ry + 13, 2, 2, '#BAE6FD');
      this.px(g, rx + 6, ry + 5, 4, 6, '#0F172A');
      this.px(g, rx + 7, ry + 6, 2, 4, '#38BDF8');
    }

    // 6. Seamless Backdrop / Green-Screen Cyclorama Rig + Director's Stool + Clapperboard
    {
      const bx = 354;
      const by = 212;
      this.px(g, bx, by, 3, 52, '#18181B');
      this.px(g, bx + 98, by, 3, 52, '#18181B');
      this.px(g, bx - 2, by + 50, 7, 2, '#27272A');
      this.px(g, bx + 96, by + 50, 7, 2, '#27272A');
      this.px(g, bx, by, 101, 3, '#3F3F46');
      this.px(g, bx + 4, by + 3, 93, 38, '#0D9488');
      this.px(g, bx + 6, by + 5, 89, 26, '#14B8A6');
      this.px(g, bx + 4, by + 41, 93, 12, '#0F766E');
      this.px(g, bx + 20, by + 9, 44, 14, 'rgba(240, 253, 250, 0.14)');

      this.px(g, bx + 44, by + 34, 14, 4, '#18181B');
      this.px(g, bx + 45, by + 33, 12, 2, '#F97316');
      this.px(g, bx + 46, by + 38, 2, 12, '#27272A');
      this.px(g, bx + 54, by + 38, 2, 12, '#27272A');

      const kx = 326;
      const ky = 250;
      this.px(g, kx + 1, ky + 15, 16, 2, shadow);
      this.px(g, kx, ky + 4, 16, 11, '#09090B');
      this.px(g, kx + 2, ky + 7, 12, 1, '#94A3B8');
      this.px(g, kx + 2, ky + 10, 8, 1, '#94A3B8');
      this.px(g, kx, ky, 16, 4, '#F8FAFC');
      this.px(g, kx + 2, ky, 3, 4, '#09090B');
      this.px(g, kx + 8, ky, 3, 4, '#09090B');
      this.px(g, kx + 13, ky, 3, 4, '#09090B');
    }

    // 7. Condenser Podcast / Voiceover Boom Mic & Audio Waveform Cart
    {
      const mx = 276;
      const my = 228;
      this.px(g, mx + 1, my + 24, 24, 2, shadow);
      this.px(g, mx, my + 10, 24, 14, '#18181B');
      this.px(g, mx, my + 10, 24, 2, '#3F3F46');
      this.px(g, mx + 2, my + 13, 14, 8, '#0F172A');
      const wave = Math.floor(t * 6) % 4;
      this.px(g, mx + 4, my + 17 - (wave === 0 ? 2 : 0), 2, 3, '#E879F9');
      this.px(g, mx + 7, my + 15 + (wave === 1 ? 1 : 0), 2, 5, '#38BDF8');
      this.px(g, mx + 10, my + 16 - (wave === 2 ? 2 : 0), 2, 4, '#22C55E');
      this.px(g, mx + 13, my + 17, 2, 2, '#F97316');
      this.px(g, mx + 18, my + 1, 2, 10, '#52525B');
      this.px(g, mx + 12, my + 1, 8, 2, '#71717A');
      this.px(g, mx + 10, my + 2, 4, 6, '#27272A');
      this.px(g, mx + 11, my + 3, 2, 3, '#A1A1AA');
      this.px(g, mx + 7, my + 3, 2, 4, '#09090B');
    }

    // 8. Illuminated Design Light Table & Pantone Swatch Chips
    {
      const dx = 30;
      const dy = 78;
      this.px(g, dx + 1, dy + 22, 26, 2, shadow);
      this.px(g, dx, dy + 4, 26, 18, '#27272A');
      this.px(g, dx + 2, dy + 6, 22, 14, '#E0F2FE');
      this.px(g, dx + 5, dy + 8, 16, 3, '#0F3D5E');
      this.px(g, dx + 5, dy + 12, 16, 2, '#94A3B8');
      this.px(g, dx + 5, dy + 15, 10, 3, '#14B8A6');
      this.px(g, dx + 3, dy + 1, 4, 3, '#F97316');
      this.px(g, dx + 8, dy + 1, 4, 3, '#E879F9');
      this.px(g, dx + 13, dy + 1, 4, 3, '#38BDF8');
      this.px(g, dx + 18, dy + 1, 4, 3, '#22C55E');
    }

    // 9. Cosy Coral Studio Beanbag for the Ginger Office Cat at waypoint 8 (214, 184)
    {
      const bx = 207;
      const by = 180;
      this.px(g, bx + 1, by + 1, 13, 7, '#C2410C');
      this.px(g, bx, by + 2, 15, 5, '#C2410C');
      this.px(g, bx + 2, by + 2, 11, 5, '#F97316');
      this.px(g, bx + 3, by + 3, 9, 3, '#FFEDD5');
    }
  }

  /** Clickable retro pixel-art toggle switch mounted on the wall (flips UP for 2-Floor, DOWN for Flat) */
  private drawWallViewSwitch(
    g: CanvasRenderingContext2D,
    box: { x: number; y: number; w: number; h: number },
    viewMode: LabViewMode,
    hovered: boolean,
  ): void {
    const { x, y, w, h } = box;
    if (hovered) {
      this.px(g, x - 2, y - 2, w + 4, h + 4, '#38BDF8');
    }
    // Brushed steel switch plate + corner rivets
    this.px(g, x, y, w, h, '#09090B');
    this.px(g, x + 1, y + 1, w - 2, h - 2, '#CBD5E1');
    this.px(g, x + 2, y + 2, w - 4, h - 4, '#94A3B8');
    this.px(g, x + 2, y + 2, 1, 1, '#334155');
    this.px(g, x + w - 3, y + 2, 1, 1, '#334155');
    this.px(g, x + 2, y + h - 3, 1, 1, '#334155');
    this.px(g, x + w - 3, y + h - 3, 1, 1, '#334155');
    // Status LED at top of wall plate (teal = 2-Floor, amber = Flat panoramic)
    this.px(g, x + 7, y + 3, 4, 2, viewMode === 'flat' ? '#F97316' : '#14B8A6');
    // Recessed switch slot & physical rocker lever
    this.px(g, x + 5, y + 7, 8, 12, '#1E293B');
    if (viewMode === 'floors') {
      // Lever flipped UP
      this.px(g, x + 6, y + 8, 6, 5, '#F8FAFC');
      this.px(g, x + 6, y + 12, 6, 2, '#64748B');
    } else {
      // Lever flipped DOWN
      this.px(g, x + 6, y + 12, 6, 5, '#F8FAFC');
      this.px(g, x + 6, y + 11, 6, 2, '#F97316');
    }
  }

  /** Flat panoramic right-side Creative Comms Studio (x: 508..824, non-wood polished concrete!) */
  private drawFlatCommsWing(g: CanvasRenderingContext2D, t: number, state: RenderState): void {
    const ox = 514;
    const w = FLAT_W - ox;
    const lightMode = state.lightMode;
    const shadow = 'rgba(0, 0, 0, 0.34)';

    // 1. Exposed red-brick back wall on right half (x: 514..824, y: 0..44)
    this.px(g, ox, 0, w, 44, lightMode ? '#7C352B' : '#5E241C');
    this.px(g, ox, 0, w, 5, '#18181B');
    const brickTones = lightMode
      ? ['#8B3E33', '#7A3329', '#99473A', '#6E2B22']
      : ['#6E2B22', '#5C231B', '#7A3127', '#521E17'];
    const mortar = lightMode ? '#4A1F19' : '#321410';
    for (let row = 0, by = 6; by < 41; row++, by += 6) {
      const off = (row % 2) * 8;
      for (let bx = ox - 8 + off; bx < FLAT_W; bx += 16) {
        const tone = brickTones[Math.abs(row * 7 + bx) % brickTones.length];
        this.px(g, Math.max(ox, bx), by, 15, 5, tone);
        this.px(g, Math.max(ox, bx + 15), by, 1, 5, mortar);
      }
      this.px(g, ox, by + 5, w, 1, mortar);
    }
    this.px(g, ox, 41, w, 3, '#27272A');
    this.px(g, ox, 44, w, 2, '#09090B');

    // 2. Polished micro-cement concrete floor (x: 514..824, y: 46..316)
    const slabs = lightMode
      ? ['#3A4150', '#3E4656', '#353C4A', '#424A5B']
      : ['#222731', '#262C37', '#1F242E', '#2A303C'];
    const grout = lightMode ? '#2D3340' : '#161A22';
    const sheen = lightMode ? 'rgba(255,255,255,0.06)' : 'rgba(226,232,240,0.045)';
    for (let r = 0, y = 46; y < VIRTUAL_H; r++, y += 45) {
      const xOff = (r % 2) * 28;
      for (let sx = ox - 28 + xOff; sx < FLAT_W; sx += 56) {
        const col = slabs[Math.abs(r * 3 + sx) % slabs.length];
        const drawX = Math.max(ox, sx);
        const drawW = Math.min(FLAT_W - drawX, sx + 56 - drawX);
        if (drawW > 0) {
          this.px(g, drawX, y, drawW, 45, col);
          if (drawW > 20) this.px(g, drawX + 6, y + 12, Math.min(20, drawW - 10), 2, sheen);
          this.px(g, drawX, y, 1, 45, grout);
        }
      }
      this.px(g, ox, y + 44, w, 1, grout);
    }

    // Outer right & top/bottom border
    this.px(g, ox, 0, w, 2, '#09090B');
    this.px(g, ox, VIRTUAL_H - 2, w, 2, '#09090B');
    this.px(g, FLAT_W - 2, 0, 2, VIRTUAL_H, '#09090B');

    // 3. Frosted Steel-and-Glass Partition Wall (x: 506..516) with Open Central Archway (y: 120..206)
    this.px(g, 506, 0, 10, 46, '#18181B');
    // Upper frosted glass panel (y: 46..120)
    this.px(g, 508, 46, 6, 74, '#27272A');
    this.px(g, 509, 48, 4, 70, 'rgba(186, 230, 253, 0.34)');
    // Open archway steel threshold mat (y: 120..206)
    this.px(g, 507, 120, 8, 3, '#F97316');
    this.px(g, 508, 123, 6, 80, 'rgba(249, 115, 22, 0.14)');
    this.px(g, 507, 203, 8, 3, '#F97316');
    // Lower frosted glass panel (y: 206..314)
    this.px(g, 508, 206, 6, 108, '#27272A');
    this.px(g, 509, 208, 4, 104, 'rgba(186, 230, 253, 0.34)');

    // 4. Back Wall Studio Features: Acoustic foam, ON AIR marquee, Brand Wall, Style Shelf
    for (let ay = 9; ay <= 30; ay += 7) {
      for (let ax = 522; ax <= 544; ax += 9) {
        this.px(g, ax, ay, 8, 6, '#18181B');
        this.px(g, ax + 1, ay + 2, 6, 1, '#3F3F46');
      }
    }
    const anyF2Working = Array.from(state.agents.values()).some(
      (a) => (a.floor || 1) === 2 && a.status === 'working',
    );
    // ON AIR marquee (x: 556..668, y: 8..36)
    this.px(g, 554, 6, 116, 32, '#27272A');
    this.px(g, 556, 8, 112, 28, '#09090B');
    this.px(g, 558, 10, 108, 24, '#18181B');
    this.px(g, 563, 18, 14, 8, anyF2Working ? '#E11D48' : '#7C2D12');
    this.px(g, 565, 20, 3, 4, anyF2Working ? '#FFE4E6' : '#FDBA74');

    // Clickable Brand Wall (FLAT_BRAND_WALL_BOX)
    const bw = FLAT_BRAND_WALL_BOX;
    if (state.brandWallHovered) this.px(g, bw.x - 2, bw.y - 1, bw.w + 4, bw.h + 2, '#F97316');
    this.px(g, bw.x, bw.y, bw.w, bw.h, '#18181B');
    this.px(g, bw.x + 2, bw.y + 2, bw.w - 4, bw.h - 4, '#27272A');
    const swatches: string[] = [];
    for (const b of (state.brands || []).slice(0, 3)) {
      swatches.push(b.primary || '#0F3D5E', b.secondary || '#14B8A6', b.accent || '#F59E0B');
    }
    while (swatches.length < 9) {
      swatches.push(['#0F3D5E', '#14B8A6', '#F59E0B', '#E879F9', '#38BDF8', '#22C55E'][swatches.length % 6]);
    }
    for (let i = 0; i < 9; i++) {
      this.px(g, bw.x + 5 + (i % 3) * 18, bw.y + 4 + Math.floor(i / 3) * 8, 14, 6, swatches[i]);
    }

    // Clickable Style Shelf (FLAT_STYLE_SHELF_BOX)
    const sh = FLAT_STYLE_SHELF_BOX;
    if (state.styleShelfHovered) this.px(g, sh.x - 2, sh.y - 1, sh.w + 4, sh.h + 2, '#22C55E');
    this.px(g, sh.x, sh.y, sh.w, sh.h, '#18181B');
    this.px(g, sh.x + 2, sh.y + 2, sh.w - 4, 11, '#0F172A');
    this.px(g, sh.x + 2, sh.y + 15, sh.w - 4, 11, '#0F172A');
    const gCols = ['#22C55E', '#14B8A6', '#38BDF8', '#F59E0B', '#EC4899', '#A78BFA', '#FB923C', '#E2E8F0'];
    for (let i = 0; i < 16; i++) {
      this.px(g, sh.x + 4 + (i % 8) * 6, sh.y + 4 + Math.floor(i / 8) * 13, 4, 8, gCols[(i * 3) % gCols.length]);
    }

    // 5. Studio Zone Mats & Central Comms Rug
    const a = lightMode ? 0.45 : 0.56;
    this.px(g, 526, 52, 286, 66, `rgba(14, 42, 48, ${a})`);
    this.px(g, 528, 54, 282, 11, 'rgba(249, 115, 22, 0.22)');
    this.px(g, 526, 206, 286, 90, `rgba(34, 18, 48, ${a})`);
    this.px(g, 528, 208, 282, 11, 'rgba(232, 121, 249, 0.2)');
    // Burnt-orange rug under comms-manager (576, 164)
    this.px(g, 534, 134, 84, 58, '#27272A');
    this.px(g, 537, 137, 78, 52, '#3B231A');
    this.px(g, 539, 139, 74, 1, 'rgba(249, 115, 22, 0.65)');
    this.px(g, 539, 187, 74, 1, 'rgba(249, 115, 22, 0.65)');

    // 6. Creative Studio Props on Right Half: Camera, Ring Light, Softbox, Backdrop, Clapperboard, Podcast Mic
    // Cinema Camera on tripod (x: 540, y: 226)
    this.px(g, 542, 260, 22, 3, shadow);
    this.px(g, 552, 242, 2, 18, '#27272A');
    this.px(g, 548, 244, 2, 16, '#18181B');
    this.px(g, 556, 244, 2, 16, '#18181B');
    this.px(g, 545, 231, 16, 11, '#18181B');
    this.px(g, 548, 234, 5, 5, '#38BDF8');
    this.px(g, 561, 232, 6, 9, '#09090B');
    this.px(g, 558, 232, 2, 2, Math.floor(t * 2.5) % 2 === 0 ? '#F43F5E' : '#881337');

    // Ring light (x: 584, y: 218)
    g.save();
    g.fillStyle = '#E0F2FE';
    g.globalAlpha = 0.14;
    g.beginPath();
    g.ellipse(592, 226, 16, 14, 0, 0, Math.PI * 2);
    g.fill();
    g.restore();
    this.px(g, 591, 234, 2, 26, '#27272A');
    this.px(g, 586, 259, 12, 2, '#18181B');
    this.px(g, 586, 218, 12, 2, '#F8FAFC');
    this.px(g, 586, 232, 12, 2, '#F8FAFC');
    this.px(g, 584, 220, 2, 12, '#F8FAFC');
    this.px(g, 598, 220, 2, 12, '#F8FAFC');

    // Seamless teal backdrop + clapperboard (x: 626..692, y: 218..264)
    this.px(g, 626, 220, 3, 44, '#18181B');
    this.px(g, 690, 220, 3, 44, '#18181B');
    this.px(g, 626, 220, 67, 3, '#3F3F46');
    this.px(g, 630, 223, 59, 36, '#14B8A6');
    this.px(g, 630, 253, 59, 10, '#0F766E');
    // Clapperboard
    this.px(g, 610, 252, 14, 10, '#09090B');
    this.px(g, 610, 249, 14, 3, '#F8FAFC');
    this.px(g, 612, 249, 3, 3, '#09090B');
    this.px(g, 618, 249, 3, 3, '#09090B');

    // Softbox & Podcast Mic beside Comms Manager / Design desk (x: 660, y: 146)
    this.px(g, 666, 162, 2, 18, '#18181B');
    this.px(g, 660, 148, 14, 14, '#18181B');
    this.px(g, 662, 150, 10, 10, '#FEF9C3');
    // Gaffer X mark in open filming floor
    this.px(g, 656, 272, 7, 1, '#FACC15');
    this.px(g, 659, 269, 1, 7, '#FACC15');

    // Cross-archway circuit line connecting PPIE & PI directly into Comms Manager!
    g.save();
    g.strokeStyle = 'rgba(249, 115, 22, 0.34)';
    g.lineWidth = 1.25;
    g.setLineDash([4, 4]);
    g.beginPath();
    g.moveTo(STATIONS['ppie-officer'].x, STATIONS['ppie-officer'].y + 4);
    g.lineTo(576, 168);
    g.lineTo(576, 88);
    g.moveTo(576, 168);
    g.lineTo(748, 88);
    g.moveTo(576, 168);
    g.lineTo(748, 248);
    g.stroke();
    g.restore();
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
    activeFloor: 1 | 2,
    viewMode: LabViewMode,
  ): void {
    for (const r of ripples) {
      const st = STATIONS[r.agentId];
      if (!st || (viewMode === 'floors' && st.floor !== activeFloor)) continue;
      const pos = stationPos(st, viewMode);
      const prog = Math.min(1, (nowMs - r.startedAt) / r.durationMs);
      const radius = 10 + prog * 24;
      const alpha = Math.max(0, 1 - prog);
      g.save();
      g.strokeStyle = r.color;
      g.globalAlpha = alpha * 0.85;
      g.lineWidth = 2;
      g.beginPath();
      g.ellipse(pos.x, pos.y + 4, radius, radius * 0.6, 0, 0, Math.PI * 2);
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
    const isPI = st.id === 'pi' || st.id === 'comms-manager';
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
    } else if (st.prop === 'comms') {
      // Comms Manager: multi-brand moodboard + social post cards + iced coffee
      this.px(g, dx + 6, dy - 1, 12, 5, '#1E293B');
      this.px(g, dx + 7, dy, 3, 3, '#F97316');
      this.px(g, dx + 11, dy, 3, 3, '#14B8A6');
      this.px(g, dx + 15, dy, 2, 3, '#38BDF8');
      this.px(g, dx + 26, dy + 2, 12, 7, '#F8FAFC');
      this.px(g, dx + 27, dy + 3, 10, 2, '#F97316');
      this.px(g, dx + 27, dy + 6, 7, 1, '#64748B');
      this.px(g, dx + 42, dy + 3, 5, 6, '#E0F2FE');
      this.px(g, dx + 43, dy + 5, 3, 3, '#92400E');
    } else if (st.prop === 'webnews') {
      // Web & Newsletter Designer: Brevo email wireframe monitor + mobile dark preview
      this.px(g, dx + 5, dy - 2, 13, 7, '#0F172A');
      this.px(g, dx + 6, dy - 1, 11, 2, '#0284C7');
      this.px(g, dx + 6, dy + 2, 11, 2, '#E2E8F0');
      this.px(g, dx + 24, dy + 1, 6, 8, '#1E293B');
      this.px(g, dx + 25, dy + 2, 4, 2, '#38BDF8');
      this.px(g, dx + 25, dy + 5, 4, 3, '#F8FAFC');
    } else if (st.prop === 'videoreels') {
      // Video & Reels Producer: 9:16 vertical Reel monitor + multi-track timeline
      this.px(g, dx + 5, dy - 2, 12, 7, '#0F172A');
      this.px(g, dx + 6, dy, 10, 1, '#E879F9');
      this.px(g, dx + 6, dy + 2, 7, 1, '#38BDF8');
      this.px(g, dx + 6, dy + 4, 9, 1, '#22C55E');
      this.px(g, dx + 25, dy - 1, 6, 10, '#18181B');
      this.px(g, dx + 26, dy, 4, 8, '#581C87');
      this.px(g, dx + 27, dy + 2, 2, 2, '#F472B6');
    } else if (st.prop === 'factcheck') {
      // Fact & Language Checker: Words Matter verification stamp + green QA checklist
      this.px(g, dx + 6, dy - 1, 10, 5, '#0F172A');
      this.px(g, dx + 7, dy, 2, 1, '#22C55E');
      this.px(g, dx + 10, dy, 5, 1, '#CBD5E1');
      this.px(g, dx + 7, dy + 2, 2, 1, '#22C55E');
      this.px(g, dx + 10, dy + 2, 4, 1, '#CBD5E1');
      this.px(g, dx + 24, dy + 2, 9, 7, '#ECFDF5');
      this.px(g, dx + 26, dy + 4, 5, 3, '#22C55E');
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
    activeFloor: 1 | 2,
    viewMode: LabViewMode,
  ): void {
    const resolveEndpoint = (id: string): { x: number; y: number; visible: boolean } => {
      if (id === 'library') {
        return viewMode === 'flat' || activeFloor === 1
          ? { ...LIBRARY_ANCHOR, visible: true }
          : { ...STAIRS_F2_ANCHOR, visible: false };
      }
      const st = STATIONS[id];
      if (!st) {
        return viewMode === 'flat' || activeFloor === 1
          ? { x: STATIONS.pi.x, y: STATIONS.pi.y, visible: true }
          : { ...STAIRS_F2_ANCHOR, visible: false };
      }
      if (viewMode === 'flat') {
        return { ...stationPos(st, 'flat'), visible: true };
      }
      if (st.floor === activeFloor) return { x: st.x, y: st.y, visible: true };
      return activeFloor === 1
        ? { ...STAIRS_F1_ANCHOR, visible: false }
        : { ...STAIRS_F2_ANCHOR, visible: false };
    };

    for (const p of packets) {
      const src = resolveEndpoint(p.fromId);
      const dst = resolveEndpoint(p.toId);
      if (!src.visible && !dst.visible) continue;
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
    activeFloor: 1 | 2,
    viewMode: LabViewMode,
  ): void {
    const dirs: [number, number][] = [
      [-1, -1.2], [-0.4, -1.6], [0.4, -1.6], [1, -1.2],
      [-1.3, -0.3], [1.3, -0.3], [-0.8, 0.5], [0.8, 0.5],
    ];
    for (const sp of sparkles) {
      const st = STATIONS[sp.agentId];
      if (!st || (viewMode === 'floors' && st.floor !== activeFloor)) continue;
      const pos = stationPos(st, viewMode);
      const prog = Math.min(1, (nowMs - sp.startedAt) / sp.durationMs);
      const alpha = Math.max(0, 1 - prog);
      const dist = 6 + prog * 18;
      g.save();
      g.globalAlpha = alpha;
      dirs.forEach(([dx, dy], idx) => {
        const px0 = pos.x + dx * dist;
        const py0 = pos.y - 16 + dy * dist + prog * prog * 8;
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
    const vw = this._virtualW(state.viewMode);
    const sx = cssW / vw;
    const sy = cssH / VIRTUAL_H;
    const scale = Math.min(sx, sy);

    // 1. Crisp Header Board & Interactive Wall Plaques (per floor)
    const boardFont = Math.max(8, Math.min(13, Math.round(6.6 * scale)));
    const plaqueFont = Math.max(7, Math.min(9.5, Math.round(4.5 * scale)));
    const wingFont = Math.max(7.5, Math.min(10.5, Math.round(4.9 * scale)));

    const drawPlaque = (
      cx: number,
      cy: number,
      text: string,
      borderCol: string,
      bgCol = 'rgba(15, 23, 42, 0.92)',
      textCol = '#F8FAFC',
    ) => {
      ctx.font = `700 ${plaqueFont}px ui-monospace, SFMono-Regular, Menlo, Monaco, Consolas, monospace`;
      const pw = Math.ceil(ctx.measureText(text).width + 8);
      const ph = Math.max(11, Math.round(plaqueFont + 4));
      const px0 = Math.round(cx * sx - pw / 2);
      const py0 = Math.round(cy * sy - ph / 2);
      ctx.fillStyle = bgCol;
      ctx.beginPath();
      ctx.roundRect(px0, py0, pw, ph, 3);
      ctx.fill();
      ctx.strokeStyle = borderCol;
      ctx.lineWidth = 1;
      ctx.stroke();
      ctx.fillStyle = textCol;
      ctx.textAlign = 'center';
      ctx.textBaseline = 'middle';
      ctx.fillText(text, px0 + pw / 2, py0 + ph / 2 + 0.5);
    };

    if (state.viewMode === 'floors' && state.activeFloor === 2) {
      ctx.font = `700 ${boardFont}px ui-monospace, SFMono-Regular, Menlo, Monaco, Consolas, monospace`;
      ctx.textAlign = 'center';
      ctx.textBaseline = 'middle';
      ctx.fillStyle = '#F8FAFC';
      ctx.fillText('COMMS STUDIO', 234 * sx, 22 * sy);

      drawPlaque(
        BRAND_WALL_BOX.x + BRAND_WALL_BOX.w / 2,
        BRAND_WALL_BOX.y + BRAND_WALL_BOX.h + 1,
        `BRANDS (${state.brands.length})`,
        state.brandWallHovered ? '#F97316' : 'rgba(249, 115, 22, 0.55)',
        'rgba(24, 24, 27, 0.92)',
        '#FED7AA',
      );
      drawPlaque(
        STYLE_SHELF_BOX.x + STYLE_SHELF_BOX.w / 2,
        STYLE_SHELF_BOX.y + STYLE_SHELF_BOX.h + 1,
        'STYLE GUIDES',
        state.styleShelfHovered ? '#22C55E' : 'rgba(34, 197, 94, 0.55)',
        'rgba(24, 24, 27, 0.92)',
        '#BBF7D0',
      );
      drawPlaque(
        STAIRS_F2_ANCHOR.x,
        STAIRS_F2_BOX.y + STAIRS_F2_BOX.h + 5,
        '↓ FLOOR 1 LAB',
        state.stairsHovered ? '#14B8A6' : 'rgba(20, 184, 166, 0.55)',
        'rgba(15, 23, 42, 0.94)',
        '#99F6E4',
      );

      ctx.font = `700 ${wingFont}px ui-monospace, SFMono-Regular, Menlo, Monaco, Consolas, monospace`;
      ctx.textBaseline = 'middle';
      ctx.textAlign = 'left';
      ctx.fillStyle = '#BAE6FD';
      ctx.fillText('DIGITAL & NEWSLETTER', 26 * sx, 59.5 * sy);
      ctx.fillStyle = '#BBF7D0';
      ctx.fillText('EDITORIAL QA', 284 * sx, 59.5 * sy);
      ctx.fillStyle = '#F5D0FE';
      ctx.fillText('FILMING & PRODUCTION SET', 26 * sx, 201.5 * sy);
    } else {
      ctx.font = `700 ${boardFont}px ui-monospace, SFMono-Regular, Menlo, Monaco, Consolas, monospace`;
      ctx.textAlign = 'center';
      ctx.textBaseline = 'middle';
      ctx.fillStyle = '#F1F5F9';
      ctx.fillText('BRUMMIE RESEARCHER LAB', 256 * sx, 16.5 * sy);

      if (state.viewMode === 'floors') {
        drawPlaque(
          STAIRS_F1_ANCHOR.x,
          STAIRS_F1_BOX.y + STAIRS_F1_BOX.h + 1,
          '↑ FL 2 STUDIO',
          state.stairsHovered ? '#F97316' : 'rgba(249, 115, 22, 0.55)',
          'rgba(15, 23, 42, 0.94)',
          '#FED7AA',
        );
      }

      const libLabel = state.libraryCount > 0 ? `LIBRARY (${state.libraryCount})` : 'LIBRARY';
      drawPlaque(
        LIBRARY_ANCHOR.x,
        LIBRARY_BOX.y + LIBRARY_BOX.h + 1,
        libLabel,
        state.libraryHovered || state.libraryActive ? '#FBBF24' : 'rgba(251, 191, 36, 0.5)',
        state.libraryActive ? '#0F766E' : 'rgba(15, 23, 42, 0.92)',
        '#FEF3C7',
      );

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
      ctx.fillStyle = '#FED7AA';
      ctx.fillText('VISUALISATION HUB', 66 * sx, 134.5 * sy);

      // Flat panoramic right-side Comms Studio labels
      if (state.viewMode === 'flat') {
        ctx.font = `700 ${boardFont}px ui-monospace, SFMono-Regular, Menlo, Monaco, Consolas, monospace`;
        ctx.textAlign = 'center';
        ctx.fillStyle = '#F8FAFC';
        ctx.fillText('COMMS STUDIO', 622 * sx, 22 * sy);
        drawPlaque(
          FLAT_BRAND_WALL_BOX.x + FLAT_BRAND_WALL_BOX.w / 2,
          FLAT_BRAND_WALL_BOX.y + FLAT_BRAND_WALL_BOX.h + 1,
          `BRANDS (${state.brands.length})`,
          state.brandWallHovered ? '#F97316' : 'rgba(249, 115, 22, 0.55)',
          'rgba(24, 24, 27, 0.92)',
          '#FED7AA',
        );
        drawPlaque(
          FLAT_STYLE_SHELF_BOX.x + FLAT_STYLE_SHELF_BOX.w / 2,
          FLAT_STYLE_SHELF_BOX.y + FLAT_STYLE_SHELF_BOX.h + 1,
          'STYLE GUIDES',
          state.styleShelfHovered ? '#22C55E' : 'rgba(34, 197, 94, 0.55)',
          'rgba(24, 24, 27, 0.92)',
          '#BBF7D0',
        );
        ctx.font = `700 ${wingFont}px ui-monospace, SFMono-Regular, Menlo, Monaco, Consolas, monospace`;
        ctx.textAlign = 'left';
        ctx.fillStyle = '#FED7AA';
        ctx.fillText('COMMS & EDITORIAL STUDIO', 534 * sx, 59.5 * sy);
        ctx.fillStyle = '#F5D0FE';
        ctx.fillText('FILMING & PRODUCTION SET', 534 * sx, 213.5 * sy);
      }
    }

    // Wall View Switch plaque + hover tooltip
    const swBox = state.viewMode === 'flat' || state.activeFloor === 1 ? WALL_SWITCH_F1_BOX : WALL_SWITCH_F2_BOX;
    drawPlaque(
      swBox.x + swBox.w / 2,
      swBox.y + swBox.h + 5,
      state.viewMode === 'flat' ? 'FLAT' : '2-FL',
      state.wallSwitchHovered ? '#38BDF8' : 'rgba(148, 163, 184, 0.5)',
      'rgba(15, 23, 42, 0.92)',
      state.viewMode === 'flat' ? '#FDBA74' : '#5EEAD4',
    );
    if (state.wallSwitchHovered) {
      const tipFont = Math.max(8.5, Math.min(11, Math.round(5.6 * scale)));
      ctx.font = `600 ${tipFont}px -apple-system, BlinkMacSystemFont, "Segoe UI", system-ui, sans-serif`;
      const tip =
        state.viewMode === 'flat'
          ? 'Wall switch · Click for 2-Floor view'
          : 'Wall switch · Click for Flat panoramic view';
      const tw = Math.ceil(ctx.measureText(tip).width + 14);
      const th = Math.max(16, Math.round(tipFont + 7));
      const tx = Math.max(6, Math.min(cssW - tw - 6, Math.round((swBox.x + swBox.w / 2) * sx - tw / 2)));
      const ty = Math.round((swBox.y + swBox.h + 13) * sy);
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

    // 2. Crisp Full-Name Multi-Line Station Badges (compact labels in narrow Flat panes!)
    const useCompactLabels = state.viewMode === 'flat' && cssW < 700;
    const tagFont = useCompactLabels
      ? Math.max(7.2, Math.min(9.5, Math.round(5.4 * scale)))
      : Math.max(8.5, Math.min(12, Math.round(5.9 * scale)));
    const lineH = Math.round(tagFont * 1.18);
    ctx.font = `700 ${tagFont}px -apple-system, BlinkMacSystemFont, "Segoe UI", system-ui, sans-serif`;
    ctx.textAlign = 'center';
    ctx.textBaseline = 'middle';

    for (const st of Object.values(STATIONS)) {
      if (state.viewMode === 'floors' && st.floor !== state.activeFloor) continue;
      const agent = state.agents.get(st.id);
      if (!agent) continue;

      const pos = stationPos(st, state.viewMode);
      const isPI = st.id === 'pi' || st.id === 'comms-manager';
      const isWorking = agent.status === 'working';
      const isDone = agent.status === 'done';
      const isSelected = state.selectedId === st.id;

      const lines = useCompactLabels
        ? [st.shortLabel || st.labelLines[0]]
        : st.labelLines;
      let maxLineW = 0;
      for (const ln of lines) {
        maxLineW = Math.max(maxLineW, ctx.measureText(ln).width);
      }

      const padX = Math.max(5, Math.round(4 * scale));
      const padY = Math.max(2.5, Math.round(2 * scale));
      const dotSpace = Math.max(6, Math.round(5 * scale));
      const badgeW = Math.ceil(maxLineW + padX * 2 + dotSpace);
      const badgeH = Math.ceil(lines.length * lineH + padY * 2);
      const deskH = isPI ? 20 : 16;

      let cx = pos.x * sx;
      const topY = (pos.y - 2 + deskH + 2.5) * sy;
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
    const messageBubbles: SpeechBubble[] = state.bubbles.filter(
      (b) =>
        b.expiresAt > nowMs &&
        (state.viewMode === 'flat' || STATIONS[b.agentId]?.floor === state.activeFloor),
    );
    const msgAgentIds = new Set(messageBubbles.map((b) => b.agentId));

    interface OverlayBubble {
      agentId: string;
      text: string;
      color: string;
      kind: 'message' | 'working' | 'hover';
    }
    const items: OverlayBubble[] = [];

    for (const st of Object.values(STATIONS)) {
      if (state.viewMode === 'floors' && st.floor !== state.activeFloor) continue;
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
      const pos = stationPos(st, state.viewMode);

      const isWorkingPill = item.kind === 'working';
      const maxChars = isWorkingPill ? 26 : 42;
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

      let bx = Math.round(pos.x * sx - bw / 2);
      bx = Math.max(6, Math.min(cssW - bw - 6, bx));
      let by = Math.max(5, Math.round((pos.y - 36) * sy - bh * 0.35));

      // Gentle vertical anti-overlap nudge if two neighbouring desks are active
      for (const prev of placedBoxes) {
        const overlapX = bx < prev.x + prev.w + 4 && bx + bw + 4 > prev.x;
        const overlapY = by < prev.y + prev.h + 3 && by + bh + 3 > prev.y;
        if (overlapX && overlapY) {
          by = Math.max(4, prev.y - bh - 4);
        }
      }
      placedBoxes.push({ x: bx, y: by, w: bw, h: bh });

      const tipX = Math.max(bx + 9, Math.min(bx + bw - 9, pos.x * sx));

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
