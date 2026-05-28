#!/usr/bin/env python3
"""
Weekly Status Report — HTML Builder (Self-Contained Dashboard)
Executive / C-Suite Edition

Generates a single branded HTML file for any engagement.
No external dependencies — inline CSS, base64 logo, SVG charts.
Designed for client C-suite consumption.

Usage:
    python3 build_weekly_status_html.py /tmp/gdi_status_content.json output.html
"""

import json
import os
import re
import subprocess
import sys
import base64
import math
from datetime import datetime, timedelta
from html import escape as he

# ── COLOR HELPERS ─────────────────────────────────────────────────────────────

def hex_to_rgb(h):
    h = h.lstrip("#")
    return int(h[0:2], 16), int(h[2:4], 16), int(h[4:6], 16)


def lighten(h, f=0.88):
    r, g, b = hex_to_rgb(h)
    return "#{:02x}{:02x}{:02x}".format(
        min(int(r + (255 - r) * f), 255),
        min(int(g + (255 - g) * f), 255),
        min(int(b + (255 - b) * f), 255),
    )


def rag(s):
    s = (s or "").lower()
    if s in ("done", "on track", "in progress", "green", "resolved"):
        return "#27ae60"
    if s in ("at risk", "amber", "monitoring", "mitigating", "captured", "analyzing"):
        return "#f59e0b"
    if s in ("overdue", "red", "escalating"):
        return "#ef4444"
    return "#94a3b8"


def health_meta(h):
    """Return (css_class, dot_color, label) for overall_health value."""
    h = (h or "green").lower()
    if h == "green":
        return "health-green", "#27ae60", "On Track"
    if h in ("amber", "yellow"):
        return "health-amber", "#f59e0b", "Monitor"
    return "health-red", "#ef4444", "At Risk"


def load_b64(path):
    if not path or not os.path.exists(path):
        return None
    ext = os.path.splitext(path)[1].lower().lstrip(".")
    mime = {
        "png": "image/png", "jpg": "image/jpeg", "jpeg": "image/jpeg",
        "gif": "image/gif", "svg": "image/svg+xml",
    }.get(ext, "image/png")
    with open(path, "rb") as f:
        return f"data:{mime};base64,{base64.b64encode(f.read()).decode()}"


def fmt_date(date_str, fmt="%b %-d"):
    """Format YYYY-MM-DD to readable date. Falls back gracefully."""
    try:
        return datetime.strptime(date_str, "%Y-%m-%d").strftime(fmt)
    except (ValueError, TypeError):
        return date_str or ""


def days_until(date_str):
    """Return integer days from today to date_str. Negative = past."""
    try:
        return (datetime.strptime(date_str, "%Y-%m-%d") - datetime.now()).days
    except (ValueError, TypeError):
        return None


# ── BRAND ─────────────────────────────────────────────────────────────────────

class Brand:
    def __init__(self, data):
        b = data.get("branding", {})
        self.primary = b.get("primary_color", "#133484")
        self.secondary = b.get("secondary_color", "#f2a43a")
        self.primary_light = lighten(self.primary, 0.92)
        self.secondary_light = lighten(self.secondary, 0.92)
        lp = b.get("logo_path", "")
        if lp and not os.path.isabs(lp):
            lp = os.path.normpath(os.path.join(os.path.dirname(__file__), "..", lp))
        self.logo_b64 = load_b64(lp) if lp else None

    def palette(self, n):
        base = [
            self.primary, self.secondary, "#22c55e", "#ef4444", "#8b5cf6",
            self.primary_light, self.secondary_light, "#6b7280",
        ]
        return (base * ((n // len(base)) + 1))[:n]


# ── CSS ───────────────────────────────────────────────────────────────────────

def build_css(b):
    return f"""
*,*::before,*::after{{box-sizing:border-box;margin:0;padding:0}}
:root{{
  --p:{b.primary};--s:{b.secondary};
  --pl:{b.primary_light};--sl:{b.secondary_light};
  --bg:#f1f3f5;--sur:#fff;--txt:#1e293b;--mut:#64748b;
  --trk:#e2e8f0;--rad:10px;
  --shd:0 1px 3px rgba(0,0,0,.06),0 4px 12px rgba(0,0,0,.06);
  --green:#27ae60;--amber:#f59e0b;--red:#ef4444;
}}
body{{font-family:-apple-system,BlinkMacSystemFont,'Segoe UI',Roboto,Helvetica,Arial,sans-serif;
  background:var(--bg);color:var(--txt);font-size:14px;line-height:1.5;
  -webkit-font-smoothing:antialiased}}
a{{color:var(--p);text-decoration:none}}a:hover{{text-decoration:underline}}
.page{{max-width:1160px;margin:0 auto;padding:0 20px 48px}}

/* ── HEADER ── */
.rpt-header{{background:var(--p);color:#fff;padding:22px 36px;
  display:flex;align-items:center;justify-content:space-between;
  margin-bottom:0;border-bottom:4px solid var(--s)}}
.rpt-header .title{{font-size:20px;font-weight:800;letter-spacing:-.4px}}
.rpt-header .sub{{font-size:12px;opacity:.7;margin-top:4px}}
.rpt-header-right{{display:flex;align-items:center;gap:18px}}
.rpt-header img{{height:50px;max-width:190px;object-fit:contain;
  background:#fff;border-radius:6px;padding:5px 10px}}

/* ── HEALTH BADGE ── */
.health-badge{{display:flex;align-items:center;gap:7px;
  padding:6px 14px;border-radius:99px;font-size:12px;font-weight:700;
  letter-spacing:.5px;white-space:nowrap}}
.health-badge .hb-dot{{width:9px;height:9px;border-radius:50%;flex-shrink:0}}
.health-green{{background:#fff;color:#1a7a45;border:2px solid #27ae60}}
.health-green .hb-dot{{background:#27ae60}}
.health-amber{{background:#fff;color:#92400e;border:2px solid #f59e0b}}
.health-amber .hb-dot{{background:#f59e0b}}
.health-red{{background:#fff;color:#991b1b;border:2px solid #ef4444}}
.health-red .hb-dot{{background:#ef4444}}

/* ── HERO STRIP ── */
.hero-strip{{background:var(--sur);border-radius:0 0 var(--rad) var(--rad);
  box-shadow:var(--shd);margin-bottom:18px;
  display:grid;grid-template-columns:auto 1px 1fr;
  align-items:stretch;overflow:hidden}}
.hero-countdown{{padding:22px 40px;text-align:center;min-width:200px;
  display:flex;flex-direction:column;justify-content:center;align-items:center}}
.hero-number{{font-size:72px;font-weight:900;line-height:1;color:var(--p)}}
.hero-unit{{font-size:13px;font-weight:700;color:var(--mut);text-transform:uppercase;
  letter-spacing:.8px;margin-top:4px}}
.hero-target{{font-size:11px;color:var(--mut);margin-top:6px}}
.hero-divider{{background:var(--trk);width:1px;margin:20px 0}}
.hero-context{{padding:22px 32px;display:flex;flex-direction:column;justify-content:center;gap:10px}}
.hero-context-row{{display:flex;align-items:center;gap:10px;font-size:13px}}
.hero-context-row .hc-label{{color:var(--mut);min-width:120px;font-size:11px;
  font-weight:700;text-transform:uppercase;letter-spacing:.5px}}
.hero-context-row .hc-val{{font-weight:600;color:var(--txt)}}
@media(max-width:640px){{
  .hero-strip{{grid-template-columns:1fr}}
  .hero-divider{{display:none}}
}}

/* ── SECTION CARD ── */
.card{{background:var(--sur);border-radius:var(--rad);box-shadow:var(--shd);
  margin-bottom:18px;overflow:hidden}}
.card-header{{padding:14px 22px 11px;border-left:5px solid var(--s)}}
.card-header h2{{font-size:14px;font-weight:700;color:var(--p);
  text-transform:capitalize;display:flex;align-items:center;gap:8px}}
.card-subtitle{{font-size:10px;font-weight:600;color:var(--mut);
  text-transform:uppercase;letter-spacing:.4px;margin-top:2px}}
.card-header .card-badge{{font-size:10px;font-weight:700;padding:2px 8px;
  border-radius:99px;background:var(--sl);color:var(--p)}}
.card-body{{padding:16px 22px 20px}}

/* ── SECTION DIVIDER ── */
.sect-div{{background:var(--p);color:#fff;padding:14px 36px;margin-bottom:18px;
  border-radius:var(--rad);font-size:14px;font-weight:700}}
.sect-div.sec{{background:var(--s)}}

/* ── KPI GRID ── */
.kpi-grid{{display:grid;grid-template-columns:repeat(6,1fr);gap:12px;margin-bottom:18px}}
@media(max-width:860px){{.kpi-grid{{grid-template-columns:repeat(3,1fr)}}}}
@media(max-width:520px){{.kpi-grid{{grid-template-columns:repeat(2,1fr)}}}}
.kpi{{background:var(--sur);border-radius:var(--rad);box-shadow:var(--shd);
  padding:18px 10px 14px;border-top:4px solid var(--s);text-align:center;
  display:flex;flex-direction:column;justify-content:center}}
.kpi.kpi-danger{{border-top-color:var(--red)}}
.kpi.kpi-warn{{border-top-color:var(--amber)}}
.kpi.kpi-good{{border-top-color:var(--green)}}
.kpi .lbl{{font-size:12px;font-weight:700;color:var(--mut);letter-spacing:.6px;
  text-transform:uppercase;margin-bottom:8px}}
.kpi .val{{font-size:48px;font-weight:900;color:var(--p);line-height:1}}
.kpi.kpi-danger .val{{color:var(--red)}}
.kpi.kpi-warn .val{{color:var(--amber)}}
.kpi.kpi-good .val{{color:var(--green)}}
.kpi.kpi-orange{{border-top-color:#f97316}}
.kpi.kpi-orange .val{{color:#f97316}}
.kpi.kpi-blue{{border-top-color:#1a56db}}
.kpi.kpi-blue .val{{color:#1a56db}}
.kpi.kpi-navy{{border-top-color:var(--p)}}
.kpi.kpi-gray{{border-top-color:#94a3b8}}
.kpi.kpi-gray .val{{color:#94a3b8}}
.kpi .sub{{font-size:11px;color:var(--mut);margin-top:5px;min-height:16px}}

/* ── DASHBOARD GRID ── */
.dash-grid{{display:grid;grid-template-columns:1fr 320px;gap:18px}}
@media(max-width:800px){{.dash-grid{{grid-template-columns:1fr}}}}
.dash-label{{font-size:11px;font-weight:700;color:var(--p);text-transform:uppercase;
  letter-spacing:.6px;margin-bottom:8px}}
.narrative{{background:var(--bg);border-radius:8px;padding:14px 16px;
  font-size:13px;line-height:1.8;flex:1}}
.narrative p{{margin-bottom:6px;padding-left:1.1em;text-indent:-1.1em}}
.narrative p:last-child{{margin-bottom:0}}
.narr-col{{display:flex;flex-direction:column;height:100%}}
.overdue-list{{border-left:3px solid var(--red);background:#fff5f5;border-radius:0 6px 6px 0;
  padding:10px 14px;margin-bottom:14px}}
.overdue-list .od-hdr{{font-size:10px;font-weight:700;color:var(--red);text-transform:uppercase;
  letter-spacing:.6px;margin-bottom:6px}}
.overdue-list .od-item{{display:flex;justify-content:space-between;align-items:baseline;
  font-size:12px;line-height:1.6;gap:12px}}
.overdue-list .od-name{{color:#1e293b;font-weight:600;flex:1}}
.overdue-list .od-meta{{color:#64748b;white-space:nowrap;font-size:11px}}
.overdue-list .od-days{{color:var(--red);font-weight:700;white-space:nowrap;font-size:11px}}
.budget-box{{background:var(--bg);border-radius:8px;padding:14px 16px}}
.budget-box h3{{font-size:11px;font-weight:700;color:var(--p);text-transform:uppercase;
  letter-spacing:.6px;margin-bottom:8px}}
.b-hdr{{display:grid;grid-template-columns:1fr 52px 52px;gap:4px;
  font-size:10px;font-weight:700;color:var(--mut);text-transform:uppercase;
  letter-spacing:.5px;padding-bottom:5px;border-bottom:1px solid var(--trk);margin-bottom:8px}}
.b-hdr span{{text-align:right}}
.b-hdr span:first-child{{text-align:left}}
.b-row{{margin-bottom:11px}}
.b-row:last-child{{margin-bottom:0}}
.b-name{{font-size:12px;font-weight:600;margin-bottom:4px;
  display:grid;grid-template-columns:1fr 52px 52px;gap:4px;align-items:baseline}}
.b-pct{{font-size:12px;font-weight:700;text-align:right}}
.b-pct-rem{{font-size:12px;font-weight:600;color:var(--mut);text-align:right}}
.b-meta{{font-size:11px;color:var(--mut);margin-top:3px}}
.track{{height:9px;background:var(--trk);border-radius:99px;overflow:hidden}}
.fill{{height:100%;border-radius:99px}}
.combined .track{{height:12px}}
.b-divider{{border:none;border-top:1px solid var(--trk);margin:11px 0}}
.pace-wrap{{margin-top:2px}}
.pace-row{{display:grid;grid-template-columns:112px 1fr 36px;gap:6px;align-items:center;margin-bottom:7px}}
.pace-lbl{{font-size:11px;color:var(--mut);white-space:nowrap}}
.pace-pct{{font-size:11px;font-weight:700;text-align:right}}
.pace-indicator{{font-size:11px;font-weight:600;margin-top:5px;display:flex;align-items:center;gap:4px}}

/* ── CLIENT ACTIONS ── */
.action-item{{display:flex;align-items:flex-start;gap:12px;
  padding:12px 14px;background:var(--bg);border-radius:8px;
  margin-bottom:8px;border-left:3px solid var(--amber)}}
.action-item.done{{border-left-color:var(--green);opacity:.75}}
.action-item.overdue{{border-left-color:var(--red)}}
.action-item.open{{border-left-color:#1a56db}}
.action-body{{flex:1;min-width:0}}
.action-text{{font-size:13px;font-weight:600;color:var(--txt);margin-bottom:4px}}
.action-meta{{display:flex;flex-wrap:wrap;gap:10px;align-items:center}}
.action-owner{{font-size:11px;color:var(--p);font-weight:600}}
.action-due{{font-size:11px;color:var(--mut)}}
.action-due.overdue{{color:var(--red);font-weight:700}}
.action-status{{font-size:10px;font-weight:700;padding:2px 7px;border-radius:99px}}
.status-pending{{background:#fef3c7;color:#92560a}}
.status-open{{background:#e8f0fe;color:#1a56db}}
.status-done{{background:#dcfce7;color:#166534}}
.status-overdue{{background:#fee2e2;color:#991b1b}}
.action-link{{font-size:11px;color:var(--p);white-space:nowrap;margin-left:auto;flex-shrink:0}}
.empty-state{{font-size:13px;color:var(--mut);font-style:italic;padding:8px 0}}

/* ── DECISIONS ── */
.decisions-grid{{display:grid;grid-template-columns:1fr 1fr;gap:18px}}
@media(max-width:640px){{.decisions-grid{{grid-template-columns:1fr}}}}
.decisions-col h3{{font-size:12px;font-weight:700;text-transform:uppercase;
  letter-spacing:.5px;margin-bottom:12px;display:flex;align-items:center;gap:6px}}
.decisions-col.made h3{{color:var(--green)}}
.decisions-col.needed h3{{color:var(--amber)}}
.decision-item{{padding:10px 12px;border-radius:7px;margin-bottom:8px}}
.decision-item:last-child{{margin-bottom:0}}
.decisions-col.made .decision-item{{background:#f0fdf4;border-left:3px solid var(--green)}}
.decisions-col.needed .decision-item{{background:#fffbeb;border-left:3px solid var(--amber)}}
.decision-desc{{font-size:13px;color:var(--txt);margin-bottom:4px;line-height:1.45}}
.decision-meta{{font-size:11px;color:var(--mut)}}
.decision-link{{font-size:11px;color:var(--p);margin-top:3px;display:inline-block}}

/* ── COMING UP ── */
.coming-up-list{{display:flex;flex-direction:column;gap:0}}
.coming-up-item{{display:grid;grid-template-columns:70px 18px 1fr auto;
  gap:10px;align-items:center;padding:10px 2px;
  border-bottom:1px solid var(--trk)}}
.coming-up-item:last-child{{border-bottom:none}}
.cu-date{{font-size:12px;font-weight:700;color:var(--p);white-space:nowrap}}
.cu-dot{{width:10px;height:10px;border-radius:50%;flex-shrink:0}}
.cu-dot.milestone{{border-radius:2px;transform:rotate(45deg)}}
.cu-label{{font-size:13px;color:var(--txt)}}
.cu-badge{{font-size:10px;font-weight:700;padding:2px 8px;border-radius:99px;
  white-space:nowrap}}
.cu-badge.milestone{{background:#dcfce7;color:#166534}}
.cu-badge.meeting{{background:#f0f9ff;color:#0369a1}}
.cu-badge.deadline{{background:#fee2e2;color:#991b1b}}
.cu-badge.review{{background:#f5f3ff;color:#6d28d9}}
.cu-badge.phase{{background:var(--sl);color:var(--s)}}

/* ── GANTT ── */
.gantt-wrap{{overflow-x:auto;border-radius:8px}}
.gantt-wrap svg{{min-width:700px;width:100%;display:block}}

/* ── KPI CHARTS ── */
.chart-grid{{display:grid;gap:16px}}
.chart-grid.n1{{grid-template-columns:1fr}}
.chart-grid.n2{{grid-template-columns:1fr 1fr}}
.chart-grid.n3{{grid-template-columns:1fr 1fr 1fr}}
.chart-grid.n4{{grid-template-columns:1fr 1fr}}
@media(max-width:680px){{.chart-grid{{grid-template-columns:1fr!important}}}}
.chart-panel{{background:var(--bg);border-radius:8px;padding:14px;
  border-top:3px solid var(--s);display:flex;flex-direction:column}}
.bar-chart-wrap{{flex:1;min-height:160px;display:flex;flex-direction:column}}
.bar-chart-wrap svg{{flex:1;width:100%;height:100%}}
.chart-panel h3{{font-size:11px;font-weight:700;color:var(--p);
  text-transform:uppercase;letter-spacing:.5px;margin-bottom:10px}}
.chart-legend{{display:flex;flex-wrap:wrap;gap:8px;margin-top:10px}}
.legend-item{{display:flex;align-items:center;gap:5px;font-size:11px;color:var(--mut)}}
.legend-dot{{width:10px;height:10px;border-radius:2px;flex-shrink:0}}

/* ── REQUIREMENTS ── */
.req-cards{{display:grid;grid-template-columns:repeat(5,1fr);gap:10px;margin-bottom:18px}}
@media(max-width:640px){{.req-cards{{grid-template-columns:repeat(3,1fr)}}}}
.rc{{background:var(--bg);border-radius:8px;padding:11px 8px;text-align:center}}
.rc .rl{{font-size:10px;font-weight:700;color:var(--mut);text-transform:uppercase;
  letter-spacing:.5px;margin-bottom:5px}}
.rc .rv{{font-size:22px;font-weight:800}}
.req-list{{display:grid;grid-template-columns:1fr 1fr;gap:10px}}
@media(max-width:580px){{.req-list{{grid-template-columns:1fr}}}}
.req-item{{background:var(--bg);border-radius:6px;padding:9px 11px}}
.req-item-hdr{{display:flex;justify-content:space-between;font-size:12px;
  font-weight:600;margin-bottom:5px}}
.req-item-cnt{{color:var(--mut);font-weight:400}}

/* ── RAIDD ── */
.raidd-item{{display:flex;align-items:stretch;gap:10px;padding:10px 12px;
  background:var(--bg);border-radius:8px;margin-bottom:7px}}
.raidd-item:last-child{{margin-bottom:0}}
.ri-dot{{width:8px;height:8px;border-radius:50%;flex-shrink:0;align-self:center}}
.ri-badge{{font-size:10px;font-weight:700;padding:1px 7px;border-radius:4px;
  white-space:nowrap;flex-shrink:0;align-self:center}}
.ri-body{{flex:1;min-width:0;align-self:center}}
.ri-desc{{font-size:13px;line-height:1.5}}
.ri-right{{display:flex;flex-direction:column;align-items:flex-end;justify-content:center;
  gap:6px;flex-shrink:0;padding-left:12px;border-left:1px solid var(--trk);min-width:110px}}
.ri-status-pill{{font-size:10px;font-weight:700;padding:3px 9px;border-radius:99px;
  white-space:nowrap;text-align:center}}
.ri-link{{font-size:11px;color:var(--p);white-space:nowrap;text-decoration:none}}
.ri-link:hover{{text-decoration:underline}}

/* ── ACTIVITY ── */
.act-person{{display:grid;grid-template-columns:155px 1fr;gap:14px;
  align-items:start;padding:11px 13px;background:var(--bg);
  border-radius:8px;margin-bottom:8px}}
.act-person:last-child{{margin-bottom:0}}
@media(max-width:580px){{.act-person{{grid-template-columns:1fr}}}}
.act-name{{font-size:13px;font-weight:700;color:var(--p)}}
.act-badge{{display:inline-block;background:var(--s);color:#fff;
  font-size:9px;font-weight:700;padding:2px 7px;border-radius:99px;margin-top:3px}}
.act-summary{{font-size:12px;color:var(--mut);margin-bottom:5px}}
.act-ws-tags{{display:flex;flex-wrap:wrap;gap:5px;margin-top:5px}}
.act-ws-tag{{font-size:10px;font-weight:600;letter-spacing:.3px;padding:2px 8px;border-radius:99px;white-space:nowrap}}
.act-tasks{{list-style:none;padding:0}}
.act-tasks li{{font-size:11px;color:var(--mut);padding:2px 0;
  display:flex;align-items:baseline;gap:5px}}
.act-tasks li::before{{content:'·';color:var(--s);font-size:16px;line-height:1;flex-shrink:0}}

/* ── WORKSTREAMS ── */
.ws-item{{display:grid;grid-template-columns:14px 1fr 80px;gap:10px;
  align-items:center;padding:10px 12px;background:var(--bg);
  border-radius:8px;margin-bottom:7px}}
.ws-item:last-child{{margin-bottom:0}}
.ws-dot{{width:11px;height:11px;border-radius:50%}}
.ws-name{{font-size:13px;font-weight:600}}

/* ── RESOURCES ── */
.res-grid{{display:grid;grid-template-columns:1fr 1fr;gap:11px}}
@media(max-width:560px){{.res-grid{{grid-template-columns:1fr}}}}
.res-item{{padding:12px 14px;background:var(--bg);border-radius:8px;
  border-left:4px solid var(--s)}}
.res-lbl{{font-size:13px;font-weight:700;margin-bottom:3px}}
.res-desc{{font-size:11px;color:var(--mut)}}

/* ── PROGRESS BAR ── */
.pbar{{height:7px;background:var(--trk);border-radius:99px;overflow:hidden;margin-top:5px}}
.pbar-fill{{height:100%;border-radius:99px}}

/* ── FOOTER ── */
.rpt-footer{{background:var(--p);color:#fff;padding:20px 36px;
  display:flex;align-items:center;justify-content:space-between;
  border-radius:var(--rad);margin-top:8px;border-top:4px solid var(--s)}}
.footer-name{{font-size:16px;font-weight:700;margin-bottom:3px}}
.footer-role{{font-size:12px;opacity:.75}}
.footer-email{{font-size:12px;color:var(--s);margin-top:3px}}
.footer-logo img{{height:42px;background:#fff;border-radius:6px;padding:5px 10px}}
.footer-right{{display:flex;flex-direction:column;align-items:flex-end;gap:10px}}
.print-btn{{background:var(--s);color:#fff;border:none;border-radius:6px;
  padding:8px 18px;font-size:13px;font-weight:700;cursor:pointer;
  display:flex;align-items:center;gap:7px;letter-spacing:.3px}}
.print-btn:hover{{opacity:.88}}
@media print{{.print-btn{{display:none}}}}

@media print{{
  body{{background:#fff}}
  .card{{box-shadow:none;border:1px solid #e2e8f0}}
  .rpt-header,.rpt-footer,.sect-div,.hero-strip{{-webkit-print-color-adjust:exact;print-color-adjust:exact}}
  .kpi{{-webkit-print-color-adjust:exact;print-color-adjust:exact}}
}}
"""


# ── SVG CHARTS ────────────────────────────────────────────────────────────────

def _arc_path(cx, cy, r, inner_r, start_deg, end_deg):
    sa = math.radians(start_deg - 90)
    ea = math.radians(end_deg - 90)
    x1, y1 = cx + r * math.cos(sa), cy + r * math.sin(sa)
    x2, y2 = cx + r * math.cos(ea), cy + r * math.sin(ea)
    large = 1 if (end_deg - start_deg) > 180 else 0
    if inner_r > 0:
        ix1 = cx + inner_r * math.cos(ea)
        iy1 = cy + inner_r * math.sin(ea)
        ix2 = cx + inner_r * math.cos(sa)
        iy2 = cy + inner_r * math.sin(sa)
        return (
            f"M{x1:.1f},{y1:.1f} A{r},{r} 0 {large},1 {x2:.1f},{y2:.1f} "
            f"L{ix1:.1f},{iy1:.1f} A{inner_r},{inner_r} 0 {large},0 {ix2:.1f},{iy2:.1f} Z"
        )
    return (
        f"M{cx},{cy} L{x1:.1f},{y1:.1f} "
        f"A{r},{r} 0 {large},1 {x2:.1f},{y2:.1f} Z"
    )


def svg_donut(data, colors, size=200, hole=0.55):
    total = sum(d["value"] for d in data) or 1
    cx = cy = size // 2
    r = size // 2 - 8
    inner_r = int(r * hole)
    paths, start = [], 0.0
    for item, color in zip(data, colors):
        pct = item["value"] / total
        end = start + pct * 360
        if pct > 0:
            p = _arc_path(cx, cy, r, inner_r, start, end)
            paths.append(f'<path d="{p}" fill="{color}" stroke="#fff" stroke-width="2"/>')
            if pct > 0.07:
                mid = math.radians((start + (end - start) / 2) - 90)
                mr = (r + inner_r) / 2
                lx = cx + mr * math.cos(mid)
                ly = cy + mr * math.sin(mid)
                paths.append(
                    f'<text x="{lx:.0f}" y="{ly:.0f}" text-anchor="middle" '
                    f'dominant-baseline="middle" fill="#fff" font-size="10" font-weight="700">'
                    f'{pct * 100:.0f}%</text>'
                )
        start = end
    svg = (
        f'<svg viewBox="0 0 {size} {size}" xmlns="http://www.w3.org/2000/svg" '
        f'style="max-height:175px">{"".join(paths)}</svg>'
    )
    legend = "".join(
        f'<span class="legend-item">'
        f'<span class="legend-dot" style="background:{c}"></span>'
        f'{he(d["label"])} ({d["value"]})</span>'
        for d, c in zip(data, colors)
    )
    return svg, f'<div class="chart-legend">{legend}</div>'


def svg_bar(data, colors, width=400, height=260):
    if not data:
        return ""
    n = len(data)
    max_val = max(d["value"] for d in data) or 1
    pad_l, pad_r, pad_t, pad_b = 10, 10, 20, 55
    chart_w = width - pad_l - pad_r
    chart_h = height - pad_t - pad_b
    gap = chart_w / n
    bar_w = max(int(gap * 0.72), 14)
    elems = []
    for i in range(4):
        y = pad_t + int(chart_h * i / 3)
        elems.append(
            f'<line x1="{pad_l}" y1="{y}" x2="{width - pad_r}" y2="{y}" '
            f'stroke="#e2e8f0" stroke-width="1"/>'
        )
    for i, (item, color) in enumerate(zip(data, colors)):
        x = pad_l + gap * (i + 0.5) - bar_w / 2
        h = max(int(chart_h * item["value"] / max_val), 2)
        y = pad_t + chart_h - h
        elems.append(f'<rect x="{x:.0f}" y="{y}" width="{bar_w}" height="{h}" rx="3" fill="{color}"/>')
        elems.append(
            f'<text x="{x + bar_w / 2:.0f}" y="{y - 4}" text-anchor="middle" '
            f'fill="#1e293b" font-size="10" font-weight="700">{item["value"]}</text>'
        )
        lbl = item["label"][:12]
        lx = x + bar_w / 2
        ly = pad_t + chart_h + 14
        if n > 5:
            elems.append(
                f'<text x="{lx:.0f}" y="{ly}" text-anchor="end" fill="#64748b" font-size="9" '
                f'transform="rotate(-35,{lx:.0f},{ly})">{he(lbl)}</text>'
            )
        else:
            elems.append(
                f'<text x="{lx:.0f}" y="{ly}" text-anchor="middle" '
                f'fill="#64748b" font-size="10">{he(lbl)}</text>'
            )
    return (
        f'<svg viewBox="0 0 {width} {height}" xmlns="http://www.w3.org/2000/svg" '
        f'width="100%" height="100%" preserveAspectRatio="none" style="display:block">{"".join(elems)}</svg>'
    )


def svg_line(x_labels, series_data, colors, width=400, height=200):
    if not x_labels or not series_data:
        return ""
    n = len(x_labels)
    all_vals = [v for s in series_data for v in s["values"]]
    max_val = max(all_vals) if all_vals else 1
    pad_l, pad_r, pad_t, pad_b = 35, 15, 20, 35
    chart_w = width - pad_l - pad_r
    chart_h = height - pad_t - pad_b

    def px(i): return pad_l + int(chart_w * i / max(n - 1, 1))
    def py(v): return pad_t + chart_h - int(chart_h * v / max_val)

    elems = []
    for i in range(5):
        y = pad_t + int(chart_h * i / 4)
        val = max_val * (4 - i) / 4
        elems.append(
            f'<line x1="{pad_l}" y1="{y}" x2="{width - pad_r}" y2="{y}" '
            f'stroke="#e2e8f0" stroke-width="1"/>'
        )
        elems.append(
            f'<text x="{pad_l - 4}" y="{y + 4}" text-anchor="end" '
            f'fill="#64748b" font-size="9">{val:.0f}</text>'
        )
    for i, lbl in enumerate(x_labels):
        elems.append(
            f'<text x="{px(i)}" y="{pad_t + chart_h + 14}" '
            f'text-anchor="middle" fill="#64748b" font-size="9">{he(lbl)}</text>'
        )
    for series, color in zip(series_data, colors):
        vals = series["values"]
        if len(vals) < 2:
            continue
        points = " ".join(f"{px(i)},{py(v)}" for i, v in enumerate(vals))
        elems.append(
            f'<polyline points="{points}" fill="none" stroke="{color}" '
            f'stroke-width="2.5" stroke-linejoin="round" stroke-linecap="round"/>'
        )
        for i, v in enumerate(vals):
            elems.append(
                f'<circle cx="{px(i)}" cy="{py(v)}" r="4" '
                f'fill="{color}" stroke="#fff" stroke-width="1.5"/>'
            )
            elems.append(
                f'<text x="{px(i)}" y="{py(v) - 8}" text-anchor="middle" '
                f'fill="{color}" font-size="9" font-weight="700">{v}</text>'
            )
    return (
        f'<svg viewBox="0 0 {width} {height}" xmlns="http://www.w3.org/2000/svg" '
        f'style="width:100%">{"".join(elems)}</svg>'
    )


def svg_gantt(phases, milestones, proj_start, proj_end, today_str, brand):
    try:
        dt_s = datetime.strptime(proj_start, "%Y-%m-%d")
        dt_e = datetime.strptime(proj_end, "%Y-%m-%d")
    except ValueError:
        return ""
    total_days = max((dt_e - dt_s).days, 1)
    W, LABEL_W = 1100, 160
    CHART_W = W - LABEL_W - 20
    PHASE_H, PAD_T = 38, 36
    MS_ZONE = 70 if milestones else 0
    n_phases = len(phases)
    H = PAD_T + n_phases * PHASE_H + MS_ZONE + 20

    def dx(date_str):
        try:
            d = datetime.strptime(date_str, "%Y-%m-%d")
            return LABEL_W + int(CHART_W * (d - dt_s).days / total_days)
        except ValueError:
            return LABEL_W

    elems = [f'<rect width="{W}" height="{H}" fill="#fff"/>']
    cursor = dt_s.replace(day=1)
    while cursor <= dt_e:
        x = dx(cursor.strftime("%Y-%m-%d"))
        if x >= LABEL_W:
            elems.append(
                f'<line x1="{x}" y1="0" x2="{x}" y2="{H - 10}" '
                f'stroke="#e2e8f0" stroke-width="1"/>'
            )
            elems.append(
                f'<text x="{x + 4}" y="16" fill="#94a3b8" '
                f'font-size="11" font-weight="600">{cursor.strftime("%b")}</text>'
            )
        cursor = (
            cursor.replace(year=cursor.year + 1, month=1)
            if cursor.month == 12
            else cursor.replace(month=cursor.month + 1)
        )
    try:
        tx = dx(today_str)
        if LABEL_W <= tx <= W:
            # Month label renders at y=16 (above); TODAY sits below it
            elems.append(
                f'<text x="{tx}" y="28" text-anchor="middle" '
                f'fill="#ef4444" font-size="9" font-weight="700">TODAY</text>'
            )
            # Line starts below the TODAY label
            elems.append(
                f'<line x1="{tx}" y1="32" x2="{tx}" y2="{H - 10}" '
                f'stroke="#ef4444" stroke-width="2" stroke-dasharray="4,3"/>'
            )
    except ValueError:
        pass
    phase_colors = [
        brand.primary, lighten(brand.primary, 0.45), brand.secondary,
        lighten(brand.secondary, 0.4), brand.primary, lighten(brand.primary, 0.3),
    ]
    for i, phase in enumerate(phases):
        y = PAD_T + i * PHASE_H
        phase_label = re.sub(r"^Phase\s+[IVXLCDM\d]+\s*[\u2014\-\u2013]\s*", "", phase.get("name", ""))
        elems.append(
            f'<text x="{LABEL_W - 8}" y="{y + 23}" text-anchor="end" '
            f'fill="#1e293b" font-size="11" font-weight="600">{he(phase_label)}</text>'
        )
        try:
            sx, ex = dx(phase["start"]), dx(phase["end"])
            bw = max(ex - sx, 4)
            color = phase_colors[i % len(phase_colors)]
            elems.append(
                f'<rect x="{LABEL_W}" y="{y + 9}" width="{CHART_W}" height="22" fill="#f1f5f9" rx="4"/>'
            )
            elems.append(f'<rect x="{sx}" y="{y + 9}" width="{bw}" height="22" fill="{color}" rx="4"/>')
            status = phase.get("status", "")
            if status and bw > 60:
                elems.append(
                    f'<text x="{sx + bw // 2}" y="{y + 24}" text-anchor="middle" '
                    f'fill="#fff" font-size="9" font-weight="700">{he(status)}</text>'
                )
        except (KeyError, ValueError, TypeError):
            pass
    ms_y = PAD_T + n_phases * PHASE_H + 12
    if milestones:
        elems.append(
            f'<line x1="{LABEL_W}" y1="{ms_y}" x2="{W - 10}" y2="{ms_y}" stroke="#e2e8f0" stroke-width="1"/>'
        )
        elems.append(
            f'<text x="{LABEL_W - 8}" y="{ms_y + 14}" text-anchor="end" '
            f'fill="#94a3b8" font-size="10" font-weight="700">MILESTONES</text>'
        )
    for ms in milestones:
        try:
            mx = dx(ms["date"])
            if LABEL_W <= mx <= W - 10:
                status = ms.get("status", "on track")
                ms_color = (
                    "#27ae60" if status in ("done", "on track")
                    else "#f59e0b" if status == "at risk"
                    else "#ef4444"
                )
                d_size = 10
                elems.append(
                    f'<polygon points="{mx},{ms_y + 5} {mx + d_size},{ms_y + 17} '
                    f'{mx},{ms_y + 29} {mx - d_size},{ms_y + 17}" fill="{ms_color}"/>'
                )
                label = he(ms.get("name", ms.get("short_name", "")))
                elems.append(
                    f'<text transform="translate({mx},{ms_y + 34}) rotate(-15)" '
                    f'text-anchor="end" fill="#1e293b" font-size="9" font-weight="700">{label}</text>'
                )
        except (KeyError, ValueError, TypeError):
            pass
    return (
        f'<svg viewBox="0 0 {W} {H}" xmlns="http://www.w3.org/2000/svg" '
        f'preserveAspectRatio="xMinYMin meet">{"".join(elems)}</svg>'
    )


# ── SECTION BUILDERS ──────────────────────────────────────────────────────────

def _card(title, body, badge=None, subtitle=None):
    badge_html = (
        f'<span class="card-badge">{he(badge)}</span>' if badge else ""
    )
    subtitle_html = (
        f'<div class="card-subtitle">{he(subtitle)}</div>' if subtitle else ""
    )
    return (
        f'<div class="card">'
        f'<div class="card-header"><h2>{he(title)}{badge_html}</h2>{subtitle_html}</div>'
        f'<div class="card-body">{body}</div>'
        f'</div>'
    )


def build_header(data, brand, overall_health=None):
    logo_html = f'<img src="{brand.logo_b64}" alt="logo">' if brand.logo_b64 else ""
    health_html = ""
    if overall_health:
        css_cls, dot_color, label = health_meta(overall_health)
        health_html = (
            f'<span class="health-badge {css_cls}">'
            f'<span class="hb-dot" style="background:{dot_color}"></span>'
            f'{label}</span>'
        )
    return (
        f'<div class="rpt-header">'
        f'<div>'
        f'<div class="title">{he(data.get("title", "Weekly Status Report"))}</div>'
        f'<div class="sub">{he(data.get("subtitle", ""))}</div>'
        f'</div>'
        f'<div class="rpt-header-right">'
        f'{health_html}'
        f'{logo_html}'
        f'</div>'
        f'</div>'
    )


def build_hero_strip(data, brand):
    """Days to Go-Live hero strip. Only rendered when days_to_golive is present."""
    days = data.get("days_to_golive")
    if days is None:
        return ""

    # Derive color from proximity
    try:
        d = int(days)
        bar_color = brand.primary if d > 60 else ("#f59e0b" if d > 21 else "#ef4444")
    except (TypeError, ValueError):
        bar_color = brand.primary

    target_date = data.get("golive_date", "")
    target_html = f'<div class="hero-target">Target: {he(fmt_date(target_date, "%B %-d, %Y"))}</div>' if target_date else ""

    # Context rows from cards/narrative
    phase = data.get("current_phase", "")
    context_rows = []
    if phase:
        context_rows.append(
            f'<div class="hero-context-row">'
            f'<span class="hc-label">Current Phase</span>'
            f'<span class="hc-val">{he(phase)}</span>'
            f'</div>'
        )

    next_ms = data.get("next_milestone", "")
    next_ms_date = data.get("next_milestone_date", "")
    if next_ms:
        ms_val = he(next_ms)
        if next_ms_date:
            ms_val += f' — {he(fmt_date(next_ms_date))}'
        context_rows.append(
            f'<div class="hero-context-row">'
            f'<span class="hc-label">Next Milestone</span>'
            f'<span class="hc-val">{ms_val}</span>'
            f'</div>'
        )

    # KPI snapshot row from cards
    overdue = next((c for c in data.get("cards", []) if c.get("label", "").upper() == "OVERDUE"), None)
    blocked = next((c for c in data.get("cards", []) if c.get("label", "").upper() == "BLOCKED"), None)
    if overdue or blocked:
        parts = []
        if overdue:
            v = str(overdue.get("value", "0"))
            color = "#ef4444" if v != "0" else "#27ae60"
            parts.append(f'<span style="color:{color};font-weight:700">{he(v)}</span> overdue')
        if blocked:
            v = str(blocked.get("value", "0"))
            color = "#ef4444" if v != "0" else "#27ae60"
            parts.append(f'<span style="color:{color};font-weight:700">{he(v)}</span> blocked')
        context_rows.append(
            f'<div class="hero-context-row">'
            f'<span class="hc-label">Attention</span>'
            f'<span class="hc-val">{" · ".join(parts)}</span>'
            f'</div>'
        )

    context_html = "".join(context_rows) if context_rows else ""

    return (
        f'<div class="hero-strip" style="border-top:4px solid {bar_color}">'
        f'<div class="hero-countdown">'
        f'<div class="hero-number" style="color:{bar_color}">{he(str(days))}</div>'
        f'<div class="hero-unit">Days to Go-Live</div>'
        f'{target_html}'
        f'</div>'
        f'<div class="hero-divider"></div>'
        f'<div class="hero-context">{context_html}</div>'
        f'</div>'
    )


def build_dashboard(data, brand):
    # KPI cards — color resolution (priority order):
    #   1. Explicit "status" field on the card in content JSON ("red"/"amber"/"green")
    #   2. Label-based default from CARD_COLORS
    #   3. No class (neutral — gray border, primary brand color value)
    STATUS_CLASS = {"red": "kpi-danger", "amber": "kpi-warn", "green": "kpi-good"}
    CARD_COLORS = {
        "OVERDUE":          "kpi-danger",
        "BACKLOG":          "kpi-gray",
        "OPEN ITEMS":       "kpi-gray",
        "BLOCKED":          "kpi-danger",
        "ACTIVE DEFECTS":   "kpi-warn",
        "DECISIONS NEEDED": "kpi-warn",
        "RAIDD ITEMS":      "kpi-orange",
        "RISKS & ISSUES":   "kpi-orange",
        "IN PROGRESS":      "kpi-blue",
        "COMPLETED":        "kpi-good",
        "NOT STARTED":      "kpi-navy",
        "DAYS TO KICKOFF":  "kpi-blue",
        "HOURS REMAINING":  "kpi-good",
    }
    cards_html = ""
    for c in data.get("cards", [])[:6]:
        label_upper = c.get("label", "").upper()
        card_status = c.get("status", "").lower()
        if card_status in STATUS_CLASS:
            extra_cls = " " + STATUS_CLASS[card_status]
        elif label_upper in CARD_COLORS:
            extra_cls = " " + CARD_COLORS[label_upper]
        else:
            extra_cls = ""

        inner = (
            f'<div class="val">{he(str(c.get("value", "0")))}</div>'
            f'<div class="sub">{he(c.get("subtitle", ""))}</div>'
        )
        cards_html += (
            f'<div class="kpi{extra_cls}">'
            f'<div class="lbl">{he(c.get("label", ""))}</div>'
            f'{inner}</div>'
        )

    # Narrative
    narrative = data.get("narrative", "")
    if isinstance(narrative, list):
        bullets = [he(str(b).strip()) for b in narrative if str(b).strip()]
    else:
        bullets = [he(b.strip()) for b in narrative.split("\n") if b.strip()]
    narr_html = "".join(f"<p>• {b}</p>" for b in bullets)

    # Budget rows — used / remaining columns
    budget_hdr = (
        f'<div class="b-hdr">'
        f'<span>Project</span><span>Used</span><span>Remaining</span>'
        f'</div>'
    )
    budgets_html = ""
    for b in data.get("budgets", []):
        pct = b.get("percent", 0)
        rem = max(100 - pct, 0)
        color = "#ef4444" if pct > 100 else "#f59e0b" if pct >= 80 else brand.secondary
        budgets_html += (
            f'<div class="b-row">'
            f'<div class="b-name">'
            f'<span>{he(b.get("name", ""))}</span>'
            f'<span class="b-pct" style="color:{color}">{pct}%</span>'
            f'<span class="b-pct-rem">{rem}%</span>'
            f'</div>'
            f'<div class="track"><div class="fill" style="width:{min(pct, 100)}%;background:{color}"></div></div>'
            f'<div class="b-meta">~{b.get("consumed", 0):.0f}h of {b.get("budget", 0):.0f}h</div>'
            f'</div>'
        )
    month_pace = data.get("month_pace", {})
    month_pace_html = ""
    if month_pace:
        bpct = month_pace.get("budget_consumed_pct", 0)
        mpct = month_pace.get("month_elapsed_pct", 0)
        brem = 100 - bpct
        mrem = 100 - mpct
        delta = brem - mrem  # positive = more budget left than month = under pace
        if abs(delta) <= 5:
            pace_label = "On Pace"
            pace_color = "#22c55e"
        elif delta > 5:
            pace_label = "Under Pace — Utilization Risk"
            pace_color = "#f59e0b"
        else:
            pace_label = "Ahead of Pace — Overage Risk"
            pace_color = "#f59e0b"
        month_pace_html = (
            f'<hr class="b-divider">'
            f'<div class="pace-wrap">'
            f'<div class="pace-row">'
            f'<span class="pace-lbl">Budget Remaining</span>'
            f'<div class="track"><div class="fill" style="width:{min(brem,100):.1f}%;background:{brand.secondary}"></div></div>'
            f'<span class="pace-pct">{brem:.0f}%</span>'
            f'</div>'
            f'<div class="pace-row">'
            f'<span class="pace-lbl">Month Remaining</span>'
            f'<div class="track"><div class="fill" style="width:{min(mrem,100):.1f}%;background:#94a3b8"></div></div>'
            f'<span class="pace-pct">{mrem:.0f}%</span>'
            f'</div>'
            f'<div class="pace-indicator" style="color:{pace_color}">'
            f'&#9679;&nbsp;{pace_label}'
            f'</div>'
            f'</div>'
        )

    # Overdue items detail strip
    overdue_items = data.get("overdue_items", [])
    overdue_html = ""
    if overdue_items:
        rows = ""
        for item in overdue_items:
            days = item.get("days_overdue", 0)
            days_str = f'{days}d overdue' if days else "overdue"
            owner = item.get("owner", "")
            rows += (
                f'<div class="od-item">'
                f'<span class="od-name">{he(item.get("name", ""))}</span>'
                f'<span class="od-meta">{he(owner)}</span>'
                f'<span class="od-days">{days_str}</span>'
                f'</div>'
            )
        overdue_html = f'<div class="overdue-list"><div class="od-hdr">Overdue items</div>{rows}</div>'

    return (
        f'<div class="kpi-grid">{cards_html}</div>'
        f'{overdue_html}'
        f'<div class="dash-grid" style="align-items:stretch">'
        f'<div class="narr-col">'
        f'<div class="dash-label">Weekly narrative</div>'
        f'<div class="narrative">{narr_html}</div>'
        f'</div>'
        f'<div>'
        f'<div class="dash-label">Budget snapshot</div>'
        f'<div class="budget-box">'
        f'{budget_hdr}{budgets_html}{month_pace_html}</div>'
        f'</div>'
        f'</div>'
    )


def build_client_actions(data, brand):
    """What we need from you — delegated tasks requiring client action."""
    items = data.get("items", [])
    if not items:
        return '<p class="empty-state">No open actions required from the client this week.</p>'

    def _action_sort_key(item):
        due = item.get("due", "")
        try:
            return datetime.strptime(due, "%Y-%m-%d")
        except (ValueError, TypeError):
            return datetime(2099, 1, 1)

    items = sorted(items, key=_action_sort_key)

    html = ""
    for item in items:
        status = (item.get("status") or "pending").lower()
        due_str = item.get("due", "")
        is_overdue = False
        if due_str:
            d = days_until(due_str)
            if d is not None and d < 0:
                is_overdue = True

        item_cls = "action-item"
        if status == "done":
            item_cls += " done"
        elif is_overdue or status == "overdue":
            item_cls += " overdue"
        elif status == "open":
            item_cls += " open"

        status_cls = {"done": "status-done", "overdue": "status-overdue", "open": "status-open", "due-soon": "status-pending"}.get(status, "status-pending")
        status_label = {"done": "Complete", "overdue": "Overdue", "pending": "Pending", "open": "Open", "due-soon": "Due Soon"}.get(status, status.capitalize())

        due_html = ""
        if due_str:
            due_cls = " overdue" if is_overdue else ""
            due_html = f'<span class="action-due{due_cls}">Due {he(fmt_date(due_str))}</span>'

        owner = item.get("owner", "")
        owner_html = f'<span class="action-owner">{he(owner)}</span>' if owner else ""

        url = item.get("url", "")
        link_html = (
            f'<a href="{he(url)}" class="action-link" target="_blank">View ↗</a>'
            if url else ""
        )

        html += (
            f'<div class="{item_cls}">'
            f'<div class="action-body">'
            f'<div class="action-text">{he(item.get("action", ""))}</div>'
            f'<div class="action-meta">'
            f'{owner_html}{due_html}'
            f'<span class="action-status {status_cls}">{he(status_label)}</span>'
            f'</div></div>'
            f'{link_html}'
            f'</div>'
        )
    return html


def build_decisions(data, brand):
    """Decisions made and decisions needed this week."""
    made = data.get("made", [])
    needed = data.get("needed", [])

    def render_made(items):
        if not items:
            return '<p class="empty-state">No decisions recorded this week.</p>'
        html = ""
        for item in items:
            url = item.get("url", "")
            link_html = (
                f'<a href="{he(url)}" class="decision-link" target="_blank">View ↗</a>'
                if url else ""
            )
            date_str = item.get("date", "")
            date_html = f' · {he(fmt_date(date_str))}' if date_str else ""
            html += (
                f'<div class="decision-item">'
                f'<div class="decision-desc">{he(item.get("text", item.get("desc", "")))}</div>'
                f'<div class="decision-meta">Confirmed{date_html}</div>'
                f'{link_html}'
                f'</div>'
            )
        return html

    def render_needed(items):
        if not items:
            return '<p class="empty-state">No decisions pending.</p>'
        html = ""
        for item in items:
            owner = item.get("owner", "")
            due = item.get("due", "")
            meta_parts = []
            if owner:
                meta_parts.append(f'Owner: {he(owner)}')
            if due:
                meta_parts.append(f'Needed by {he(fmt_date(due))}')
            url = item.get("url", "")
            link_html = (
                f'<a href="{he(url)}" class="decision-link" target="_blank">View ↗</a>'
                if url else ""
            )
            html += (
                f'<div class="decision-item">'
                f'<div class="decision-desc">{he(item.get("text", item.get("desc", "")))}</div>'
                f'<div class="decision-meta">{" · ".join(meta_parts)}</div>'
                f'{link_html}'
                f'</div>'
            )
        return html

    return (
        f'<div class="decisions-grid">'
        f'<div class="decisions-col made">'
        f'<h3>✓ Decisions Made</h3>'
        f'{render_made(made)}'
        f'</div>'
        f'<div class="decisions-col needed">'
        f'<h3>⚑ Decisions Needed</h3>'
        f'{render_needed(needed)}'
        f'</div>'
        f'</div>'
    )


def build_coming_up(data, brand):
    """Upcoming milestones, meetings, and deadlines (next 30 days)."""
    items = data.get("items", [])
    if not items:
        return '<p class="empty-state">No upcoming events in the next 30 days.</p>'

    # Sort by date
    def sort_key(item):
        try:
            return datetime.strptime(item.get("date", "2099-01-01"), "%Y-%m-%d")
        except ValueError:
            return datetime(2099, 1, 1)

    sorted_items = sorted(items, key=sort_key)
    html = '<div class="coming-up-list">'

    for item in sorted_items:
        date_str = item.get("date", "")
        label = item.get("label", "")
        event_type = (item.get("type") or "milestone").lower()

        d = days_until(date_str)
        urgency = ""
        if d is not None:
            if d == 0:
                urgency = ' <span style="color:var(--red);font-size:11px;font-weight:700">Today</span>'
            elif d == 1:
                urgency = ' <span style="color:var(--amber);font-size:11px;font-weight:700">Tomorrow</span>'
            elif d <= 7:
                urgency = f' <span style="color:var(--amber);font-size:11px">In {d} days</span>'

        dot_cls = "cu-dot " + ("milestone" if event_type == "milestone" else "")
        dot_color = {
            "milestone": "#27ae60",
            "meeting": "#0369a1",
            "deadline": "#ef4444",
            "review": "#6d28d9",
        }.get(event_type, brand.secondary)

        badge_cls = f"cu-badge {event_type}"
        badge_label = event_type.capitalize()

        html += (
            f'<div class="coming-up-item">'
            f'<div class="cu-date">{he(fmt_date(date_str))}</div>'
            f'<div class="{dot_cls}" style="background:{dot_color}"></div>'
            f'<div class="cu-label">{he(label)}{urgency}</div>'
            f'<span class="{badge_cls}">{he(badge_label)}</span>'
            f'</div>'
        )

    return html + '</div>'


def build_gantt_section(data, brand):
    today = data.get("today", datetime.now().strftime("%Y-%m-%d"))
    svg = svg_gantt(
        data.get("phases", []),
        data.get("milestones", []),
        data.get("project_start", "2026-01-01"),
        data.get("project_end", "2026-12-31"),
        today,
        brand,
    )
    return f'<div class="gantt-wrap">{svg}</div>'


def build_kpi_charts_section(data, brand):
    panels = data.get("panels", [])[:4]
    n = len(panels)
    if n == 0:
        return ""
    panels_html = ""
    for panel in panels:
        ct = panel.get("chart_type", "donut")
        title = he(panel.get("title", ""))
        if ct in ("donut", "pie"):
            d = panel.get("data", [])
            colors = brand.palette(len(d))
            svg_str, legend = svg_donut(d, colors, hole=0.0 if ct == "pie" else 0.55)
            panels_html += (
                f'<div class="chart-panel"><h3>{title}</h3>'
                f'<div style="text-align:center">{svg_str}</div>{legend}</div>'
            )
        elif ct == "bar":
            d = panel.get("data", [])
            panels_html += (
                f'<div class="chart-panel"><h3>{title}</h3>'
                f'<div class="bar-chart-wrap">{svg_bar(d, [brand.primary] * len(d))}</div></div>'
            )
        elif ct == "line":
            xl = panel.get("x_labels", [])
            series = panel.get("series", [])
            colors = brand.palette(len(series))
            leg = ""
            if len(series) > 1:
                items = "".join(
                    f'<span class="legend-item">'
                    f'<span class="legend-dot" style="background:{c}"></span>'
                    f'{he(s["name"])}</span>'
                    for s, c in zip(series, colors)
                )
                leg = f'<div class="chart-legend">{items}</div>'
            panels_html += (
                f'<div class="chart-panel"><h3>{title}</h3>'
                f'{svg_line(xl, series, colors)}{leg}</div>'
            )
    return f'<div class="chart-grid n{n}">{panels_html}</div>'


def build_requirements_section(data, brand):
    s = data.get("summary", {})
    req_cards = (
        f'<div class="req-cards">'
        f'<div class="rc"><div class="rl">Total</div>'
        f'<div class="rv" style="color:var(--p)">{s.get("total", 0)}</div></div>'
        f'<div class="rc"><div class="rl">To Do</div>'
        f'<div class="rv" style="color:var(--mut)">{s.get("todo", 0)}</div></div>'
        f'<div class="rc"><div class="rl">In Progress</div>'
        f'<div class="rv" style="color:var(--s)">{s.get("in_progress", 0)}</div></div>'
        f'<div class="rc"><div class="rl">Complete</div>'
        f'<div class="rv" style="color:#27ae60">{s.get("complete", 0)}</div></div>'
        f'<div class="rc"><div class="rl">User Stories</div>'
        f'<div class="rv" style="color:var(--p)">{he(str(s.get("user_stories", "0")))}</div></div>'
        f'</div>'
    )
    rows = ""
    for req in data.get("requirements", [])[:10]:
        name = he(req.get("name", "")[:45])
        done = req.get("done", 0)
        total = req.get("total", 0)
        pct = (done / total * 100) if total > 0 else 0
        bar_color = "#27ae60" if pct == 100 else brand.primary
        url = req.get("url", "")
        name_html = f'<a href="{he(url)}" target="_blank">{name}</a>' if url else name
        rows += (
            f'<div class="req-item">'
            f'<div class="req-item-hdr">'
            f'<span>{name_html}</span>'
            f'<span class="req-item-cnt">{done}/{total}</span>'
            f'</div>'
            f'<div class="pbar">'
            f'<div class="pbar-fill" style="width:{min(pct, 100):.0f}%;background:{bar_color}"></div>'
            f'</div></div>'
        )
    return req_cards + f'<div class="req-list">{rows}</div>'


def build_raidd_section(data, brand):
    # Type badge colors — light bg + matching text, matching ClickUp RAIDD palette
    type_colors = {
        "Risk":       ("#ffeaea", "#c0392b"),
        "Issue":      ("#fff0e0", "#d35400"),
        "Assumption": ("#e8f0fe", "#1a56db"),
        "Decision":   ("#f3e8ff", "#6d28d9"),
        "Dependency": ("#e6fff8", "#0d7a5f"),
    }
    # Status pill colors — matching ClickUp status colors
    status_colors = {
        "escalating":  ("#fde8e8", "#c0392b"),
        "mitigating":  ("#fef3e0", "#c87000"),
        "monitoring":  ("#fefce8", "#927900"),
        "analyzing":   ("#e8f0fe", "#1a56db"),
        "captured":    ("#e8f8f0", "#1e8449"),
        "resolved":    ("#f1f5f9", "#64748b"),
    }
    type_order = {"Risk": 0, "Issue": 1}
    sorted_items = sorted(
        data.get("items", []),
        key=lambda x: (
            type_order.get(x.get("type", "Issue"), 99),
            1 if x.get("status", "").lower() == "new" else 0
        )
    )
    html = ""
    for item in sorted_items:
        itype = item.get("type", "Risk")
        if itype not in ("Risk", "Issue"):
            continue
        status = item.get("status", "captured")
        badge_bg, badge_fg = type_colors.get(itype, ("#f1f5f9", "#475569"))
        pill_bg, pill_fg = status_colors.get(status.lower(), ("#f1f5f9", "#475569"))
        url = item.get("url", "")
        link_html = (
            f'<a href="{he(url)}" class="ri-link" target="_blank">View in ClickUp ↗</a>'
            if url else
            '<span class="ri-link" style="color:var(--trk)">No link</span>'
        )
        html += (
            f'<div class="raidd-item">'
            f'<div class="ri-dot" style="background:{pill_fg}"></div>'
            f'<div class="ri-badge" style="background:{badge_bg};color:{badge_fg}">'
            f'{he(itype)}</div>'
            f'<div class="ri-body">'
            f'<div class="ri-desc">{he(item.get("desc", ""))}</div>'
            f'</div>'
            f'<div class="ri-right">'
            f'<span class="ri-status-pill" style="background:{pill_bg};color:{pill_fg}">'
            f'{he(status.capitalize())}</span>'
            f'{link_html}'
            f'</div>'
            f'</div>'
        )
    return html or '<p class="empty-state">No open RAIDD items.</p>'


def build_activity_section(data, brand):
    people = data.get("people", [])
    if not people:
        return '<p class="empty-state">No completed tasks this week.</p>'
    # derive a muted tint from the secondary color for tag backgrounds
    sec = brand.secondary.lstrip("#")
    r, g, b = int(sec[0:2], 16), int(sec[2:4], 16), int(sec[4:6], 16)
    tag_bg = f"rgba({r},{g},{b},0.12)"
    tag_color = brand.secondary
    html = ""
    for person in people[:8]:
        count = person.get("task_count", 0)
        tasks = person.get("tasks", [])
        tasks_html = ""
        if tasks:
            items = ""
            for t in tasks[:12]:
                tname = he(t.get("name", ""))
                turl = t.get("url", "")
                items += (
                    f'<li><a href="{he(turl)}" target="_blank">{tname}</a></li>'
                    if turl else f'<li>{tname}</li>'
                )
            tasks_html = f'<ul class="act-tasks">{items}</ul>'
        workstreams = person.get("workstreams", [])
        tags_html = ""
        if workstreams:
            pills = "".join(
                f'<span class="act-ws-tag" style="background:{tag_bg};color:{tag_color}">{he(ws)}</span>'
                for ws in workstreams
            )
            tags_html = f'<div class="act-ws-tags">{pills}</div>'
        html += (
            f'<div class="act-person">'
            f'<div>'
            f'<div class="act-name">{he(person.get("name", ""))}</div>'
            f'<span class="act-badge">{count} task{"s" if count != 1 else ""}</span>'
            f'</div>'
            f'<div>'
            f'<div class="act-summary">{he(person.get("summary", ""))}</div>'
            f'{tags_html}'
            f'{tasks_html}'
            f'</div></div>'
        )
    return html


def build_workstream_section(data, brand):
    html = ""
    for ws in data.get("workstreams", [])[:12]:
        status = ws.get("status", "on track")
        done = ws.get("done", 0)
        total = ws.get("total", 0)
        pct = (done / total * 100) if total > 0 else 0
        bar_color = "#27ae60" if pct == 100 else brand.primary
        label = he(ws.get("label", f"{done}/{total}"))
        html += (
            f'<div class="ws-item">'
            f'<div class="ws-dot" style="background:{rag(status)}"></div>'
            f'<div>'
            f'<div class="ws-name">{he(ws.get("name", ""))}</div>'
            f'<div class="pbar" style="max-width:320px">'
            f'<div class="pbar-fill" style="width:{min(pct, 100):.0f}%;background:{bar_color}"></div>'
            f'</div></div>'
            f'<div style="font-size:11px;color:var(--mut);text-align:right">{label}</div>'
            f'</div>'
        )
    return html


def build_resources_section(data, brand):
    html = '<div class="res-grid">'
    for link in data.get("links", [])[:12]:
        url = link.get("url", "")
        label = he(link.get("label", ""))
        desc = he(link.get("description", ""))
        label_html = (
            f'<a href="{he(url)}" target="_blank">{label}</a>' if url else label
        )
        html += (
            f'<div class="res-item">'
            f'<div class="res-lbl">{label_html}</div>'
            f'<div class="res-desc">{desc}</div>'
            f'</div>'
        )
    return html + "</div>"


def build_closing(data, brand):
    logo_html = (
        f'<div class="footer-logo"><img src="{brand.logo_b64}" alt="logo"></div>'
        if brand.logo_b64 else ""
    )
    print_btn = (
        '<button class="print-btn" onclick="window.print()">'
        '<svg width="15" height="15" viewBox="0 0 24 24" fill="none" stroke="currentColor" '
        'stroke-width="2.2" stroke-linecap="round" stroke-linejoin="round">'
        '<polyline points="6 9 6 2 18 2 18 9"/>'
        '<path d="M6 18H4a2 2 0 0 1-2-2v-5a2 2 0 0 1 2-2h16a2 2 0 0 1 2 2v5a2 2 0 0 1-2 2h-2"/>'
        '<rect x="6" y="14" width="12" height="8"/>'
        '</svg>'
        'Print / Save PDF'
        '</button>'
    )
    return (
        f'<div class="rpt-footer">'
        f'<div>'
        f'<div class="footer-name">{he(data.get("name", ""))}</div>'
        f'<div class="footer-role">{he(data.get("role", "Engagement Manager"))}</div>'
        f'<div class="footer-email">{he(data.get("email", ""))}</div>'
        f'</div>'
        f'<div class="footer-right">{logo_html}{print_btn}</div>'
        f'</div>'
    )


# ── ASSEMBLER ─────────────────────────────────────────────────────────────────

SECTION_TITLES = {
    "gantt":               "Timeline and milestones",
    "kpi_charts":          "Key metrics",
    "requirements":        "Requirements and delivery",
    "workstream_progress": "Workstream progress",
    "raidd":               "Risk Register",
    "activity":            "This week's activity",
    "resources":           "Key resources",
    "client_actions":      "Actions required from client",
    "decisions":           "Decisions",
    "coming_up":           "Coming up",
}


def build_html(content):
    brand = Brand(content)
    slides = content.get("slides", [])

    # Extract overall_health from title slide (used in header)
    overall_health = None
    dashboard_slide = None
    for s in slides:
        if s.get("type") == "title" and s.get("overall_health"):
            overall_health = s["overall_health"]
        if s.get("type") == "dashboard":
            dashboard_slide = s
            if not overall_health and s.get("overall_health"):
                overall_health = s["overall_health"]

    title = slides[0].get("title", "Weekly Status Report") if slides else "Weekly Status Report"

    parts = [
        "<!DOCTYPE html>",
        '<html lang="en">',
        "<head>",
        '<meta charset="UTF-8">',
        '<meta name="viewport" content="width=device-width,initial-scale=1">',
        f"<title>{he(title)}</title>",
        f"<style>{build_css(brand)}</style>",
        "</head>",
        '<body><div class="page">',
    ]

    for slide in slides:
        t = slide.get("type", "")

        if t == "title":
            parts.append(build_header(slide, brand, overall_health))

        elif t == "dashboard":
            hero = build_hero_strip(slide, brand)
            body = build_dashboard(slide, brand)
            parts.append(hero)
            parts.append(f'<div class="card"><div class="card-body">{body}</div></div>')

        elif t == "client_actions":
            count = len([i for i in slide.get("items", []) if i.get("status", "pending") != "done"])
            badge = str(count) if count else None
            parts.append(_card(slide.get("title", SECTION_TITLES["client_actions"]), build_client_actions(slide, brand), badge))

        elif t == "decisions":
            needed = len(slide.get("needed", []))
            badge = f'{needed} needed' if needed else None
            parts.append(_card(SECTION_TITLES["decisions"], build_decisions(slide, brand), badge))

        elif t == "coming_up":
            parts.append(_card(SECTION_TITLES["coming_up"], build_coming_up(slide, brand)))

        elif t == "gantt":
            parts.append(_card(slide.get("title", SECTION_TITLES["gantt"]), build_gantt_section(slide, brand)))

        elif t == "kpi_charts":
            body = build_kpi_charts_section(slide, brand)
            if body:
                parts.append(_card(slide.get("title", SECTION_TITLES["kpi_charts"]), body))

        elif t == "requirements":
            parts.append(_card(SECTION_TITLES["requirements"], build_requirements_section(slide, brand)))

        elif t == "workstream_progress":
            title_str = slide.get("title", SECTION_TITLES["workstream_progress"])
            parts.append(_card(title_str, build_workstream_section(slide, brand)))

        elif t == "raidd":
            parts.append(_card(SECTION_TITLES["raidd"], build_raidd_section(slide, brand)))

        elif t == "activity":
            parts.append(_card(SECTION_TITLES["activity"], build_activity_section(slide, brand)))

        elif t == "resources":
            parts.append(_card(SECTION_TITLES["resources"], build_resources_section(slide, brand)))

        elif t in ("section_primary", "section_blue", "section_secondary", "section_gold"):
            pass  # Section dividers intentionally omitted

        elif t == "closing":
            parts.append(build_closing(slide, brand))

        else:
            print(f"WARNING: Unknown slide type '{t}', skipping", file=sys.stderr)

    parts.append("</div></body></html>")
    return "\n".join(parts)


# ── MAIN ──────────────────────────────────────────────────────────────────────

def main():
    if len(sys.argv) != 3:
        print("Usage: build_weekly_status_html.py <content.json> <output.html>", file=sys.stderr)
        sys.exit(1)

    content_path, output_path = sys.argv[1], sys.argv[2]

    if not os.path.exists(content_path):
        print(f"ERROR: Content file not found: {content_path}", file=sys.stderr)
        sys.exit(1)

    try:
        with open(content_path) as f:
            content = json.load(f)
    except json.JSONDecodeError as e:
        print(f"ERROR: Invalid JSON in {content_path}: {e}", file=sys.stderr)
        sys.exit(1)

    if "slides" not in content:
        print("ERROR: Content JSON must have a 'slides' array", file=sys.stderr)
        sys.exit(1)

    html = build_html(content)

    out_dir = os.path.dirname(output_path)
    if out_dir and not os.path.exists(out_dir):
        os.makedirs(out_dir, exist_ok=True)

    with open(output_path, "w", encoding="utf-8") as f:
        f.write(html)

    try:
        subprocess.run(["xattr", "-d", "com.apple.quarantine", output_path],
                       capture_output=True)
    except FileNotFoundError:
        pass

    size = os.path.getsize(output_path)
    print(f"✓ {output_path}  ({size:,} bytes)")


if __name__ == "__main__":
    main()
