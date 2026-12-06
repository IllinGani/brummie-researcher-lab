#!/usr/bin/env python3
"""Reusable zero-dependency 1080x1350 editorial carousel HTML + PNG renderer driven by local Brand Kits."""

from __future__ import annotations

import argparse
import html as html_lib
import json
import shutil
import subprocess
import sys
import tempfile
from pathlib import Path
from typing import Any, Dict, List

SCRIPT_DIR = str(Path(__file__).resolve().parent)
if SCRIPT_DIR not in sys.path:
    sys.path.insert(0, SCRIPT_DIR)

from brand_kit import load_brand  # type: ignore[import-not-found]


def build_css(pal: Dict[str, str]) -> str:
    primary = pal.get("primary", "#0F3D5E")
    secondary = pal.get("secondary", "#14B8A6")
    accent = pal.get("accent", "#F59E0B")
    bg_light = pal.get("background_light", "#F8FAFC")
    bg_dark = pal.get("background_dark", "#0B1928")
    text_light = pal.get("text_light", "#0F172A")
    text_dark = pal.get("text_dark", "#F8FAFC")
    return f"""
* {{ box-sizing: border-box; margin: 0; padding: 0; }}
.slide {{
  width: 1080px; height: 1350px; position: relative; overflow: hidden;
  display: flex; flex-direction: column; justify-content: space-between;
  padding: 78px 80px 68px 80px;
  font-family: -apple-system, BlinkMacSystemFont, "Inter", "Segoe UI", Arial, sans-serif;
  background: {bg_light}; color: {text_light};
}}
.slide.dark {{ background: linear-gradient(155deg, {bg_dark} 0%, {primary} 70%); color: {text_dark}; }}
.top-bar {{ display: flex; align-items: center; justify-content: space-between; }}
.eyebrow {{ display: inline-flex; align-items: center; gap: 12px; font-size: 21px; font-weight: 800; letter-spacing: 0.14em; text-transform: uppercase; color: {secondary}; }}
.eyebrow-bar {{ width: 34px; height: 5px; border-radius: 3px; background: {secondary}; }}
.slide-num {{ font-size: 21px; font-weight: 700; color: #64748B; background: #E2E8F0; padding: 8px 18px; border-radius: 999px; }}
.slide.dark .slide-num {{ color: #E2E8F0; background: rgba(255,255,255,0.12); }}
.main-content {{ flex: 1; display: flex; flex-direction: column; justify-content: center; gap: 30px; padding: 20px 0; }}
h1 {{ font-size: 62px; line-height: 1.1; font-weight: 800; letter-spacing: -0.025em; color: {primary}; }}
.slide.dark h1 {{ font-size: 66px; color: #FFFFFF; }}
.lead {{ font-size: 32px; line-height: 1.45; color: #334155; }}
.slide.dark .lead {{ color: #E2E8F0; }}
.card {{ background: #FFFFFF; border: 2px solid #E2E8F0; border-left: 10px solid {secondary}; border-radius: 22px; padding: 32px 36px; }}
.card.accent {{ border-left-color: {accent}; }}
.card-body {{ font-size: 27px; line-height: 1.42; color: #1E293B; }}
.card-sub {{ font-size: 20px; color: #64748B; margin-top: 10px; font-weight: 600; }}
.footer-bar {{ display: flex; align-items: center; justify-content: space-between; padding-top: 24px; border-top: 2px solid #E2E8F0; }}
.slide.dark .footer-bar {{ border-top-color: rgba(255,255,255,0.16); }}
.brand-mark {{ display: flex; align-items: center; gap: 12px; font-size: 23px; font-weight: 800; color: {primary}; }}
.slide.dark .brand-mark {{ color: #FFFFFF; }}
.brand-dot {{ width: 15px; height: 15px; border-radius: 50%; background: {secondary}; }}
.swipe-tag {{ font-size: 21px; font-weight: 700; color: {secondary}; }}
"""


def render_slide_html(slide: Dict[str, Any], idx: int, total: int, brand: Dict[str, Any]) -> str:
    theme_cls = "dark" if slide.get("theme") == "dark" else ""
    eyebrow = html_lib.escape(str(slide.get("eyebrow") or ""))
    headline = html_lib.escape(str(slide.get("headline") or ""))
    body = html_lib.escape(str(slide.get("body") or ""))
    bullets = slide.get("bullets") or []
    source = html_lib.escape(str(slide.get("source") or ""))
    handle = html_lib.escape(str(brand.get("handle") or brand.get("display_name") or ""))
    cards_html = ""
    for i, b in enumerate(bullets):
        acc = " accent" if i % 2 == 1 else ""
        cards_html += f'<div class="card{acc}"><div class="card-body">{html_lib.escape(str(b))}</div></div>'
    src_html = f'<div class="card-sub">{source}</div>' if source else ""
    swipe = "Save &amp; Share" if idx == total else f"{idx} / {total} &rarr;"
    return f"""
    <div class="slide {theme_cls}">
      <div class="top-bar">
        <div class="eyebrow"><span class="eyebrow-bar"></span>{eyebrow}</div>
        <div class="slide-num">{idx} / {total}</div>
      </div>
      <div class="main-content">
        <h1>{headline}</h1>
        {f'<p class="lead">{body}</p>' if body else ''}
        {cards_html}
        {src_html}
      </div>
      <div class="footer-bar">
        <div class="brand-mark"><span class="brand-dot"></span>{handle}</div>
        <div class="swipe-tag">{swipe}</div>
      </div>
    </div>
    """


def main() -> int:
    parser = argparse.ArgumentParser(description="Render Brand-Kit 1080x1350 carousel preview HTML (+ optional macOS PNGs)")
    parser.add_argument("spec_json", help="JSON file containing {'title': ..., 'slides': [...]}")
    parser.add_argument("--brand", required=True, help="Brand Kit slug")
    parser.add_argument("--out-dir", required=True, help="Output directory (e.g. 04_approved_renders)")
    parser.add_argument("--stem", default="carousel", help="Filename prefix")
    parser.add_argument("--png", action="store_true", help="Also render 1080x1350 PNGs via macOS Swift WKWebView")
    args = parser.parse_args()

    brand, _ = load_brand(args.brand)
    spec = json.loads(Path(args.spec_json).read_text(encoding="utf-8"))
    slides: List[Dict[str, Any]] = spec.get("slides") or []
    if not slides:
        raise SystemExit("Spec JSON must include a non-empty 'slides' list.")

    out_dir = Path(args.out_dir).expanduser().resolve()
    out_dir.mkdir(parents=True, exist_ok=True)
    css = build_css(brand.get("palette") or {})
    total = len(slides)
    markups = [render_slide_html(s, i + 1, total, brand) for i, s in enumerate(slides)]

    thumbs = "".join(
        f'<div class="thumb-card"><div class="thumb-label">Slide {i+1} of {total} (1080x1350)</div>'
        f'<div class="scale-box"><div class="scale-inner">{m}</div></div></div>'
        for i, m in enumerate(markups)
    )
    title = html_lib.escape(str(spec.get("title") or args.stem))
    preview_html = f"""<!doctype html><html lang="en-GB"><head><meta charset="utf-8"><title>{title}</title>
<style>{css}
body {{ background:#0B1928; color:#F8FAFC; font-family:-apple-system,BlinkMacSystemFont,"Segoe UI",Arial,sans-serif; padding:24px; }}
.grid {{ max-width:1400px; margin:0 auto; display:grid; grid-template-columns:repeat(auto-fill,minmax(320px,1fr)); gap:22px; }}
.thumb-card {{ background:#162436; border:1px solid rgba(148,163,184,0.24); border-radius:14px; padding:12px; }}
.thumb-label {{ font-size:12px; font-weight:700; color:#5EEAD4; margin-bottom:8px; text-transform:uppercase; }}
.scale-box {{ width:300px; height:375px; overflow:hidden; border-radius:10px; margin:0 auto; }}
.scale-inner {{ width:1080px; height:1350px; transform:scale(0.277778); transform-origin:top left; }}
</style></head><body><h2 style="max-width:1400px;margin:0 auto 18px;">{title}</h2><div class="grid">{thumbs}</div></body></html>"""

    preview_path = out_dir / f"{args.stem}_preview.html"
    preview_path.write_text(preview_html, encoding="utf-8")
    print(f"Preview written: {preview_path}")

    if args.png and shutil.which("swift") and sys.platform == "darwin":
        with tempfile.TemporaryDirectory(prefix="brummie_slides_") as tmp:
            tdir = Path(tmp)
            for i, m in enumerate(markups, start=1):
                (tdir / f"slide_{i:02d}.html").write_text(
                    f'<!doctype html><html><head><meta charset="utf-8"><style>html,body{{width:1080px;height:1350px;margin:0;overflow:hidden}}{css}</style></head><body>{m}</body></html>',
                    encoding="utf-8",
                )
            swift_src = f"""import Cocoa
import WebKit
let htmlDir = "{tdir}"
let outDir = "{out_dir}"
let stem = "{args.stem}"
class R: NSObject, WKNavigationDelegate {{
  let app = NSApplication.shared; var w: NSWindow!; var wv: WKWebView!; var i = 1; let n = {total}
  func start() {{
    app.setActivationPolicy(.accessory)
    let r = NSRect(x:0,y:0,width:1080,height:1350)
    w = NSWindow(contentRect:r, styleMask:[.borderless], backing:.buffered, defer:false)
    wv = WKWebView(frame:r, configuration:WKWebViewConfiguration()); wv.navigationDelegate = self
    w.contentView = wv; w.orderFrontRegardless(); next(); app.run()
  }}
  func next() {{
    if i > n {{ app.terminate(nil); return }}
    let u = URL(fileURLWithPath: String(format:"%@/%@_%02d.html", htmlDir, "slide", i))
    wv.loadFileURL(u, allowingReadAccessTo: u.deletingLastPathComponent())
  }}
  func webView(_ webView: WKWebView, didFinish navigation: WKNavigation!) {{
    DispatchQueue.main.asyncAfter(deadline:.now()+0.15) {{
      let c = WKSnapshotConfiguration(); c.rect = CGRect(x:0,y:0,width:1080,height:1350); c.snapshotWidth = 1080
      webView.takeSnapshot(with:c) {{ img, _ in
        if let img = img, let tiff = img.tiffRepresentation, let rep = NSBitmapImageRep(data:tiff),
           let tgt = NSBitmapImageRep(bitmapDataPlanes:nil, pixelsWide:1080, pixelsHigh:1350, bitsPerSample:8, samplesPerPixel:4, hasAlpha:true, isPlanar:false, colorSpaceName:.deviceRGB, bytesPerRow:0, bitsPerPixel:0) {{
          NSGraphicsContext.saveGraphicsState(); NSGraphicsContext.current = NSGraphicsContext(bitmapImageRep:tgt)
          rep.draw(in:NSRect(x:0,y:0,width:1080,height:1350)); NSGraphicsContext.restoreGraphicsState()
          if let png = tgt.representation(using:.png, properties:[:]) {{
            let p = String(format:"%@/%@_slide_%02d.png", outDir, stem, self.i)
            try? png.write(to:URL(fileURLWithPath:p)); print("Rendered", p)
          }}
        }}
        self.i += 1; self.next()
      }}
    }}
  }}
}}
R().start()
"""
            sw_p = tdir / "render.swift"
            sw_p.write_text(swift_src, encoding="utf-8")
            subprocess.run(["swift", str(sw_p)], check=True)
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
