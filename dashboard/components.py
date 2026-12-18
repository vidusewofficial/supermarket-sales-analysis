"""Reusable UI pieces for the dashboard: styling, KPI cards, lists, insights.

Custom HTML is used only where Streamlit has no native element with the
requested look (gradient KPI cards, ranked bar list, insight strip).
All text from the data is HTML-escaped before it is inserted.
"""

import base64
from html import escape

import streamlit as st

# Small inline SVG icons (stroke style), keyed by name.
_ICON_PATHS = {
    "dollar": '<line x1="12" x2="12" y1="2" y2="22"/><path d="M17 5H9.5a3.5 3.5 0 0 0 0 7h5a3.5 3.5 0 0 1 0 7H6"/>',
    "cart": '<circle cx="8" cy="21" r="1"/><circle cx="19" cy="21" r="1"/><path d="M2.05 2.05h2l2.66 12.42a2 2 0 0 0 2 1.58h9.78a2 2 0 0 0 1.95-1.57l1.65-7.43H5.12"/>',
    "box": '<path d="M21 8a2 2 0 0 0-1-1.73l-7-4a2 2 0 0 0-2 0l-7 4A2 2 0 0 0 3 8v8a2 2 0 0 0 1 1.73l7 4a2 2 0 0 0 2 0l7-4A2 2 0 0 0 21 16Z"/><path d="m3.3 7 8.7 5 8.7-5"/><path d="M12 22V12"/>',
    "star": '<polygon points="12 2 15.09 8.26 22 9.27 17 14.14 18.18 21.02 12 17.77 5.82 21.02 7 14.14 2 9.27 8.91 8.26 12 2"/>',
    "trend": '<polyline points="22 7 13.5 15.5 8.5 10.5 2 17"/><polyline points="16 7 22 7 22 13"/>',
    "store": '<path d="m2 7 4.41-4.41A2 2 0 0 1 7.83 2h8.34a2 2 0 0 1 1.42.59L22 7"/><path d="M4 12v8a2 2 0 0 0 2 2h12a2 2 0 0 0 2-2v-8"/><path d="M2 7h20v3a2 2 0 0 1-2 2 2.7 2.7 0 0 1-1.59-.63.7.7 0 0 0-.82 0A2.7 2.7 0 0 1 16 12a2.7 2.7 0 0 1-1.59-.63.7.7 0 0 0-.82 0A2.7 2.7 0 0 1 12 12a2.7 2.7 0 0 1-1.59-.63.7.7 0 0 0-.82 0A2.7 2.7 0 0 1 8 12a2.7 2.7 0 0 1-1.59-.63.7.7 0 0 0-.82 0A2.7 2.7 0 0 1 4 12a2 2 0 0 1-2-2V7"/>',
    "tag": '<path d="M12.586 2.586A2 2 0 0 0 11.172 2H4a2 2 0 0 0-2 2v7.172a2 2 0 0 0 .586 1.414l8.704 8.704a2.426 2.426 0 0 0 3.42 0l6.58-6.58a2.426 2.426 0 0 0 0-3.42z"/><circle cx="7.5" cy="7.5" r="1"/>',
    "users": '<path d="M16 21v-2a4 4 0 0 0-4-4H6a4 4 0 0 0-4 4v2"/><circle cx="9" cy="7" r="4"/><path d="M22 21v-2a4 4 0 0 0-3-3.87"/><path d="M16 3.13a4 4 0 0 1 0 7.75"/>',
    "calendar": '<rect width="18" height="18" x="3" y="4" rx="2"/><line x1="16" x2="16" y1="2" y2="6"/><line x1="8" x2="8" y1="2" y2="6"/><line x1="3" x2="21" y1="10" y2="10"/>',
    "chart": '<path d="M3 3v18h18"/><rect x="7" y="12" width="3" height="6" rx="1"/><rect x="12" y="8" width="3" height="10" rx="1"/><rect x="17" y="5" width="3" height="13" rx="1"/>',
}


def _svg_img(svg: str, width: int, height: int, css_class: str = "") -> str:
    """Embed an SVG as an <img> data URI (st.html removes inline <svg> tags)."""
    data = base64.b64encode(svg.encode("utf-8")).decode("ascii")
    return (f'<img class="{css_class}" src="data:image/svg+xml;base64,{data}" '
            f'width="{width}" height="{height}" alt="" aria-hidden="true">')


def icon(name: str, size: int = 24, color: str = "#ffffff") -> str:
    svg = (f'<svg xmlns="http://www.w3.org/2000/svg" width="{size}" height="{size}" '
           f'viewBox="0 0 24 24" fill="none" stroke="{color}" stroke-width="2" '
           f'stroke-linecap="round" stroke-linejoin="round">{_ICON_PATHS[name]}</svg>')
    return _svg_img(svg, size, size)


# ------------------------------------------------------------------- Formats
def fmt_money(value: float, decimals: int = 0) -> str:
    return f"${value:,.{decimals}f}"


def fmt_delta(pct) -> str:
    """'▲ +12.5%' / '▼ −3.1%' – arrow and sign, so colour is not the only cue."""
    if pct is None:
        return ""
    arrow = "▲" if pct >= 0 else "▼"
    return f"{arrow} {pct:+.1f}%"


# --------------------------------------------------------------------- Styles
CSS = """
<style>
/* Glass cards: every st.container(key="card_...") */
[class*="st-key-card_"] {
    background: linear-gradient(150deg, rgba(34, 44, 98, 0.55), rgba(17, 24, 58, 0.55));
    border: 1px solid rgba(129, 140, 248, 0.18) !important;
    border-radius: 18px !important;
    box-shadow: 0 8px 28px rgba(0, 0, 0, 0.28), inset 0 1px 0 rgba(255, 255, 255, 0.04);
    backdrop-filter: blur(10px);
    padding: 1rem 1.1rem 0.6rem 1.1rem !important;
}

/* Page title */
.app-title { display: flex; align-items: center; gap: 14px; }
.app-title .title-icon { color: #338ced; }
.app-title h1 { font-size: clamp(1.3rem, 1.65vw, 2rem); font-weight: 800; margin: 0; padding: 0; line-height: 1.15; color: #f3f4fb; }
.app-title h1 span { background: linear-gradient(90deg, #8b5cf6, #c084fc); -webkit-background-clip: text;
                     background-clip: text; color: transparent; }
.app-subtitle { color: #a6aed3; font-size: 1.02rem; margin: 2px 0 0 52px; }

/* KPI cards */
.kpi-grid { display: grid; grid-template-columns: repeat(auto-fit, minmax(230px, 1fr)); gap: 16px; }
.kpi { position: relative; overflow: hidden; border-radius: 18px; padding: 18px 18px 16px 18px; color: #fff;
       min-height: 150px; padding-bottom: 48px; display: flex; gap: 14px; border: 1px solid rgba(255,255,255,0.14);
       box-shadow: 0 10px 30px rgba(0,0,0,0.3); }
.kpi-purple { background: linear-gradient(135deg, #4c1d95 0%, #6d28d9 60%, #7c3aed 100%); }
.kpi-blue   { background: linear-gradient(135deg, #1e3a8a 0%, #1d4ed8 60%, #2563eb 100%); }
.kpi-green  { background: linear-gradient(135deg, #064e3b 0%, #047857 60%, #059669 100%); }
.kpi-orange { background: linear-gradient(135deg, #7c2d12 0%, #c2410c 60%, #d9480f 100%); }
.kpi-icon { flex: 0 0 auto; width: 46px; height: 46px; border-radius: 14px; display: grid; place-items: center;
            background: rgba(255,255,255,0.16); }
.kpi-label { font-size: 0.95rem; font-weight: 600; opacity: 0.95; }
.kpi-value { font-size: 1.9rem; font-weight: 800; letter-spacing: -0.5px; line-height: 1.2; margin-top: 2px; }
.kpi-delta { font-size: 0.82rem; margin-top: 6px; opacity: 0.95; }
.kpi-delta b { font-weight: 700; }
.kpi-spark { position: absolute; left: 18px; bottom: 12px; width: calc(100% - 36px); height: 28px; opacity: 0.8; }

/* Ranked list (Top 5) */
.rank-row { display: grid; grid-template-columns: 22px minmax(120px, 1.25fr) 2fr 64px; align-items: center;
            gap: 10px; padding: 7px 0; color: #e6e9f5; font-size: 0.9rem; }
.rank-num { color: #9aa3c7; font-weight: 600; }
.rank-track { height: 12px; border-radius: 6px; background: rgba(154,163,199,0.12); overflow: hidden; }
.rank-bar { height: 100%; border-radius: 6px; }
.rank-value { text-align: right; font-weight: 700; }

/* Key insights strip */
.insight-grid { display: grid; grid-template-columns: repeat(auto-fit, minmax(200px, 1fr)); gap: 0; }
.insight { display: flex; gap: 12px; align-items: flex-start; padding: 6px 16px;
           border-left: 1px solid rgba(154,163,199,0.18); color: #cfd4ea; font-size: 0.9rem; line-height: 1.4; }
.insight:first-child { border-left: none; padding-left: 0; }
.insight .insight-icon { color: #fbbf24; flex: 0 0 auto; margin-top: 2px; }
.insight b { color: #ffffff; }

/* Sidebar tagline */
.tagline { margin-top: 18px; padding: 16px; border-radius: 16px; color: #e9e3ff; font-weight: 700;
           font-size: 1.05rem; line-height: 1.35;
           background: linear-gradient(160deg, rgba(124,58,237,0.35), rgba(37,99,235,0.18)); }
.tagline small { display: block; font-weight: 400; color: #b9bde0; font-size: 0.8rem; margin-top: 6px; }
</style>
"""


def inject_css() -> None:
    st.html(CSS)


# ------------------------------------------------------------------- Headers
def page_header(plain: str, highlight: str, subtitle: str) -> None:
    st.html(f"""
    <div class="app-title"><span class="title-icon">{icon("chart", 38, "#338ced")}</span>
      <h1>{escape(plain)} <span>{escape(highlight)}</span></h1></div>
    <div class="app-subtitle">{escape(subtitle)}</div>""")


def card(key: str, title: str, material_icon: str):
    """A glass card container with a heading; use it as a `with` block."""
    container = st.container(border=True, key=f"card_{key}")
    container.markdown(f"**:material/{material_icon}: {title}**")
    return container


# ---------------------------------------------------------------------- KPIs
def sparkline(values, width: int = 300, height: int = 28) -> str:
    """Tiny SVG trend line of real daily values (decorative; numbers are in the card)."""
    values = [float(v) for v in values]
    if len(values) < 2:
        return ""
    low, high = min(values), max(values)
    span = (high - low) or 1.0
    step = width / (len(values) - 1)
    points = " ".join(f"{i * step:.1f},{height - 3 - (v - low) / span * (height - 6):.1f}"
                      for i, v in enumerate(values))
    # preserveAspectRatio="none" lets the line stretch across the full card width.
    svg = (f'<svg xmlns="http://www.w3.org/2000/svg" viewBox="0 0 {width} {height}" '
           'preserveAspectRatio="none">'
           f'<polyline points="{points}" fill="none" stroke="rgba(255,255,255,0.9)" '
           'stroke-width="2" vector-effect="non-scaling-stroke" stroke-linejoin="round" '
           'stroke-linecap="round"/></svg>')
    return _svg_img(svg, width, height, "kpi-spark")


def kpi_cards(cards: list[dict]) -> None:
    """Render KPI cards. Each dict: label, value, icon, color, delta, spark."""
    html = ['<div class="kpi-grid">']
    for c in cards:
        if c["delta"] is None:
            delta = "No earlier data to compare"
        else:
            delta = f"<b>{fmt_delta(c['delta'])}</b> vs previous period"
        html.append(f"""
        <div class="kpi kpi-{c['color']}" role="group" aria-label="{escape(c['label'])}: {escape(c['value'])}">
          <div class="kpi-icon">{icon(c['icon'], 26)}</div>
          <div>
            <div class="kpi-label">{escape(c['label'])}</div>
            <div class="kpi-value">{escape(c['value'])}</div>
            <div class="kpi-delta">{delta}</div>
          </div>
          {sparkline(c['spark'])}
        </div>""")
    html.append("</div>")
    st.html("".join(html))


# ------------------------------------------------------------- Ranked list
def ranked_list(names, values, colors: dict, value_formatter) -> None:
    """Ranked horizontal bars like a leaderboard (largest first)."""
    top = max(values) if len(values) else 0
    rows = []
    for rank, (name, value) in enumerate(zip(names, values), start=1):
        width = value / top * 100 if top else 0
        rows.append(f"""
        <div class="rank-row"><span class="rank-num">{rank}</span>
          <span>{escape(str(name))}</span>
          <div class="rank-track"><div class="rank-bar" style="width:{width:.1f}%;
               background:{colors.get(name, '#338ced')}"></div></div>
          <span class="rank-value">{escape(value_formatter(value))}</span></div>""")
    st.html("".join(rows))


# ---------------------------------------------------------------- Insights
def insight_strip(items: list[tuple[str, str]]) -> None:
    """items: (icon name, HTML text). The text is built by the caller from
    escaped values, so it may contain <b> tags."""
    cells = "".join(
        f'<div class="insight"><span class="insight-icon">{icon(name, 26, "#fbbf24")}</span>'
        f'<div>{text}</div></div>' for name, text in items)
    st.html(f'<div class="insight-grid">{cells}</div>')


def sidebar_tagline(source_note: str) -> None:
    st.html('<div class="tagline">Better insights.<br>Bigger growth.'
            f'<small>{escape(source_note)}</small></div>')
