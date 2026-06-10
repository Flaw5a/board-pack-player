import streamlit as st
import pandas as pd
import plotly.graph_objects as go
import plotly.express as px
import plotly.io as pio
from plotly.subplots import make_subplots
import numpy as np
import io, warnings
warnings.filterwarnings("ignore")

# ════════════════════════════════════════════════════════════
# 0 · Page config
# ════════════════════════════════════════════════════════════
st.set_page_config(page_title="Board Pack Player", page_icon="📋",
                   layout="wide", initial_sidebar_state="expanded")

# ── Design tokens (Bunnings / City board-pack palette) ──────
NAVY    = "#0D2244"
NAVY2   = "#1B3A6B"
BLUE    = "#2563EB"
WHITE   = "#FFFFFF"
LGBG    = "#F0F4FA"
STRIPE  = "#EBF2FF"
GREEN   = "#16A34A"
RED     = "#DC2626"
ORANGE  = "#EA580C"
MUTED   = "#6B7280"
CHART_C = [NAVY, BLUE, "#0891B2", GREEN, ORANGE, "#7C3AED", "#DB2777"]

# ── Custom Plotly template ───────────────────────────────────
pio.templates["bp"] = go.layout.Template(
    layout=go.Layout(
        font=dict(family="'Source Sans Pro','Segoe UI',Arial,sans-serif",
                  size=11, color=NAVY),
        paper_bgcolor=WHITE, plot_bgcolor=WHITE,
        colorway=CHART_C,
        xaxis=dict(gridcolor="#E5EAF5", linecolor="#C5CEE0",
                   tickfont=dict(size=10, color=NAVY), tickcolor="#C5CEE0"),
        yaxis=dict(gridcolor="#E5EAF5", linecolor="#C5CEE0",
                   tickfont=dict(size=10, color=NAVY), tickcolor="#C5CEE0"),
        legend=dict(bgcolor="rgba(0,0,0,0)", font=dict(size=10),
                    orientation="h", yanchor="bottom", y=1.02,
                    xanchor="right", x=1),
        margin=dict(t=28, b=42, l=55, r=18),
        hoverlabel=dict(bgcolor=WHITE, font_size=11),
    )
)

# ════════════════════════════════════════════════════════════
# 1 · Global CSS
# ════════════════════════════════════════════════════════════
st.markdown(f"""
<style>
@import url('https://fonts.googleapis.com/css2?family=Source+Sans+Pro:wght@300;400;600;700;900&display=swap');
*, *::before, *::after {{
    font-family: 'Source Sans Pro','Segoe UI',Arial,sans-serif !important;
    box-sizing: border-box;
}}
#MainMenu, footer {{ visibility: hidden; }}
.block-container {{
    padding-top: 0 !important;
    padding-bottom: 90px !important;
    max-width: 100% !important;
}}

/* ── Slide header ── */
.slide-hdr {{
    background: {NAVY};
    display: flex;
    align-items: center;
    justify-content: space-between;
    padding: 0.65rem 1.8rem;
    margin-bottom: 0.8rem;
}}
.slide-hdr-l {{ display: flex; align-items: center; gap: 0.65rem; }}
.hdr-dot {{
    width: 28px; height: 28px;
    border-radius: 50%;
    border: 3.5px solid #4A82C8;
    flex-shrink: 0;
}}
.hdr-title {{ font-size: 1.38rem; font-weight: 700; color: {WHITE}; }}
.hdr-right {{
    font-size: 0.73rem; color: rgba(255,255,255,0.55);
    letter-spacing: 0.04em; text-align: right; line-height: 1.6;
}}

/* ── KPI row ── */
.kpi-row {{
    display: flex; gap: 0.55rem;
    padding: 0 1.8rem 0.85rem;
}}
.kpi-card {{
    flex: 1; min-width: 0;
    background: {WHITE};
    border: 1px solid #C5CEE0;
    border-radius: 5px;
    overflow: hidden;
    box-shadow: 0 2px 8px rgba(13,34,68,0.08);
}}
.kpi-hdr {{
    background: {NAVY};
    color: {WHITE};
    font-size: 0.67rem; font-weight: 700;
    text-transform: uppercase; letter-spacing: 0.07em;
    padding: 0.28rem 0.5rem; text-align: center;
}}
.kpi-body {{ padding: 0.5rem 0.4rem 0.4rem; text-align: center; }}
.kpi-big {{
    font-size: 1.9rem; font-weight: 900;
    color: {NAVY}; line-height: 1.05;
    letter-spacing: -0.02em;
}}
.kpi-sub {{ font-size: 0.7rem; color: {MUTED}; margin-top: 0.12rem; line-height: 1.4; }}
.up {{ color: {GREEN}; font-weight: 700; }}
.dn {{ color: {RED};   font-weight: 700; }}

/* ── Section title bar ── */
.sec-bar {{
    background: {NAVY}; color: {WHITE};
    font-size: 0.72rem; font-weight: 700;
    text-transform: uppercase; letter-spacing: 0.07em;
    padding: 0.28rem 0.7rem;
    border-radius: 4px 4px 0 0;
    margin-bottom: 0;
}}

/* ── Data table ── */
.bp-tbl {{ width: 100%; border-collapse: collapse; font-size: 0.8rem; }}
.bp-tbl th {{
    background: {NAVY}; color: {WHITE};
    padding: 0.3rem 0.55rem; text-align: center;
    font-size: 0.71rem; font-weight: 700;
    text-transform: uppercase; letter-spacing: 0.04em;
    border: 1px solid {NAVY2};
}}
.bp-tbl td {{
    padding: 0.27rem 0.55rem; text-align: center;
    border: 1px solid #C5CEE0; color: {NAVY};
}}
.bp-tbl tbody tr:nth-child(even) td {{ background: {STRIPE}; }}
.bp-tbl tbody tr:nth-child(odd)  td {{ background: {WHITE};  }}
.bp-tbl .lbl {{ text-align: left; font-weight: 600; }}
.bp-tbl .tot td {{
    background: {NAVY} !important; color: {WHITE} !important; font-weight: 700;
}}
.bp-tbl .sub td {{
    background: {LGBG} !important; font-style: italic; font-size: 0.75rem;
}}

/* ── Callout box ── */
.callout {{
    background: {LGBG};
    border: 1px solid #C5CEE0;
    border-radius: 0 0 5px 5px;
    padding: 0.65rem 0.8rem;
    font-size: 0.82rem; color: {NAVY};
}}
.callout ul {{ margin: 0.2rem 0 0 1rem; padding: 0; }}
.callout li {{ margin: 0.2rem 0; }}
.callout .stat {{ font-size: 1.25rem; font-weight: 700; color: {NAVY}; }}

/* ── Insight pill ── */
.ins {{
    background: {LGBG};
    border-left: 3.5px solid {BLUE};
    padding: 0.4rem 0.75rem;
    border-radius: 0 5px 5px 0;
    font-size: 0.79rem; color: {NAVY};
    margin: 0.22rem 0;
}}

/* ── Slide footer ── */
.slide-ftr {{
    background: {NAVY}; color: rgba(255,255,255,0.5);
    font-size: 0.67rem; letter-spacing: 0.03em;
    padding: 0.3rem 1.8rem;
    display: flex; justify-content: space-between; align-items: center;
    margin-top: 0.9rem;
}}

/* ── Nav bar ── */
.nav-bar {{
    display: flex; align-items: center; gap: 0.5rem;
    padding: 0 1.8rem 0.5rem;
}}
.nav-dots {{ display: flex; gap: 5px; align-items: center; flex: 1; justify-content: center; }}
.dot-active {{
    width: 10px; height: 10px; border-radius: 50%;
    background: {BLUE}; display: inline-block;
}}
.dot-inactive {{
    width: 7px; height: 7px; border-radius: 50%;
    background: #C5CEE0; display: inline-block;
}}

/* ── Sidebar ── */
section[data-testid="stSidebar"] {{ background: {NAVY} !important; }}
section[data-testid="stSidebar"] label,
section[data-testid="stSidebar"] p,
section[data-testid="stSidebar"] span,
section[data-testid="stSidebar"] div {{ color: rgba(255,255,255,0.85) !important; }}
section[data-testid="stSidebar"] .stButton {{
    background: transparent !important;
}}
section[data-testid="stSidebar"] .stButton > button {{
    background: #162d52 !important;
    border: 1px solid rgba(255,255,255,0.22) !important;
    color: {WHITE} !important;
    border-radius: 4px; font-size: 0.8rem; text-align: left;
    width: 100%; padding: 0.35rem 0.65rem; margin: 1px 0;
}}
section[data-testid="stSidebar"] .stButton > button p,
section[data-testid="stSidebar"] .stButton > button span,
section[data-testid="stSidebar"] .stButton > button div {{
    color: {WHITE} !important;
}}
section[data-testid="stSidebar"] .stButton > button:hover {{
    background: #1e3d6b !important;
}}
/* Navy text on white main content */
.main .block-container p,
.main .block-container label,
.main .block-container .stMarkdown {{
    color: {NAVY} !important;
}}
section[data-testid="stSidebar"] hr {{ border-color: rgba(255,255,255,0.12) !important; }}
section[data-testid="stSidebar"] h1,
section[data-testid="stSidebar"] h2,
section[data-testid="stSidebar"] h3 {{
    color: {WHITE} !important;
    font-size: 0.78rem !important; font-weight: 700 !important;
    text-transform: uppercase; letter-spacing: 0.08em;
    margin: 0.8rem 0 0.3rem;
}}
</style>
""", unsafe_allow_html=True)


# ════════════════════════════════════════════════════════════
# 2 · HTML component builders
# ════════════════════════════════════════════════════════════

def h_header(title: str, sub: str = "", num: int = 1, total: int = 1) -> str:
    sub_html = f"{sub}<br>" if sub else ""
    return f"""
    <div class="slide-hdr">
      <div class="slide-hdr-l">
        <div class="hdr-dot"></div>
        <span class="hdr-title">{title}</span>
      </div>
      <div class="hdr-right">{sub_html}Slide {num} of {total}</div>
    </div>"""


def h_kpi_row(cards: list) -> str:
    """cards = [{'label', 'value', 'compare'=None, 'up'=None}]"""
    inner = ""
    for c in cards:
        up   = c.get("up")
        arr  = ("↑ " if up else "↓ ") if up is not None else ""
        cls  = ("up" if up else "dn") if up is not None else ""
        cmp  = c.get("compare", "")
        cmp_html = (f'<div class="kpi-sub"><span class="{cls}">{arr}</span>{cmp}</div>'
                    if cmp else "")
        inner += f"""
        <div class="kpi-card">
          <div class="kpi-hdr">{c['label']}</div>
          <div class="kpi-body">
            <div class="kpi-big">{c['value']}</div>
            {cmp_html}
          </div>
        </div>"""
    return f'<div class="kpi-row">{inner}</div>'


def h_sec(title: str) -> str:
    return f'<div class="sec-bar">{title.upper()}</div>'


def h_table(headers: list, rows: list, total_last: bool = True) -> str:
    thead = "".join(f"<th>{h}</th>" for h in headers)
    tbody = ""
    for i, row in enumerate(rows):
        is_tot = total_last and i == len(rows) - 1
        tr_cls = ' class="tot"' if is_tot else ""
        cells  = "".join(
            f'<td class="lbl">{v}</td>' if j == 0 else f"<td>{v}</td>"
            for j, v in enumerate(row)
        )
        tbody += f"<tr{tr_cls}>{cells}</tr>"
    return f'<table class="bp-tbl"><thead><tr>{thead}</tr></thead><tbody>{tbody}</tbody></table>'


def h_footer(org: str = "City Holdings Ltd", meeting: str = "", page: int = 1) -> str:
    mid = f" | {meeting}" if meeting else ""
    return f"""
    <div class="slide-ftr">
      <span>{org}{mid}</span>
      <span>{page}</span>
    </div>"""


def h_ins(text: str) -> str:
    return f'<div class="ins">{text}</div>'


# ════════════════════════════════════════════════════════════
# 3 · Data loading & cleaning
# ════════════════════════════════════════════════════════════

def load_sheets(file_bytes: bytes, filename: str):
    if filename.lower().endswith(".csv"):
        return ["Data"]
    xf = pd.ExcelFile(io.BytesIO(file_bytes))
    return xf.sheet_names


def read_sheet(file_bytes: bytes, filename: str, sheet: str) -> pd.DataFrame:
    if filename.lower().endswith(".csv"):
        return pd.read_csv(io.BytesIO(file_bytes), thousands=",", encoding_errors="replace")
    return pd.read_excel(io.BytesIO(file_bytes), sheet_name=sheet)


def clean(df_raw: pd.DataFrame) -> pd.DataFrame:
    df = df_raw.dropna(how="all").dropna(axis=1, how="all").copy()
    for col in df.select_dtypes(include="object").columns:
        s = (df[col].astype(str)
             .str.replace(r"[£$€,%\s]", "", regex=True)
             .str.replace(",", "").str.strip())
        num = pd.to_numeric(s, errors="coerce")
        if num.notna().mean() > 0.55:
            df[col] = num
    return df


def fmt(v) -> str:
    if v is None or (isinstance(v, float) and np.isnan(v)): return "—"
    if abs(v) >= 1e9:  return f"{v/1e9:.1f}B"
    if abs(v) >= 1e6:  return f"{v/1e6:.1f}M"
    if abs(v) >= 1e3:  return f"{v/1e3:.1f}K"
    if isinstance(v, float) and v != int(v): return f"{v:,.2f}"
    return f"{int(v):,}"


# ════════════════════════════════════════════════════════════
# 4 · Analyzer — signal detection
# ════════════════════════════════════════════════════════════

class Analyzer:
    def __init__(self, df: pd.DataFrame):
        self.df = df.copy()
        self.num  = df.select_dtypes(include=[np.number]).columns.tolist()
        self.cat  = []
        self.date = []
        for col in df.select_dtypes(include=["datetime", "datetimetz"]).columns:
            self.date.append(col)
        for col in df.select_dtypes(include=["object","category"]).columns:
            try:
                conv = pd.to_datetime(df[col], infer_datetime_format=True, errors="coerce")
                if conv.notna().mean() > 0.6:
                    self.df[col] = conv
                    self.date.append(col)
                    continue
            except Exception:
                pass
            self.cat.append(col)

    def _score(self, col):
        s = self.df[col].dropna()
        if len(s) < 2: return 0.0
        m = s.mean()
        cv = abs(s.std() / m) if m else s.std()
        return min(cv, 10) * s.notna().mean()

    def signal_cols(self, n=6):
        scored = sorted(self.num, key=self._score, reverse=True)
        return [c for c in scored if self._score(c) > 0.05][:n]

    def key_cat(self):
        best, bs = None, 0
        for col in self.cat:
            u, cov = self.df[col].nunique(), self.df[col].notna().mean()
            if 2 <= u <= 25 and cov > 0.5:
                sc = cov / (abs(u - 6) + 1)
                if sc > bs: bs, best = sc, col
        return best

    def trend_info(self, col):
        s = self.df[col].dropna().reset_index(drop=True)
        if len(s) < 6: return None
        x = np.arange(len(s))
        xm, ym = x.mean(), s.mean()
        denom = ((x - xm)**2).sum()
        if denom == 0: return None
        slope = ((x - xm) * (s - ym)).sum() / denom
        y_hat = slope * x + (ym - slope * xm)
        ss_res = ((s - y_hat)**2).sum()
        ss_tot = ((s - ym)**2).sum()
        r2 = 1 - ss_res / ss_tot if ss_tot else 0
        return {"slope": slope, "r2": r2, "dir": "up" if slope > 0 else "down"}

    def kpi_cards(self, cols):
        cards = []
        for col in cols:
            s = self.df[col].dropna()
            val = s.sum() if s.sum() > s.mean() * len(s) * 0.8 else s.mean()
            delta, up = None, None
            if len(s) >= 10:
                h = len(s) // 2
                old, new = s.iloc[:h].mean(), s.iloc[h:].mean()
                if old:
                    delta = (new - old) / abs(old) * 100
                    up = delta >= 0
                    delta_str = f"{'+'if up else ''}{delta:.1f}% vs prior period"
            cards.append({"label": col, "value": fmt(val),
                          "compare": delta_str if delta is not None else None,
                          "up": up})
        return cards

    def insights(self, col):
        s = self.df[col].dropna()
        if not len(s): return []
        out = [f"Avg <strong>{fmt(s.mean())}</strong> · Max <strong>{fmt(s.max())}</strong> · Min <strong>{fmt(s.min())}</strong>"]
        t = self.trend_info(col)
        if t and t["r2"] > 0.25:
            d = "upward ↑" if t["dir"] == "up" else "downward ↓"
            out.append(f"Clear {d} trend detected (R²={t['r2']:.2f})")
        return out


# ════════════════════════════════════════════════════════════
# 5 · Slide builder
# ════════════════════════════════════════════════════════════

def build_slides(df, az, filename):
    sigs = az.signal_cols()
    cat  = az.key_cat()
    date = az.date[0] if az.date else None
    slides = []

    if sigs:
        slides.append({"type": "kpi_overview",   "title": "Key Performance Indicators",         "sigs": sigs[:5]})
    if date and sigs:
        slides.append({"type": "time_trend",      "title": "Trends Over Time",                   "date": date, "sigs": sigs[:3]})
    if cat and sigs:
        slides.append({"type": "cat_breakdown",   "title": f"Performance by {cat}",              "cat": cat,   "sig": sigs[0]})
    if sigs:
        slides.append({"type": "distribution",    "title": "Distribution Analysis",              "sigs": sigs[:4]})
    if len(sigs) >= 3:
        slides.append({"type": "heatmap",         "title": "Correlation Matrix",                 "sigs": sigs})
    if cat and sigs:
        slides.append({"type": "top_bottom",      "title": "Top & Bottom Analysis",              "cat": cat,   "sig": sigs[0]})
    if len(sigs) >= 2:
        slides.append({"type": "scatter",         "title": "Relationship Explorer",              "x": sigs[0], "y": sigs[1], "cat": cat})
    if date and cat and sigs:
        slides.append({"type": "group_trend",     "title": f"{cat} — Trends Over Time",         "date": date, "cat": cat, "sig": sigs[0]})

    return slides


# ════════════════════════════════════════════════════════════
# 6 · Slide renderers
# ════════════════════════════════════════════════════════════

def render(slide, df, az, idx, total, meeting):
    t = slide["type"]
    title = slide["title"]

    # ── Board-pack header ──────────────────────────────────
    st.markdown(h_header(title, meeting, idx + 1, total), unsafe_allow_html=True)

    try:
        if   t == "kpi_overview":  _kpi_overview(slide, df, az)
        elif t == "time_trend":    _time_trend(slide, df, az)
        elif t == "cat_breakdown": _cat_breakdown(slide, df, az)
        elif t == "distribution":  _distribution(slide, df)
        elif t == "heatmap":       _heatmap(slide, df)
        elif t == "top_bottom":    _top_bottom(slide, df)
        elif t == "scatter":       _scatter(slide, df)
        elif t == "group_trend":   _group_trend(slide, df)
    except Exception as e:
        st.warning(f"Could not render slide: {e}")

    # ── Board-pack footer ──────────────────────────────────
    st.markdown(h_footer("City Holdings Ltd", meeting, idx + 1), unsafe_allow_html=True)


# ── Slide: KPI Overview ─────────────────────────────────────
def _kpi_overview(slide, df, az):
    sigs = slide["sigs"]

    # KPI cards row
    cards = az.kpi_cards(sigs)
    st.markdown(h_kpi_row(cards), unsafe_allow_html=True)

    # Two-column content
    c1, c2 = st.columns([3, 2], gap="medium")

    with c1:
        st.markdown(h_sec("Metric Summary"), unsafe_allow_html=True)
        # Summary bar chart
        means = {c: df[c].dropna().mean() for c in sigs}
        fig = go.Figure()
        for i, (col, val) in enumerate(means.items()):
            fig.add_trace(go.Bar(
                name=col, x=[col], y=[val],
                marker_color=CHART_C[i % len(CHART_C)],
                showlegend=False,
                text=fmt(val), textposition="outside",
                textfont=dict(size=10, color=NAVY)
            ))
        fig.update_layout(template="bp", height=300,
                          yaxis_title="Mean Value",
                          xaxis=dict(tickangle=-20))
        st.plotly_chart(fig, use_container_width=True, config={"displayModeBar": False})

    with c2:
        st.markdown(h_sec("Key Insights"), unsafe_allow_html=True)
        # Stats table
        rows = []
        for col in sigs:
            s = df[col].dropna()
            rows.append([col, fmt(s.mean()), fmt(s.max()), fmt(s.min()),
                         f"{s.notna().mean()*100:.0f}%"])
        table_html = h_table(["Metric", "Avg", "Max", "Min", "Coverage"], rows, total_last=False)
        st.markdown(f'<div style="margin-top:0">{table_html}</div>', unsafe_allow_html=True)

        st.markdown("<br>", unsafe_allow_html=True)
        for col in sigs[:3]:
            for ins in az.insights(col):
                st.markdown(h_ins(f"<strong>{col}</strong>: {ins}"), unsafe_allow_html=True)


# ── Slide: Time Trend ───────────────────────────────────────
def _time_trend(slide, df, az):
    date_col = slide["date"]
    sigs     = slide["sigs"]

    cards = az.kpi_cards(sigs)
    st.markdown(h_kpi_row(cards), unsafe_allow_html=True)

    plot = df.copy()
    plot[date_col] = pd.to_datetime(plot[date_col], errors="coerce")
    plot = plot.dropna(subset=[date_col]).sort_values(date_col)

    c1, c2 = st.columns([3, 1], gap="medium")

    with c1:
        st.markdown(h_sec("Trend — Call & Job Profile"), unsafe_allow_html=True)
        fig = go.Figure()
        for i, col in enumerate(sigs):
            sub   = plot.dropna(subset=[col])
            color = CHART_C[i % len(CHART_C)]
            fig.add_trace(go.Bar(
                x=sub[date_col], y=sub[col], name=col,
                marker_color=color, opacity=0.85
            ))
            # Trendline
            if len(sub) >= 6:
                xn = np.arange(len(sub))
                z  = np.polyfit(xn, sub[col].values, 1)
                fig.add_trace(go.Scatter(
                    x=sub[date_col], y=np.polyval(z, xn),
                    name=f"{col} trend", mode="lines",
                    line=dict(color=color, dash="solid", width=2.5),
                    showlegend=False, opacity=0.9
                ))
        fig.update_layout(template="bp", height=340,
                          hovermode="x unified", barmode="group")
        st.plotly_chart(fig, use_container_width=True, config={"displayModeBar": False})

    with c2:
        st.markdown(h_sec("Summary"), unsafe_allow_html=True)
        for col in sigs:
            s  = plot[col].dropna()
            t  = az.trend_info(col)
            td = ""
            if t:
                td = f"{'↑' if t['dir']=='up' else '↓'} trend (R²={t['r2']:.2f})"
            st.markdown(
                f'<div class="callout"><div class="stat">{fmt(s.mean())}</div>'
                f'<div style="font-size:0.72rem;font-weight:700;text-transform:uppercase;letter-spacing:.06em;">{col}</div>'
                f'<div style="font-size:0.75rem;color:{MUTED}">{td}</div></div>'
                f'<br>',
                unsafe_allow_html=True
            )


# ── Slide: Category Breakdown ───────────────────────────────
def _cat_breakdown(slide, df, az):
    cat, sig = slide["cat"], slide["sig"]

    cards = az.kpi_cards([sig])
    st.markdown(h_kpi_row(cards), unsafe_allow_html=True)

    agg = df.groupby(cat)[sig].agg(["mean","sum","count"]).reset_index()
    agg.columns = [cat, "Mean", "Total", "Count"]
    agg = agg.sort_values("Mean", ascending=False).head(20)

    c1, c2 = st.columns([3, 2], gap="medium")

    with c1:
        st.markdown(h_sec(f"Average {sig} by {cat}"), unsafe_allow_html=True)
        fig = px.bar(agg, x=cat, y="Mean",
                     color="Mean", color_continuous_scale=["#EBF2FF", NAVY],
                     text="Mean", template="bp", height=320,
                     labels={"Mean": f"Avg {sig}"})
        fig.update_traces(texttemplate="%{text:,.0f}", textposition="outside",
                          textfont_size=10)
        fig.update_layout(showlegend=False, xaxis_tickangle=-30,
                          coloraxis_showscale=False)
        st.plotly_chart(fig, use_container_width=True, config={"displayModeBar": False})

    with c2:
        st.markdown(h_sec("Breakdown Table"), unsafe_allow_html=True)
        rows = [[r[cat], fmt(r["Mean"]), fmt(r["Total"]), int(r["Count"])]
                for _, r in agg.iterrows()]
        rows.append(["TOTAL", fmt(agg["Mean"].mean()), fmt(agg["Total"].sum()), int(agg["Count"].sum())])
        table_html = h_table([cat, "Average", "Total", "Count"], rows, total_last=True)
        st.markdown(table_html, unsafe_allow_html=True)

        st.markdown("<br>", unsafe_allow_html=True)
        top = agg.iloc[0]
        bot = agg.iloc[-1]
        st.markdown(h_ins(f"Leader: <strong>{top[cat]}</strong> — {fmt(top['Mean'])}"), unsafe_allow_html=True)
        if len(agg) > 1:
            st.markdown(h_ins(f"Lowest: <strong>{bot[cat]}</strong> — {fmt(bot['Mean'])}"), unsafe_allow_html=True)
        if bot["Mean"]:
            gap = (top["Mean"] - bot["Mean"]) / abs(bot["Mean"]) * 100
            st.markdown(h_ins(f"Range: <strong>{gap:.0f}%</strong> spread across categories"), unsafe_allow_html=True)


# ── Slide: Distribution ─────────────────────────────────────
def _distribution(slide, df):
    sigs = slide["sigs"]
    n    = len(sigs)
    if not n: return

    st.markdown('<div style="padding: 0 1.8rem">', unsafe_allow_html=True)
    st.markdown(h_sec("Value Distributions"), unsafe_allow_html=True)

    rows = (n + 1) // 2
    fig  = make_subplots(rows=rows, cols=2,
                         subplot_titles=sigs,
                         horizontal_spacing=0.12,
                         vertical_spacing=0.18)
    for i, col in enumerate(sigs):
        r, c_idx = i // 2 + 1, i % 2 + 1
        data = df[col].dropna()
        fig.add_trace(go.Histogram(
            x=data, name=col, showlegend=False,
            marker_color=CHART_C[i % len(CHART_C)], opacity=0.85,
            nbinsx=30
        ), row=r, col=c_idx)
        mean_v = data.mean()
        fig.add_vline(x=mean_v, line=dict(color=RED, dash="dash", width=1.5),
                      row=r, col=c_idx,
                      annotation_text=f"μ {fmt(mean_v)}",
                      annotation_font_size=9, annotation_font_color=RED)

    fig.update_layout(template="bp", height=380)
    st.plotly_chart(fig, use_container_width=True, config={"displayModeBar": False})
    st.markdown('</div>', unsafe_allow_html=True)


# ── Slide: Heatmap ──────────────────────────────────────────
def _heatmap(slide, df):
    sigs = slide["sigs"]
    corr = df[sigs].dropna().corr()

    st.markdown('<div style="padding: 0 1.8rem">', unsafe_allow_html=True)
    c1, c2 = st.columns([3, 2], gap="medium")

    with c1:
        st.markdown(h_sec("Correlation Heatmap"), unsafe_allow_html=True)
        fig = px.imshow(corr, color_continuous_scale="RdBu_r",
                        zmin=-1, zmax=1, text_auto=".2f",
                        template="bp", height=360)
        fig.update_coloraxes(colorbar_title="r",
                             colorbar_tickfont_size=9)
        st.plotly_chart(fig, use_container_width=True, config={"displayModeBar": False})

    with c2:
        st.markdown(h_sec("Strong Correlations"), unsafe_allow_html=True)
        found = False
        for i in range(len(sigs)):
            for j in range(i + 1, len(sigs)):
                r = corr.iloc[i, j]
                if abs(r) > 0.5:
                    found = True
                    d = "positive" if r > 0 else "negative"
                    s = "strong" if abs(r) > 0.75 else "moderate"
                    st.markdown(
                        h_ins(f"<strong>{sigs[i]}</strong> & <strong>{sigs[j]}</strong> "
                              f"— {s} {d} (r={r:.2f})"),
                        unsafe_allow_html=True
                    )
        if not found:
            st.markdown(h_ins("No strong correlations detected (|r| > 0.5)"), unsafe_allow_html=True)

    st.markdown('</div>', unsafe_allow_html=True)


# ── Slide: Top / Bottom ─────────────────────────────────────
def _top_bottom(slide, df):
    cat, sig = slide["cat"], slide["sig"]
    agg = df.groupby(cat)[sig].mean().reset_index().sort_values(sig, ascending=False)
    n   = min(8, max(3, len(agg) // 3))
    top = agg.head(n)
    bot = agg.tail(n).sort_values(sig)

    st.markdown('<div style="padding: 0 1.8rem">', unsafe_allow_html=True)
    c1, c2 = st.columns([3, 2], gap="medium")

    with c1:
        st.markdown(h_sec("Top & Bottom Performers"), unsafe_allow_html=True)
        fig = go.Figure()
        fig.add_trace(go.Bar(
            x=top[cat], y=top[sig], name="Top performers",
            marker_color=GREEN, text=top[sig].map(fmt), textposition="outside",
            textfont=dict(size=9)
        ))
        fig.add_trace(go.Bar(
            x=bot[cat], y=bot[sig], name="Bottom performers",
            marker_color=RED, text=bot[sig].map(fmt), textposition="outside",
            textfont=dict(size=9)
        ))
        fig.update_layout(template="bp", height=320, barmode="group",
                          xaxis_tickangle=-30, yaxis_title=f"Avg {sig}",
                          legend=dict(orientation="h", y=1.02))
        st.plotly_chart(fig, use_container_width=True, config={"displayModeBar": False})

    with c2:
        st.markdown(h_sec("Rankings"), unsafe_allow_html=True)
        rows = [[r[cat], fmt(r[sig])] for _, r in agg.iterrows()]
        rows.append(["AVERAGE", fmt(agg[sig].mean())])
        table_html = h_table([cat, f"Avg {sig}"], rows, total_last=True)
        st.markdown(table_html, unsafe_allow_html=True)

        gap = top.iloc[0][sig] - bot.iloc[-1][sig]
        if bot.iloc[-1][sig]:
            pct = abs(gap / bot.iloc[-1][sig] * 100)
            st.markdown("<br>", unsafe_allow_html=True)
            st.markdown(h_ins(f"Gap: <strong>{fmt(gap)}</strong> ({pct:.0f}% difference)"), unsafe_allow_html=True)

    st.markdown('</div>', unsafe_allow_html=True)


# ── Slide: Scatter ──────────────────────────────────────────
def _scatter(slide, df):
    x_col, y_col = slide["x"], slide["y"]
    cat           = slide.get("cat")
    extra         = [cat] if cat and cat in df.columns else []
    sub           = df[[x_col, y_col] + extra].dropna()

    st.markdown('<div style="padding: 0 1.8rem">', unsafe_allow_html=True)
    c1, c2 = st.columns([3, 2], gap="medium")

    with c1:
        st.markdown(h_sec(f"{x_col} vs {y_col}"), unsafe_allow_html=True)
        kwargs = dict(x=x_col, y=y_col, template="bp", height=340, opacity=0.65)
        if cat and cat in sub.columns and sub[cat].nunique() <= 15:
            kwargs["color"] = cat
            kwargs["color_discrete_sequence"] = CHART_C
        fig = px.scatter(sub, **kwargs)
        # Numpy trendline
        xv, yv = sub[x_col].values, sub[y_col].values
        z = np.polyfit(xv, yv, 1)
        xt = np.linspace(xv.min(), xv.max(), 200)
        fig.add_trace(go.Scatter(x=xt, y=np.polyval(z, xt),
                                 mode="lines", line=dict(color=RED, dash="dash", width=2),
                                 name="Trend", showlegend=True))
        st.plotly_chart(fig, use_container_width=True, config={"displayModeBar": False})

    with c2:
        st.markdown(h_sec("Statistics"), unsafe_allow_html=True)
        r = np.corrcoef(xv, yv)[0, 1]
        strength  = "Strong" if abs(r) > 0.7 else "Moderate" if abs(r) > 0.4 else "Weak"
        direction = "positive" if r > 0 else "negative"
        rows = [
            ["Correlation (r)",     f"{r:.3f}"],
            ["R²",                  f"{r**2:.3f}"],
            ["Relationship",        f"{strength} {direction}"],
            ["Data points",         f"{len(sub):,}"],
            [f"Avg {x_col}",        fmt(xv.mean())],
            [f"Avg {y_col}",        fmt(yv.mean())],
        ]
        table_html = h_table(["Statistic", "Value"], rows, total_last=False)
        st.markdown(table_html, unsafe_allow_html=True)

        st.markdown("<br>", unsafe_allow_html=True)
        st.markdown(h_ins(f"{x_col} & {y_col}: <strong>{strength.lower()} {direction}</strong> (r={r:.2f})"), unsafe_allow_html=True)

    st.markdown('</div>', unsafe_allow_html=True)


# ── Slide: Group Trend ──────────────────────────────────────
def _group_trend(slide, df):
    date_col, cat, sig = slide["date"], slide["cat"], slide["sig"]
    plot = df.copy()
    plot[date_col] = pd.to_datetime(plot[date_col], errors="coerce")
    plot = plot.dropna(subset=[date_col, sig, cat]).sort_values(date_col)
    top_cats = plot.groupby(cat)[sig].mean().nlargest(6).index
    plot = plot[plot[cat].isin(top_cats)]

    st.markdown('<div style="padding: 0 1.8rem">', unsafe_allow_html=True)
    st.markdown(h_sec(f"{sig} by {cat} over time"), unsafe_allow_html=True)
    fig = px.line(plot, x=date_col, y=sig, color=cat,
                  template="bp", height=360, markers=True,
                  color_discrete_sequence=CHART_C)
    fig.update_traces(line=dict(width=2.5), marker=dict(size=5))
    st.plotly_chart(fig, use_container_width=True, config={"displayModeBar": False})
    st.markdown('</div>', unsafe_allow_html=True)


# ════════════════════════════════════════════════════════════
# 7 · Export helpers
# ════════════════════════════════════════════════════════════

def _slide_figure(slide, df, az):
    t = slide["type"]
    try:
        if t == "kpi_overview":
            sigs = slide["sigs"]
            means = {c: df[c].dropna().mean() for c in sigs}
            fig = go.Figure([go.Bar(x=list(means.keys()), y=list(means.values()),
                marker_color=CHART_C[:len(means)],
                text=[fmt(v) for v in means.values()], textposition="outside")])
            fig.update_layout(template="bp", height=400, title=slide["title"], yaxis_title="Mean Value")
            return fig
        if t == "time_trend":
            date_col, sigs = slide["date"], slide["sigs"]
            p = df.copy(); p[date_col] = pd.to_datetime(p[date_col], errors="coerce")
            p = p.dropna(subset=[date_col]).sort_values(date_col)
            fig = go.Figure()
            for i, col in enumerate(sigs):
                s = p.dropna(subset=[col])
                fig.add_trace(go.Bar(x=s[date_col], y=s[col], name=col,
                    marker_color=CHART_C[i % len(CHART_C)], opacity=0.85))
            fig.update_layout(template="bp", height=400, barmode="group", title=slide["title"])
            return fig
        if t == "cat_breakdown":
            cat, sig = slide["cat"], slide["sig"]
            agg = df.groupby(cat)[sig].mean().reset_index().sort_values(sig, ascending=False).head(20)
            fig = px.bar(agg, x=cat, y=sig, text=sig, template="bp", height=400,
                         title=slide["title"], color=sig, color_continuous_scale=["#EBF2FF", NAVY])
            fig.update_traces(texttemplate="%{text:,.0f}", textposition="outside")
            fig.update_layout(showlegend=False, coloraxis_showscale=False)
            return fig
        if t == "distribution":
            sigs = slide["sigs"]; rows = (len(sigs) + 1) // 2
            fig = make_subplots(rows=rows, cols=2, subplot_titles=sigs,
                                horizontal_spacing=0.12, vertical_spacing=0.18)
            for i, col in enumerate(sigs):
                r, ci = i // 2 + 1, i % 2 + 1
                fig.add_trace(go.Histogram(x=df[col].dropna(), name=col,
                    marker_color=CHART_C[i % len(CHART_C)], opacity=0.85, nbinsx=25), row=r, col=ci)
            fig.update_layout(template="bp", height=400, title=slide["title"])
            return fig
        if t == "heatmap":
            corr = df[slide["sigs"]].dropna().corr()
            return px.imshow(corr, color_continuous_scale="RdBu_r", zmin=-1, zmax=1,
                             text_auto=".2f", template="bp", height=400, title=slide["title"])
        if t == "top_bottom":
            cat, sig = slide["cat"], slide["sig"]
            agg = df.groupby(cat)[sig].mean().reset_index().sort_values(sig, ascending=False)
            n = min(8, max(3, len(agg) // 3))
            fig = go.Figure([
                go.Bar(x=agg.head(n)[cat], y=agg.head(n)[sig], name="Top", marker_color=GREEN),
                go.Bar(x=agg.tail(n).sort_values(sig)[cat], y=agg.tail(n).sort_values(sig)[sig],
                       name="Bottom", marker_color=RED),
            ])
            fig.update_layout(template="bp", height=400, barmode="group", title=slide["title"])
            return fig
        if t == "scatter":
            x_col, y_col, cat = slide["x"], slide["y"], slide.get("cat")
            sub = df[[x_col, y_col] + ([cat] if cat and cat in df.columns else [])].dropna()
            kwargs = dict(x=x_col, y=y_col, template="bp", height=400, title=slide["title"], opacity=0.65)
            if cat and cat in sub.columns and sub[cat].nunique() <= 15:
                kwargs["color"] = cat; kwargs["color_discrete_sequence"] = CHART_C
            return px.scatter(sub, **kwargs)
        if t == "group_trend":
            date_col, cat, sig = slide["date"], slide["cat"], slide["sig"]
            p = df.copy(); p[date_col] = pd.to_datetime(p[date_col], errors="coerce")
            p = p.dropna(subset=[date_col, sig, cat]).sort_values(date_col)
            top_cats = p.groupby(cat)[sig].mean().nlargest(6).index
            return px.line(p[p[cat].isin(top_cats)], x=date_col, y=sig, color=cat,
                           template="bp", height=400, markers=True, title=slide["title"],
                           color_discrete_sequence=CHART_C)
    except Exception:
        return None


def _fig_png(fig, w=1100, h=400):
    try:
        return fig.to_image(format="png", width=w, height=h, scale=2)
    except Exception:
        return None


def export_pptx(slides, df, az, meeting):
    from pptx import Presentation
    from pptx.util import Inches, Pt
    from pptx.dml.color import RGBColor
    import io as _io

    N_R = RGBColor(0x0D, 0x22, 0x44); W_R = RGBColor(0xFF, 0xFF, 0xFF)
    N2_R = RGBColor(0x1B, 0x3A, 0x6B); D_R = RGBColor(0xAA, 0xBB, 0xCC)
    MU_R = RGBColor(0x6B, 0x72, 0x80)

    prs = Presentation()
    prs.slide_width = Inches(13.33); prs.slide_height = Inches(7.5)

    for i, sd in enumerate(slides):
        sl = prs.slides.add_slide(prs.slide_layouts[6])

        def rect(l, t, w, h, fill):
            s = sl.shapes.add_shape(1, Inches(l), Inches(t), Inches(w), Inches(h))
            s.fill.solid(); s.fill.fore_color.rgb = fill; s.line.fill.background()

        def txt(l, t, w, h, text, size, bold=False, color=W_R):
            tb = sl.shapes.add_textbox(Inches(l), Inches(t), Inches(w), Inches(h))
            p  = tb.text_frame.paragraphs[0]
            p.text = text; p.font.size = Pt(size)
            p.font.bold = bold; p.font.color.rgb = color

        rect(0, 0, 13.33, 0.62, N_R)
        txt(0.3, 0.08, 10.5, 0.5, sd["title"], 18, bold=True)
        txt(11.0, 0.08, 2.2, 0.5, f"{meeting}\nSlide {i+1} of {len(slides)}", 7, color=D_R)

        sigs = sd.get("sigs") or ([sd.get("sig")] if sd.get("sig") else [])
        sigs = [s for s in sigs if s]
        if sigs:
            cards = az.kpi_cards(sigs[:4])
            kpi_line = "   |   ".join(f"{c['label']}: {c['value']}" for c in cards)
            rect(0, 0.65, 13.33, 0.37, N2_R)
            txt(0.3, 0.68, 12.7, 0.32, kpi_line, 9)

        fig = _slide_figure(sd, df, az)
        img = _fig_png(fig) if fig else None
        if img:
            sl.shapes.add_picture(_io.BytesIO(img), Inches(0.1), Inches(1.1), Inches(13.1), Inches(5.6))
        else:
            txt(0.3, 1.4, 12.7, 0.4, "Chart unavailable — install kaleido for chart images", 10, color=MU_R)

        rect(0, 7.2, 13.33, 0.3, N_R)
        txt(0.3, 7.22, 10, 0.26, f"City Holdings Ltd  |  {meeting}", 7, color=D_R)
        txt(12.8, 7.22, 0.5, 0.26, str(i + 1), 7, color=D_R)

    out = _io.BytesIO(); prs.save(out); return out.getvalue()


def export_pdf(slides, df, az, meeting):
    from reportlab.lib.pagesizes import landscape, A4
    from reportlab.pdfgen import canvas as rc
    from reportlab.lib.colors import HexColor
    from reportlab.lib.utils import ImageReader
    import io as _io

    W, H = landscape(A4)
    buf = _io.BytesIO(); c = rc.Canvas(buf, pagesize=(W, H))
    NAV = HexColor("#0D2244"); WHT = HexColor("#FFFFFF")
    NAV2 = HexColor("#1B3A6B"); DIM = HexColor("#AABBCC"); MUT = HexColor("#6B7280")

    for i, sd in enumerate(slides):
        c.setFillColor(NAV); c.rect(0, H - 44, W, 44, fill=1, stroke=0)
        c.setFillColor(WHT); c.setFont("Helvetica-Bold", 15)
        c.drawString(18, H - 28, sd["title"])
        c.setFont("Helvetica", 7); c.setFillColor(DIM)
        c.drawRightString(W - 18, H - 18, f"{meeting}  |  Slide {i+1} of {len(slides)}")

        sigs = sd.get("sigs") or ([sd.get("sig")] if sd.get("sig") else [])
        sigs = [s for s in sigs if s]
        if sigs:
            cards = az.kpi_cards(sigs[:4])
            kpi_line = "   |   ".join(f"{c_['label']}: {c_['value']}" for c_ in cards)
            c.setFillColor(NAV2); c.rect(0, H - 68, W, 24, fill=1, stroke=0)
            c.setFillColor(WHT);  c.setFont("Helvetica", 9)
            c.drawString(18, H - 60, kpi_line)

        fig = _slide_figure(sd, df, az)
        img_bytes = _fig_png(fig, w=1050, h=390) if fig else None
        if img_bytes:
            try:
                c.drawImage(ImageReader(_io.BytesIO(img_bytes)), 8, 32, W - 16, H - 110,
                            preserveAspectRatio=True)
            except Exception:
                pass
        else:
            c.setFillColor(MUT); c.setFont("Helvetica", 9)
            c.drawString(18, H // 2, "Chart unavailable — pip install kaleido")

        c.setFillColor(NAV); c.rect(0, 0, W, 26, fill=1, stroke=0)
        c.setFillColor(DIM);  c.setFont("Helvetica", 7)
        c.drawString(18, 9, f"City Holdings Ltd  |  {meeting}")
        c.drawRightString(W - 18, 9, str(i + 1))
        c.showPage()

    c.save(); return buf.getvalue()


# ════════════════════════════════════════════════════════════
# 8 · Main application
# ════════════════════════════════════════════════════════════

def main():
    # ── Sidebar ────────────────────────────────────────────
    with st.sidebar:
        st.markdown("### Upload File")
        uploaded = st.file_uploader(
            "Excel or CSV",
            type=["xlsx", "xls", "xlsm", "xlsb", "csv"],
            label_visibility="collapsed"
        )
        if uploaded:
            st.markdown("---")
            st.markdown("### Settings")

    # ── Landing ────────────────────────────────────────────
    if not uploaded:
        st.markdown(h_header("Board Pack Player — Excel Presentation Engine", num=0, total=0),
                    unsafe_allow_html=True)
        col = st.columns([1, 2, 1])[1]
        with col:
            st.markdown(f"""
            <div style="background:{LGBG};border:1px solid #C5CEE0;border-radius:8px;
                        padding:2rem 2.5rem;text-align:center;margin-top:2rem;">
              <div style="font-size:3rem;margin-bottom:0.5rem;">📋</div>
              <div style="font-size:1.4rem;font-weight:800;color:{NAVY};margin-bottom:0.5rem;">
                Board Pack Player
              </div>
              <div style="color:{MUTED};font-size:0.9rem;line-height:1.6;margin-bottom:1.5rem;">
                Upload any Excel or CSV file to instantly generate a<br>
                <strong>professional board-pack style presentation</strong><br>
                with KPI cards, data tables, trend charts &amp; insights.
              </div>
              <div style="background:{NAVY};color:white;padding:0.5rem 1.5rem;
                          border-radius:5px;font-weight:700;font-size:0.88rem;
                          display:inline-block;letter-spacing:.05em;">
                ← UPLOAD FILE IN SIDEBAR
              </div>
            </div>
            """, unsafe_allow_html=True)
        return

    # ── Load & cache file bytes ────────────────────────────
    fname = uploaded.name
    if st.session_state.get("_fname") != fname:
        st.session_state["_bytes"]  = uploaded.read()
        st.session_state["_fname"]  = fname
        st.session_state["_sheets"] = load_sheets(st.session_state["_bytes"], fname)
        st.session_state["_sidx"]   = 0
        st.session_state["_sheet"]  = st.session_state["_sheets"][0]
        st.session_state["_df"]     = None
        st.session_state.pop("_pptx_bytes", None)
        st.session_state.pop("_pdf_bytes",  None)

    file_bytes = st.session_state["_bytes"]

    # ── Sheet selector ─────────────────────────────────────
    with st.sidebar:
        sheets = st.session_state["_sheets"]
        if len(sheets) > 1:
            sheet = st.selectbox("Sheet", sheets, index=sheets.index(st.session_state["_sheet"]))
        else:
            sheet = sheets[0]

        if sheet != st.session_state.get("_sheet") or st.session_state["_df"] is None:
            raw = read_sheet(file_bytes, fname, sheet)
            st.session_state["_df"]    = clean(raw)
            st.session_state["_sheet"] = sheet
            st.session_state["_sidx"]  = 0

        meeting = st.text_input("Meeting / report name", value="Quarterly Partnership Meeting",
                                label_visibility="visible")

        st.markdown("---")
        st.markdown("### Presentation")
        auto   = st.toggle("Auto-play", value=False)
        speed  = st.slider("Seconds per slide", 3, 20, 8, disabled=not auto)

        st.markdown("---")
        with st.expander("Data preview"):
            st.dataframe(st.session_state["_df"].head(8), use_container_width=True)

    df = st.session_state["_df"]
    az = Analyzer(df)

    # ── Build slides ───────────────────────────────────────
    if f"_slides_{sheet}" not in st.session_state:
        st.session_state[f"_slides_{sheet}"] = build_slides(df, az, fname)
    slides = st.session_state[f"_slides_{sheet}"]

    if not slides:
        st.warning("No chart-able patterns found. Check the sheet has numeric data.")
        return

    total = len(slides)
    idx   = min(st.session_state["_sidx"], total - 1)

    # ── Navigation controls (prev / next) ──────────────────
    with st.sidebar:
        st.markdown("### Slides")
        for i, s in enumerate(slides):
            marker = "▶ " if i == idx else "   "
            if st.button(f"{marker}{i+1}. {s['title']}", key=f"nav_{i}"):
                st.session_state["_sidx"] = i
                st.rerun()

        st.markdown("---")
        st.markdown("### Export")
        ec1, ec2 = st.columns(2)
        with ec1:
            if st.button("PPT", use_container_width=True, key="btn_ppt"):
                with st.spinner("Building…"):
                    try:
                        st.session_state["_pptx_bytes"] = export_pptx(slides, df, az, meeting)
                    except Exception as ex:
                        st.error(str(ex))
        with ec2:
            if st.button("PDF", use_container_width=True, key="btn_pdf"):
                with st.spinner("Building…"):
                    try:
                        st.session_state["_pdf_bytes"] = export_pdf(slides, df, az, meeting)
                    except Exception as ex:
                        st.error(str(ex))
        if st.session_state.get("_pptx_bytes"):
            st.download_button("⬇ Download PowerPoint", st.session_state["_pptx_bytes"],
                "board_pack.pptx",
                "application/vnd.openxmlformats-officedocument.presentationml.presentation",
                use_container_width=True, key="dl_pptx")
        if st.session_state.get("_pdf_bytes"):
            st.download_button("⬇ Download PDF", st.session_state["_pdf_bytes"],
                "board_pack.pdf", "application/pdf",
                use_container_width=True, key="dl_pdf")

    prev_col, next_col = st.columns([1, 1])
    # Progress dots
    dots = "".join(
        f'<span class="dot-active"></span>' if i == idx else f'<span class="dot-inactive"></span>'
        for i in range(total)
    )
    # Inline nav row
    nav_html = f"""
    <div style="display:flex;align-items:center;padding:0 1.8rem 0.5rem;gap:0.5rem;">
      <span style="font-size:0.75rem;color:{MUTED};min-width:80px">
        Slide {idx+1} of {total}
      </span>
      <div style="display:flex;gap:5px;align-items:center;flex:1;justify-content:center;">
        {dots}
      </div>
      <span style="min-width:80px"></span>
    </div>"""
    st.markdown(nav_html, unsafe_allow_html=True)

    # Prev / Next buttons under the header
    b1, _, b2 = st.columns([2, 8, 2])
    with b1:
        if st.button("◀  Previous", disabled=idx == 0, use_container_width=True):
            st.session_state["_sidx"] = max(0, idx - 1)
            st.rerun()
    with b2:
        if st.button("Next  ▶", disabled=idx == total - 1, use_container_width=True):
            st.session_state["_sidx"] = min(total - 1, idx + 1)
            st.rerun()

    st.markdown("<hr style='margin:0.4rem 0;border-color:#E5EAF5'>", unsafe_allow_html=True)

    # ── Render current slide ───────────────────────────────
    render(slides[idx], df, az, idx, total, meeting)

    # ── Auto-play ──────────────────────────────────────────
    if auto:
        import time
        time.sleep(speed)
        st.session_state["_sidx"] = (idx + 1) % total
        st.rerun()


if __name__ == "__main__":
    main()
