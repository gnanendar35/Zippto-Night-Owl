
from pathlib import Path
import sqlite3
import json
import pandas as pd
import streamlit as st
import streamlit.components.v1 as components
import plotly.express as px
import plotly.graph_objects as go

# ============================================================
# 1. PROJECT CONFIGURATION
# ============================================================

ROOT = Path(__file__).resolve().parents[1]

DB = ROOT / "deployment_data" / "zippto_night_owl.db"
STORE_COST_FILE = ROOT / "deployment_data" / "store_night_economics.csv"
ASSIGNMENT_FILE = ROOT / "deployment_data" / "experiment_assignment.csv"
RIDER_COST_FILE = ROOT / "deployment_data" / "cost_rider_by_hour.csv"
COST_FILE = ROOT / "deployment_data" / "cost_sheet.json"

LAUNCH_DATE = "2026-09-28"
NIGHT_HOURS = [0, 1, 2, 3]

# Executive fintech palette
BG = "#080B18"
PANEL = "#11172B"
PANEL_LIGHT = "#18213A"
BORDER = "rgba(167,139,250,0.22)"
TEXT = "#F8FAFC"
MUTED = "#A5B4D0"
GOLD = "#A78BFA"
GOLD_LIGHT = "#C4B5FD"
GREEN = "#34D399"
GREEN_DARK = "#059669"
RED = "#FB7185"
BLUE = "#22D3EE"

st.set_page_config(
    page_title="Zippto Night Owl | Glassmorphism Analytics",
    page_icon="🌙",
    layout="wide",
    initial_sidebar_state="expanded"
)

# ============================================================
# 2. EXECUTIVE FINTECH DESIGN SYSTEM
# ============================================================

st.markdown("""
<style>
@import url('https://fonts.googleapis.com/css2?family=DM+Sans:wght@400;500;600;700;800&family=Space+Grotesk:wght@500;600;700&display=swap');

:root {
    --bg: #070B19;
    --glass: rgba(18, 27, 57, .68);
    --glass-strong: rgba(22, 33, 68, .82);
    --purple: #A78BFA;
    --cyan: #22D3EE;
    --blue: #38BDF8;
    --green: #34D399;
    --pink: #FB7185;
    --gold: #FBBF24;
    --white: #F8FAFC;
    --muted: #A5B4D0;
}

.stApp {
    background:
        radial-gradient(ellipse at 8% 8%, rgba(124,58,237,.22), transparent 32%),
        radial-gradient(ellipse at 92% 15%, rgba(6,182,212,.16), transparent 32%),
        radial-gradient(ellipse at 50% 100%, rgba(16,185,129,.09), transparent 38%),
        linear-gradient(135deg,#070B19,#0B1025 55%,#080D20) !important;
    color: var(--white);
    font-family: 'DM Sans',sans-serif;
}

html, body, [class*="css"] {
    font-family: 'DM Sans',sans-serif;
}

header[data-testid="stHeader"] {
    background: rgba(7,11,25,.35);
}

.block-container {
    max-width: 1600px !important;
    padding-top: 2rem !important;
    padding-bottom: 3rem !important;
}

h1,h2,h3 {
    font-family: 'Space Grotesk',sans-serif !important;
    color: var(--white) !important;
    letter-spacing: -.7px !important;
}

h1 {
    font-size: 2.5rem !important;
    background: linear-gradient(100deg,#FFFFFF,#C4B5FD 48%,#67E8F9);
    -webkit-background-clip: text;
    -webkit-text-fill-color: transparent;
}

h2 { font-size: 1.65rem !important; }
h3 { font-size: 1.15rem !important; }


/* HIGH VISIBILITY SIDEBAR TOGGLE */
[data-testid="stSidebarCollapseButton"] button,
[data-testid="stSidebarCollapsedControl"] button {
    background: linear-gradient(135deg, #7C3AED, #0891B2) !important;
    border: 1px solid #67E8F9 !important;
    border-radius: 10px !important;
    color: #FFFFFF !important;
    box-shadow: 0 0 12px rgba(34,211,238,0.45) !important;
}
[data-testid="stSidebarCollapseButton"] button svg,
[data-testid="stSidebarCollapsedControl"] button svg {
    color: #FFFFFF !important;
    stroke: #FFFFFF !important;
}

/* GLASS SIDEBAR */
section[data-testid="stSidebar"] {
    background:
        radial-gradient(ellipse at top left,rgba(124,58,237,.16),transparent 45%),
        linear-gradient(180deg,rgba(13,19,43,.97),rgba(7,11,25,.99)) !important;
    border-right: 1px solid rgba(167,139,250,.28);
    backdrop-filter: blur(25px);
}

section[data-testid="stSidebar"] > div {
    padding-top: 1.5rem;
}

section[data-testid="stSidebar"] [data-testid="stRadio"] label {
    background: rgba(255,255,255,.025);
    border: 1px solid rgba(167,139,250,.08);
    border-radius: 14px;
    padding: 11px 13px;
    margin: 5px 0;
    transition: all .25s ease;
}

section[data-testid="stSidebar"] [data-testid="stRadio"] label:hover {
    background: linear-gradient(100deg,rgba(139,92,246,.20),rgba(34,211,238,.08));
    border-color: rgba(34,211,238,.40);
    transform: translateX(3px);
}

/* GLASS KPI CARDS */
[data-testid="stMetric"] {
    position: relative;
    overflow: hidden;
    background:
        radial-gradient(ellipse at top right,rgba(139,92,246,.13),transparent 55%),
        linear-gradient(145deg,rgba(30,42,82,.78),rgba(13,21,45,.86)) !important;
    border: 1px solid rgba(167,139,250,.30) !important;
    border-radius: 19px !important;
    padding: 22px 20px !important;
    min-height: 130px;
    backdrop-filter: blur(22px);
    box-shadow:
        0 14px 35px rgba(0,0,0,.25),
        inset 0 1px 0 rgba(255,255,255,.08);
    transition: all .25s ease;
}

[data-testid="stMetric"]:before {
    content: "";
    position: absolute;
    top: 0;
    left: 16px;
    right: 16px;
    height: 2px;
    background: linear-gradient(90deg,transparent,#A78BFA,#22D3EE,transparent);
}

[data-testid="stMetric"]:hover {
    transform: translateY(-5px);
    border-color: rgba(34,211,238,.65) !important;
    box-shadow: 0 18px 42px rgba(34,211,238,.12);
}

[data-testid="stMetricLabel"] {
    color: #D0DAF0 !important;
    font-size: .88rem !important;
    font-weight: 600 !important;
}

[data-testid="stMetricValue"] {
    color: #FFFFFF !important;
    font-family: 'Space Grotesk',sans-serif !important;
    font-size: 1.85rem !important;
    font-weight: 700 !important;
}

[data-testid="stMetricDelta"] {
    font-size: .78rem !important;
}

/* GLASS HERO */
.hero {
    position: relative;
    overflow: hidden;
    background:
        radial-gradient(ellipse at 90% 10%,rgba(34,211,238,.19),transparent 32%),
        radial-gradient(ellipse at 8% 90%,rgba(139,92,246,.22),transparent 38%),
        linear-gradient(120deg,rgba(37,35,83,.80),rgba(12,22,49,.86)) !important;
    border: 1px solid rgba(167,139,250,.40);
    border-radius: 24px;
    padding: 32px 34px;
    margin-bottom: 26px;
    box-shadow: 0 20px 55px rgba(0,0,0,.25),
                inset 0 1px 0 rgba(255,255,255,.09);
    backdrop-filter: blur(24px);
}

.hero:after {
    content: "✦";
    position: absolute;
    right: 38px;
    top: -32px;
    font-size: 150px;
    color: var(--cyan);
    opacity: .10;
    pointer-events: none;
}

.hero-kicker {
    color: #67E8F9 !important;
    font-size: .72rem;
    font-weight: 800;
    letter-spacing: 2.5px;
}

.hero-title {
    font-family: 'Space Grotesk',sans-serif;
    font-size: clamp(2rem,4vw,2.7rem);
    font-weight: 700;
    letter-spacing: -1.4px;
    background: linear-gradient(100deg,#FFFFFF,#C4B5FD 55%,#67E8F9);
    -webkit-background-clip: text;
    -webkit-text-fill-color: transparent;
    margin-top: 8px;
}

.hero-subtitle {
    color: #D0DAF0;
    font-size: .95rem;
    line-height: 1.7;
    margin-top: 8px;
}

/* GLASS CHART PANELS */
[data-testid="stPlotlyChart"] {
    background:
        linear-gradient(145deg,rgba(24,35,70,.78),rgba(10,17,38,.78));
    border: 1px solid rgba(167,139,250,.32);
    border-radius: 19px;
    padding: 9px;
    box-shadow: 0 12px 32px rgba(0,0,0,.22),
                inset 0 1px 0 rgba(255,255,255,.06);
    backdrop-filter: blur(18px);
}

/* TABLES */
[data-testid="stDataFrame"] {
    background: rgba(14,22,46,.72);
    border: 1px solid rgba(167,139,250,.28);
    border-radius: 16px;
    overflow: hidden;
    box-shadow: 0 12px 30px rgba(0,0,0,.16);
}

/* INSIGHT PANELS */
.insight,.warning-panel,.success-panel {
    border-radius: 16px;
    padding: 19px 21px;
    margin: 11px 0;
    backdrop-filter: blur(18px);
    box-shadow: 0 10px 28px rgba(0,0,0,.14);
    transition: transform .22s ease,box-shadow .22s ease;
}

.insight:hover,.warning-panel:hover,.success-panel:hover {
    transform: translateY(-2px);
    box-shadow: 0 14px 34px rgba(0,0,0,.22);
}

.insight {
    background: linear-gradient(110deg,rgba(34,211,238,.10),rgba(20,30,57,.75));
    border: 1px solid rgba(34,211,238,.28);
    border-left: 4px solid var(--cyan);
}

.warning-panel {
    background: linear-gradient(110deg,rgba(251,113,133,.12),rgba(31,24,48,.82));
    border: 1px solid rgba(251,113,133,.30);
    border-left: 4px solid var(--pink);
}

.success-panel {
    background: linear-gradient(110deg,rgba(52,211,153,.11),rgba(20,36,53,.82));
    border: 1px solid rgba(52,211,153,.28);
    border-left: 4px solid var(--green);
}

.insight-title {
    color: #FFFFFF;
    font-weight: 700;
    margin-bottom: 6px;
}

.insight-text {
    color: #D0DAF0;
    font-size: .9rem;
    line-height: 1.65;
}

/* NAVIGATION, BUTTONS AND INPUTS */
.stButton > button {
    min-height: 43px;
    border-radius: 13px !important;
    border: 1px solid rgba(167,139,250,.42) !important;
    background: linear-gradient(110deg,rgba(124,58,237,.30),rgba(34,211,238,.13)) !important;
    color: #FFFFFF !important;
    font-weight: 700 !important;
    transition: all .22s ease;
}

.stButton > button:hover {
    border-color: var(--cyan) !important;
    box-shadow: 0 0 24px rgba(34,211,238,.18);
    transform: translateY(-2px);
}

[data-baseweb="select"] > div,
[data-baseweb="input"] > div {
    background: rgba(20,29,55,.78);
    border-color: rgba(167,139,250,.30);
    border-radius: 11px;
}

.section-kicker {
    color: #67E8F9;
    font-size: .70rem;
    font-weight: 800;
    letter-spacing: 2.2px;
    margin-bottom: 5px;
}

.small-muted { color: var(--muted); font-size: .8rem; }

hr { border-color: rgba(167,139,250,.20) !important; }

.stAlert {
    background: rgba(25,35,65,.72);
    border: 1px solid rgba(167,139,250,.22);
    border-radius: 14px;
}

.footer {
    text-align: center;
    color: #B8C5E0;
    font-size: .78rem;
    line-height: 1.8;
    padding: 28px 0 10px;
}

/* SUBTLE PAGE ENTRANCE */
@keyframes nightOwlEnter {
    from { opacity: 0; transform: translateY(10px); }
    to { opacity: 1; transform: translateY(0); }
}

.stMainBlockContainer {
    animation: nightOwlEnter .55s ease-out both;
}

@media (max-width: 900px) {
    .block-container { padding-left: 1rem; padding-right: 1rem; }
    .hero { padding: 24px 20px; }
    .hero-title { font-size: 2rem; }
}

@media (prefers-reduced-motion: reduce) {
    *, *:before, *:after {
        animation: none !important;
        transition: none !important;
    }
}
</style>
""", unsafe_allow_html=True)


# ============================================================
# 3. PLOTLY THEME - HIGH VISIBILITY
# ============================================================

px.defaults.template = "plotly_dark"
px.defaults.color_discrete_sequence = [
    GOLD,
    GREEN,
    BLUE,
    RED,
    "#B69CE8"
]


def style_chart(fig, height=370):

    fig.update_layout(
        height=height,
        paper_bgcolor="rgba(0,0,0,0)",
        plot_bgcolor="rgba(10,16,36,0.72)",

        font=dict(
            family="DM Sans",
            color="#F1F5FF",
            size=14
        ),

        title=dict(
            font=dict(
                family="Space Grotesk",
                size=20,
                color="#FFFFFF"
            ),
            x=0.02,
            xanchor="left"
        ),

        legend=dict(
            bgcolor="rgba(12,19,42,0.88)",
            bordercolor="rgba(167,139,250,0.28)",
            borderwidth=1,
            orientation="h",
            y=-0.25,
            font=dict(
                family="DM Sans",
                size=13,
                color="#FFFFFF"
            )
        ),

        hoverlabel=dict(
            bgcolor="#20294A",
            bordercolor="#22D3EE",
            font=dict(
                family="DM Sans",
                color="#FFFFFF",
                size=14
            )
        ),

        margin=dict(
            l=75,
            r=35,
            t=80,
            b=85
        ),

        uniformtext=dict(
            minsize=11,
            mode="hide"
        )
    )

    fig.update_xaxes(
        showgrid=False,
        zeroline=False,
        showline=True,
        linecolor="rgba(190,205,235,0.55)",
        linewidth=1,
        tickfont=dict(
            family="DM Sans",
            size=13,
            color="#F1F5FF"
        ),
        title_font=dict(
            family="DM Sans",
            size=14,
            color="#FFFFFF"
        ),
        automargin=True
    )

    fig.update_yaxes(
        showgrid=True,
        gridcolor="rgba(190,205,235,0.17)",
        gridwidth=1,
        zeroline=False,
        tickfont=dict(
            family="DM Sans",
            size=13,
            color="#F1F5FF"
        ),
        title_font=dict(
            family="DM Sans",
            size=14,
            color="#FFFFFF"
        ),
        automargin=True
    )

    # Pie chart labels
    fig.update_traces(
        selector=dict(type="pie"),
        textfont=dict(
            family="DM Sans",
            size=13,
            color="#FFFFFF"
        ),
        marker_line_color="#080B18",
        marker_line_width=2
    )

    # Bar chart labels
    fig.update_traces(
        selector=dict(type="bar"),
        textfont=dict(
            family="DM Sans",
            size=13,
            color="#FFFFFF"
        ),
        cliponaxis=False
    )

    return fig


# ============================================================
# 4. COMMON UI HELPERS
# ============================================================

def hero(title, subtitle, kicker="BUSINESS INTELLIGENCE"):
    st.markdown(f"""
    <div class="hero">
        <div class="hero-kicker">{kicker}</div>
        <div class="hero-title">{title}</div>
        <div class="hero-subtitle">{subtitle}</div>
    </div>
    """, unsafe_allow_html=True)


def section_heading(kicker, title):
    st.markdown(
        f'<div class="section-kicker">{kicker}</div>',
        unsafe_allow_html=True
    )
    st.subheader(title)


def insight(title, description, kind="normal"):
    css_class = "insight"

    if kind == "warning":
        css_class = "warning-panel"
    elif kind == "success":
        css_class = "success-panel"

    st.markdown(f"""
    <div class="{css_class}">
        <div class="insight-title">{title}</div>
        <div class="insight-text">{description}</div>
    </div>
    """, unsafe_allow_html=True)


def money(value):
    return f"₹{value:,.2f}"


def safe_divide(numerator, denominator):
    return numerator / denominator if denominator else 0


def format_city_table(df):
    return df.style.format({
        "delivered_gmv": "₹{:,.2f}",
        "refund_gmv": "₹{:,.2f}",
        "net_gmv": "₹{:,.2f}"
    })


# ============================================================
# 5. LOAD PROJECT DATA
# ============================================================

@st.cache_data
def load_data():
    if not DB.exists():
        raise FileNotFoundError(f"Database not found: {DB}")

    con = sqlite3.connect(DB)

    try:
        orders = pd.read_sql_query(
            "SELECT * FROM orders WHERE COALESCE(is_test, 0) = 0",
            con
        )

        refunds = pd.read_sql_query(
            "SELECT * FROM refunds WHERE COALESCE(is_test, 0) = 0",
            con
        )

    finally:
        con.close()

    orders["status"] = orders["status"].astype("category")
    orders["city"] = orders["city"].astype("category")

    orders["created_at"] = pd.to_datetime(
        orders["created_at"], errors="coerce"
    )

    refunds["created_at"] = pd.to_datetime(
        refunds["created_at"], errors="coerce"
    )

    orders = orders.dropna(subset=["created_at"]).copy()
    refunds = refunds.dropna(subset=["created_at"]).copy()

    orders["hour"] = orders["created_at"].dt.hour
    orders["date"] = orders["created_at"].dt.date

    orders["period"] = orders["hour"].apply(
        lambda h: "Night" if h in NIGHT_HOURS else "Day"
    )

    launch_timestamp = pd.Timestamp(
        LAUNCH_DATE, tz="Asia/Kolkata"
    )

    delivered = orders[
        (orders["status"] == "DELIVERED") &
        (orders["created_at"] >= launch_timestamp)
    ].copy()

    since_launch = orders[
        orders["created_at"] >= launch_timestamp
    ].copy()

    store_cost = pd.read_csv(STORE_COST_FILE)

    store_cost["date"] = pd.to_datetime(
        store_cost["date"], errors="coerce"
    ).dt.date

    store_cost = store_cost.dropna(subset=["date"])

    store_cost = store_cost[
        store_cost["date"] >= pd.Timestamp(LAUNCH_DATE).date()
    ].copy()

    rider_cost = pd.read_csv(RIDER_COST_FILE)
    rider_cost["hour"] = rider_cost["hour"].astype(int)

    with open(COST_FILE, encoding="utf-8") as f:
        cost_settings = json.load(f)

    assignments = pd.read_csv(ASSIGNMENT_FILE)

    return (
        orders,
        refunds,
        delivered,
        since_launch,
        store_cost,
        rider_cost,
        cost_settings,
        assignments
    )


try:
    (
        orders,
        refunds,
        delivered,
        since_launch,
        store_cost,
        rider_cost,
        cost_settings,
        assignments
    ) = load_data()

except Exception as e:
    st.error(f"Unable to load project data: {e}")
    st.stop()


# ============================================================
# 6. BUSINESS CALCULATIONS
# ============================================================

gross_margin = float(cost_settings["gross_margin_on_goods"])
packaging = float(cost_settings["packaging_cost_per_order"])

night = delivered[
    delivered["period"] == "Night"
].copy()

day = delivered[
    delivered["period"] == "Day"
].copy()

total_delivered = len(
    orders[orders["status"] == "DELIVERED"]
)

night_count = len(night)
day_count = len(day)
total_launch = len(delivered)


# Q2: NET GMV BY CITY

delivered_city = (
    delivered.groupby("city")["gmv"]
    .sum()
    .rename("delivered_gmv")
)

refund_links = refunds.merge(
    orders[["order_id", "city", "created_at"]],
    left_on="original_order_id",
    right_on="order_id",
    how="inner",
    suffixes=("_refund", "_original")
)

refund_links = refund_links[
    refund_links["created_at_original"] >=
    pd.Timestamp(LAUNCH_DATE, tz="Asia/Kolkata")
].copy()

refund_city = (
    refund_links.groupby("city_original")["gmv"]
    .sum()
    .rename("refund_gmv")
)

city_gmv = pd.concat(
    [delivered_city, refund_city],
    axis=1
).fillna(0)

city_gmv["net_gmv"] = (
    city_gmv["delivered_gmv"] +
    city_gmv["refund_gmv"]
)

city_gmv.index.name = "city"

city_gmv = (
    city_gmv.sort_values(
        "net_gmv",
        ascending=False
    ).reset_index()
)


# Q5: ON-TIME PERFORMANCE

def on_time_rate(df):
    if len(df) == 0:
        return 0

    valid = df.dropna(
        subset=["delivered_minutes", "promised_minutes"]
    )

    if len(valid) == 0:
        return 0

    return (
        valid["delivered_minutes"] <=
        valid["promised_minutes"]
    ).mean() * 100


night_ontime = on_time_rate(night)
day_ontime = on_time_rate(day)


# Q6/Q7: CONTRIBUTION ECONOMICS

delivered["hour"] = delivered["hour"].astype(int)

delivered = delivered.merge(
    rider_cost[["hour", "rider_cost_per_order"]],
    on="hour",
    how="left"
)

if delivered["rider_cost_per_order"].isna().any():
    missing_hours = sorted(
        delivered.loc[
            delivered["rider_cost_per_order"].isna(),
            "hour"
        ].unique().tolist()
    )
    st.error(f"Missing rider cost for hours: {missing_hours}")
    st.stop()

delivered["net_revenue"] = (
    gross_margin *
    (delivered["gmv"] - delivered["discount"]) +
    delivered["delivery_fee"]
)

delivered["rider_cost"] = (
    delivered["rider_cost_per_order"]
)

delivered["packaging_cost"] = packaging

night = delivered[
    delivered["period"] == "Night"
].copy()

day = delivered[
    delivered["period"] == "Day"
].copy()

night_cost_city = (
    store_cost.groupby("city")["night_store_fixed_cost"]
    .sum()
)

night_economics = (
    delivered[delivered["period"] == "Night"]
    .groupby("city")
    .agg(
        orders=("order_id", "count"),
        revenue=("net_revenue", "sum"),
        rider=("rider_cost", "sum"),
        packaging=("packaging_cost", "sum")
    )
)

night_economics["fixed_cost"] = night_cost_city
night_economics["fixed_cost"] = (
    night_economics["fixed_cost"].fillna(0)
)

night_economics["contribution"] = (
    night_economics["revenue"]
    - night_economics["rider"]
    - night_economics["packaging"]
    - night_economics["fixed_cost"]
)

night_economics["contribution_per_order"] = (
    night_economics["contribution"] /
    night_economics["orders"]
)

total_night_fixed = (
    store_cost["night_store_fixed_cost"].sum()
)


def contribution_summary(df, fixed_cost=0):
    revenue = df["net_revenue"].sum()
    rider = df["rider_cost"].sum()
    pack = df["packaging_cost"].sum()

    contribution = (
        revenue - rider - pack - fixed_cost
    )

    count = len(df)

    return {
        "Orders": count,
        "Net revenue": revenue,
        "Rider cost": rider,
        "Packaging cost": pack,
        "Fixed night cost": fixed_cost,
        "Contribution": contribution,
        "Contribution per order": (
            contribution / count if count else 0
        )
    }


night_summary = contribution_summary(
    night, total_night_fixed
)

day_summary = contribution_summary(day)


# Q8: CUSTOMER REPEAT RATE

customer_night = night.groupby("customer_id").size()

night_customers = len(customer_night)

repeat_customers = int(
    (customer_night >= 2).sum()
)

repeat_rate = safe_divide(
    repeat_customers,
    night_customers
) * 100


# Q9: REFUND RATE

positive_originals = since_launch[
    since_launch["status"] != "REFUNDED"
].copy()

positive_originals["period"] = (
    positive_originals["hour"].apply(
        lambda h: "Night" if h in NIGHT_HOURS else "Day"
    )
)

refund_links["period"] = (
    refund_links["created_at_original"].dt.hour.apply(
        lambda h: "Night" if h in NIGHT_HOURS else "Day"
    )
)

refund_gmv = (
    refund_links.groupby("period")["gmv"]
    .apply(lambda values: values.abs().sum())
)

original_gmv = (
    positive_originals.groupby("period")["gmv"].sum()
)

night_refund_rate = (
    safe_divide(
        refund_gmv.get("Night", 0),
        original_gmv.get("Night", 0)
    ) * 100
)

day_refund_rate = (
    safe_divide(
        refund_gmv.get("Day", 0),
        original_gmv.get("Day", 0)
    ) * 100
)


# Q12: EXPERIMENT

night_customer_counts = (
    night.groupby("customer_id")
    .size()
    .rename("night_orders")
)

experiment = assignments.merge(
    night_customer_counts,
    left_on="customer_id",
    right_index=True,
    how="left"
)

experiment["night_orders"] = (
    experiment["night_orders"].fillna(0)
)

experiment_summary = (
    experiment.groupby("experiment_group")
    .agg(
        assigned_users=("customer_id", "count"),
        night_orders=("night_orders", "sum")
    )
)

experiment_summary["orders_per_user"] = (
    experiment_summary["night_orders"] /
    experiment_summary["assigned_users"]
)

free_rate = experiment_summary.loc[
    "free_delivery", "orders_per_user"
]

control_rate = experiment_summary.loc[
    "control", "orders_per_user"
]

experiment_lift = (
    (free_rate / control_rate) - 1
) * 100 if control_rate else 0


# ============================================================
# NIGHT_OWL_3D_INTRO
# ============================================================

if not st.session_state.get("night_owl_intro_seen", False):

    owl_intro_html = """
    <!DOCTYPE html>
    <html>
    <head>
    <style>
        * { box-sizing: border-box; }
        body {
            margin: 0;
            overflow: hidden;
            background:
                radial-gradient(ellipse at 50% 45%, #20204a 0%, #0b1025 48%, #070a16 100%);
            font-family: Arial, sans-serif;
            color: white;
        }
        #scene {
            width: 100%;
            height: 360px;
            position: relative;
        }
        .intro-copy {
            position: absolute;
            z-index: 2;
            left: 0;
            right: 0;
            bottom: 10px;
            text-align: center;
            pointer-events: none;
            animation: reveal 1.5s ease-out both;
        }
        .intro-copy h1 {
            margin: 0;
            color: #f8faff;
            font-size: clamp(25px, 4vw, 43px);
            letter-spacing: 5px;
            text-shadow: 0 0 22px #9b70ff, 0 0 40px #22d3ee;
        }
        .intro-copy p {
            color: #a9b9df;
            letter-spacing: 4px;
            font-size: 11px;
            margin-top: 9px;
        }
        .glow-line {
            width: 170px;
            height: 2px;
            margin: 12px auto 0;
            background: linear-gradient(90deg, transparent, #22d3ee, #a78bfa, transparent);
            box-shadow: 0 0 15px #22d3ee;
        }
        @keyframes reveal {
            from { opacity: 0; transform: translateY(18px); }
            to { opacity: 1; transform: translateY(0); }
        }
        .fallback {
            position: absolute;
            top: 35%;
            width: 100%;
            text-align: center;
            color: #c4b5fd;
            font-size: 65px;
        }
    </style>
    </head>
    <body>
    <div id="scene">
        <div class="fallback" id="fallback">🦉</div>
        <div class="intro-copy">
            <h1>ZIPPTO NIGHT OWL</h1>
            <p>INTELLIGENCE AFTER DARK</p>
            <div class="glow-line"></div>
        </div>
    </div>

    <script type="module">
    import * as THREE from
      'https://cdn.jsdelivr.net/npm/three@0.160.0/build/three.module.js';

    const container = document.getElementById('scene');
    document.getElementById('fallback').style.display = 'none';

    const scene = new THREE.Scene();
    const camera = new THREE.PerspectiveCamera(
        38, container.clientWidth / container.clientHeight, 0.1, 100
    );
    camera.position.set(0, 0.1, 8);

    const renderer = new THREE.WebGLRenderer({
        antialias: true, alpha: true
    });
    renderer.setPixelRatio(Math.min(window.devicePixelRatio, 2));
    renderer.setSize(container.clientWidth, container.clientHeight);
    renderer.setClearColor(0x000000, 0);
    container.prepend(renderer.domElement);

    scene.add(new THREE.AmbientLight(0x9ba9ff, 1.5));

    const violetLight = new THREE.PointLight(0x925cff, 32, 12);
    violetLight.position.set(-3, 2, 4);
    scene.add(violetLight);

    const cyanLight = new THREE.PointLight(0x22d3ee, 25, 10);
    cyanLight.position.set(3, -1, 3);
    scene.add(cyanLight);

    const owl = new THREE.Group();
    scene.add(owl);

    const dark = new THREE.MeshStandardMaterial({
        color: 0x252b50, metalness: 0.55, roughness: 0.3
    });
    const purple = new THREE.MeshStandardMaterial({
        color: 0x7950c9, metalness: 0.5, roughness: 0.28
    });
    const gold = new THREE.MeshStandardMaterial({
        color: 0xe8b85d, metalness: 0.65, roughness: 0.25
    });
    const eyeMat = new THREE.MeshStandardMaterial({
        color: 0x22d3ee, emissive: 0x00cfff,
        emissiveIntensity: 2.8, metalness: 0.2, roughness: 0.15
    });
    const black = new THREE.MeshStandardMaterial({
        color: 0x080b18, roughness: 0.2
    });

    function sphere(parent, x, y, z, sx, sy, sz, material) {
        const mesh = new THREE.Mesh(
            new THREE.SphereGeometry(1, 40, 32), material
        );
        mesh.position.set(x, y, z);
        mesh.scale.set(sx, sy, sz);
        parent.add(mesh);
        return mesh;
    }

    function cone(parent, x, y, z, radius, height, material, rotation=0) {
        const mesh = new THREE.Mesh(
            new THREE.ConeGeometry(radius, height, 32), material
        );
        mesh.position.set(x, y, z);
        mesh.rotation.z = rotation;
        parent.add(mesh);
        return mesh;
    }

    // Body and head.
    sphere(owl, 0, -0.55, 0, 0.95, 1.15, 0.65, dark);
    sphere(owl, 0, 0.65, 0.12, 0.91, 0.82, 0.68, purple);

    // Ear tufts.
    cone(owl, -0.62, 1.25, 0.05, 0.25, 0.65, dark, -0.35);
    cone(owl, 0.62, 1.25, 0.05, 0.25, 0.65, dark, 0.35);

    // Eye sockets and glowing eyes.
    sphere(owl, -0.37, 0.72, 0.69, 0.36, 0.36, 0.16, gold);
    sphere(owl, 0.37, 0.72, 0.69, 0.36, 0.36, 0.16, gold);

    const leftEye = sphere(
        owl, -0.37, 0.72, 0.83, 0.225, 0.225, 0.10, eyeMat
    );
    const rightEye = sphere(
        owl, 0.37, 0.72, 0.83, 0.225, 0.225, 0.10, eyeMat
    );

    sphere(owl, -0.37, 0.72, 0.92, 0.085, 0.085, 0.045, black);
    sphere(owl, 0.37, 0.72, 0.92, 0.085, 0.085, 0.045, black);

    // Beak.
    cone(owl, 0, 0.35, 0.82, 0.17, 0.32, gold, Math.PI);

    // Wings.
    const leftWing = sphere(
        owl, -0.86, -0.45, 0.0, 0.30, 0.78, 0.22, purple
    );
    const rightWing = sphere(
        owl, 0.86, -0.45, 0.0, 0.30, 0.78, 0.22, purple
    );
    leftWing.rotation.z = -0.28;
    rightWing.rotation.z = 0.28;

    // Chest feathers.
    for (let row = 0; row < 3; row++) {
        for (let col = -1; col <= 1; col++) {
            sphere(
                owl, col * 0.22, -0.25 - row * 0.22, 0.57,
                0.10, 0.13, 0.045, gold
            );
        }
    }

    // Floating particles.
    const particles = new THREE.Group();
    scene.add(particles);
    for (let i = 0; i < 75; i++) {
        const p = new THREE.Mesh(
            new THREE.SphereGeometry(0.018 + Math.random() * 0.025, 8, 8),
            new THREE.MeshBasicMaterial({
                color: i % 2 ? 0x22d3ee : 0xa78bfa,
                transparent: true, opacity: 0.7
            })
        );
        p.position.set(
            (Math.random() - 0.5) * 9,
            (Math.random() - 0.5) * 5,
            (Math.random() - 0.5) * 3
        );
        particles.add(p);
    }

    owl.scale.setScalar(0.05);
    owl.position.y = -0.2;

    const clock = new THREE.Clock();

    function animate() {
        requestAnimationFrame(animate);
        const t = clock.getElapsedTime();

        const entrance = Math.min(t / 1.7, 1);
        const eased = 1 - Math.pow(1 - entrance, 3);
        owl.scale.setScalar(0.05 + eased * 1.15);

        owl.rotation.y = Math.sin(t * 0.65) * 0.42;
        owl.rotation.x = Math.sin(t * 0.45) * 0.07;
        owl.position.y = Math.sin(t * 1.25) * 0.12;

        // Gentle wing movement.
        leftWing.rotation.z = -0.28 - Math.sin(t * 1.7) * 0.07;
        rightWing.rotation.z = 0.28 + Math.sin(t * 1.7) * 0.07;

        // Natural eye blink.
        const blink = (Math.sin(t * 1.1) > 0.985) ? 0.08 : 1;
        leftEye.scale.y = 0.225 * blink;
        rightEye.scale.y = 0.225 * blink;

        particles.rotation.y = t * 0.035;
        renderer.render(scene, camera);
    }

    animate();

    window.addEventListener('resize', () => {
        camera.aspect = container.clientWidth / container.clientHeight;
        camera.updateProjectionMatrix();
        renderer.setSize(container.clientWidth, container.clientHeight);
    });
    </script>
    </body>
    </html>
    """

    components.html(owl_intro_html, height=370, scrolling=False)

    st.markdown(
        "<div style='text-align:center;color:#A5B4D0;"
        "margin-top:-8px;margin-bottom:12px;'>"
        "Your night operations intelligence platform is ready."
        "</div>",
        unsafe_allow_html=True
    )

    _, enter_col, _ = st.columns([1, 1.5, 1])
    with enter_col:
        if st.button(
            "🦉  ENTER DASHBOARD",
            key="night_owl_enter",
            use_container_width=True
        ):
            st.session_state["night_owl_intro_seen"] = True
            st.rerun()

    st.stop()


# 7. SIDEBAR NAVIGATION
# ============================================================

with st.sidebar:

    st.markdown("""
    <div style="padding: 8px 0 22px 0;">
        <div style="font-size: 2.1rem; color:#A78BFA;">✦</div>
        <div style="
            font-family: Space Grotesk;
            font-size: 1.55rem;
            font-weight: 800;
            color: #F5F5EF;">
            Zippto
        </div>
        <div style="
            color: #A78BFA;
            font-size: 0.80rem;
            font-weight: 800;
            letter-spacing: 3px;">
            NIGHT OWL
        </div>
        <div style="
            color: #A5B4D0;
            font-size: 0.76rem;
            margin-top: 7px;">
            Operations Intelligence
        </div>
    </div>
    """, unsafe_allow_html=True)

    st.divider()

    st.markdown(
        '<div class="section-kicker">WORKSPACE</div>',
        unsafe_allow_html=True
    )

    section = st.radio(
        "Navigate",
        [
            "📊 Executive Overview",
            "🌗 Night vs Day",
            "🏙️ City Economics",
            "👥 Customers & Refunds",
            "🧪 Experiment Analysis"
        ],
        label_visibility="collapsed"
    )

    st.divider()

    st.markdown(
        '<div class="section-kicker">PROJECT SNAPSHOT</div>',
        unsafe_allow_html=True
    )

    st.metric(
        "All-time delivered orders",
        f"{total_delivered:,}"
    )

    st.metric(
        "Launch-period night orders",
        f"{night_count:,}"
    )

    st.metric(
        "Night contribution / order",
        money(night_summary["Contribution per order"])
    )

    st.divider()

    st.caption("Night = 00:00–03:59 IST")


# ============================================================

# ============================================================
# END NIGHT_OWL_3D_INTRO
# ============================================================


# ============================================================
# 8. EXECUTIVE OVERVIEW
# ============================================================

if section == "📊 Executive Overview":

    hero(
        "Night Operations Overview",
        "A complete view of delivery performance, customer behaviour and business profitability.",
        "EXECUTIVE COMMAND CENTER"
    )

    st.markdown(
        '<div class="section-kicker">PERFORMANCE AT A GLANCE</div>',
        unsafe_allow_html=True
    )

    k1, k2, k3, k4 = st.columns(4)

    k1.metric(
        "Total delivered orders",
        f"{total_delivered:,}",
        "Full dataset"
    )

    k2.metric(
        "Night orders",
        f"{night_count:,}",
        "Since launch"
    )

    k3.metric(
        "Night order share",
        f"{safe_divide(night_count, total_launch) * 100:.2f}%",
        "Since launch"
    )

    k4.metric(
        "Night repeat rate",
        f"{repeat_rate:.2f}%",
        "Customer retention"
    )

    st.write("")

    k5, k6, k7, k8 = st.columns(4)

    k5.metric(
        "Night AOV",
        money(night["gmv"].mean())
    )

    k6.metric(
        "Day AOV",
        money(day["gmv"].mean())
    )

    k7.metric(
        "Night on-time rate",
        f"{night_ontime:.2f}%"
    )

    k8.metric(
        "Day on-time rate",
        f"{day_ontime:.2f}%"
    )

    st.write("")

    section_heading(
        "BUSINESS PERFORMANCE",
        "Understand the operation"
    )

    left, right = st.columns(2)

    with left:

        period_data = pd.DataFrame({
            "Period": ["Night", "Day"],
            "Orders": [night_count, day_count]
        })

        fig = px.pie(
            period_data,
            names="Period",
            values="Orders",
            hole=0.70,
            title="Night vs Day Order Mix",
            color="Period",
            color_discrete_map={
                "Night": GOLD,
                "Day": BLUE
            }
        )

        fig.update_traces(
            textposition="outside",
            textinfo="percent+label",
            marker=dict(line=dict(color=BG, width=3))
        )

        st.plotly_chart(
            style_chart(fig, 380),
            use_container_width=True
        )

    with right:

        gmv_plot = city_gmv.melt(
            id_vars="city",
            value_vars=["delivered_gmv", "refund_gmv"],
            var_name="GMV type",
            value_name="Amount"
        )

        fig = px.bar(
            gmv_plot,
            x="city",
            y="Amount",
            color="GMV type",
            barmode="group",
            title="City GMV and Refund Comparison",
            color_discrete_map={
                "delivered_gmv": GREEN,
                "refund_gmv": RED
            },
            labels={
                "city": "City",
                "Amount": "GMV (₹)",
                "GMV type": "Category"
            }
        )

        st.plotly_chart(
            style_chart(fig, 380),
            use_container_width=True
        )

    st.write("")

    section_heading(
        "THE BIG BUSINESS STORY",
        "What the data is telling us"
    )

    col1, col2 = st.columns(2)

    with col1:
        insight(
            "Strong night customer retention",
            f"{repeat_rate:.2f}% of customers who placed a night order "
            "placed at least one more night order. This suggests a "
            "meaningful returning customer base.",
            "success"
        )

        insight(
            "Better night delivery reliability",
            f"Night on-time performance is {night_ontime:.2f}%, "
            f"compared with {day_ontime:.2f}% during the day.",
            "success"
        )

    with col2:
        insight(
            "Night operations are loss-making",
            f"Night contribution is {money(night_summary['Contribution per order'])} "
            f"per order, compared with {money(day_summary['Contribution per order'])} "
            "during the day.",
            "warning"
        )

        insight(
            "Free delivery experiment",
            f"The free-delivery group recorded {experiment_lift:.2f}% "
            "higher delivered night orders per assigned user than the "
            "control group.",
            "normal"
        )

    st.write("")

    st.markdown("""
    <div class="warning-panel">
        <div class="insight-title">EXECUTIVE TAKEAWAY</div>
        <div class="insight-text">
            Night operations demonstrate customer demand and strong delivery
            reliability, but current unit economics are negative. The next
            business priority should be improving night profitability without
            damaging customer experience.
        </div>
    </div>
    """, unsafe_allow_html=True)


# ============================================================
# 9. NIGHT VS DAY
# ============================================================

elif section == "🌗 Night vs Day":

    hero(
        "Night vs Day Performance",
        "Compare demand, delivery reliability and contribution economics.",
        "OPERATIONAL COMPARISON"
    )

    comparison = pd.DataFrame([
        {
            "Metric": "Orders",
            "Night": night_count,
            "Day": day_count
        },
        {
            "Metric": "AOV (₹)",
            "Night": night["gmv"].mean(),
            "Day": day["gmv"].mean()
        },
        {
            "Metric": "On-time rate (%)",
            "Night": night_ontime,
            "Day": day_ontime
        },
        {
            "Metric": "Contribution/order (₹)",
            "Night": night_summary["Contribution per order"],
            "Day": day_summary["Contribution per order"]
        }
    ])

    section_heading(
        "PERFORMANCE COMPARISON",
        "The operating gap"
    )

    st.dataframe(
        comparison,
        use_container_width=True,
        hide_index=True
    )

    st.write("")

    left, right = st.columns(2)

    with left:

        comparison_plot = comparison[
            comparison["Metric"].isin(
                ["AOV (₹)", "On-time rate (%)"]
            )
        ].melt(
            id_vars="Metric",
            var_name="Period",
            value_name="Value"
        )

        fig = px.bar(
            comparison_plot,
            x="Metric",
            y="Value",
            color="Period",
            barmode="group",
            title="AOV and On-Time Performance",
            color_discrete_map={
                "Night": GOLD,
                "Day": BLUE
            }
        )

        st.plotly_chart(
            style_chart(fig),
            use_container_width=True
        )

    with right:

        contribution_data = pd.DataFrame({
            "Period": ["Night", "Day"],
            "Contribution per order": [
                night_summary["Contribution per order"],
                day_summary["Contribution per order"]
            ]
        })

        fig = px.bar(
            contribution_data,
            x="Period",
            y="Contribution per order",
            color="Period",
            title="Contribution per Order",
            color_discrete_map={
                "Night": RED,
                "Day": GREEN
            },
            text_auto=".2f"
        )

        fig.add_hline(
            y=0,
            line_dash="dash",
            line_color=GOLD
        )

        st.plotly_chart(
            style_chart(fig),
            use_container_width=True
        )

    st.write("")

    section_heading(
        "UNIT ECONOMICS",
        "Contribution margin breakdown"
    )

    breakdown = pd.DataFrame([
        {"Period": "Night", **night_summary},
        {"Period": "Day", **day_summary}
    ])

    st.dataframe(
        breakdown.style.format({
            c: "₹{:,.2f}" for c in [
                "Net revenue",
                "Rider cost",
                "Packaging cost",
                "Fixed night cost",
                "Contribution",
                "Contribution per order"
            ]
        }),
        use_container_width=True
    )

    insight(
        "Why does night profitability need attention?",
        "Night operations have better on-time performance, but rider costs, "
        "packaging costs and fixed night-store costs exceed net revenue. "
        "The business should examine order density, store utilization and "
        "delivery cost efficiency.",
        "warning"
    )


# ============================================================
# 10. CITY ECONOMICS
# ============================================================

elif section == "🏙️ City Economics":

    hero(
        "City-wise Business Economics",
        "Discover which cities generate value and where night operations lose money.",
        "GEOGRAPHICAL PERFORMANCE"
    )

    section_heading(
        "CITY REVENUE",
        "Net GMV ranking"
    )

    st.dataframe(
        format_city_table(city_gmv),
        use_container_width=True,
        hide_index=True
    )

    fig = px.bar(
        city_gmv.sort_values("net_gmv"),
        x="net_gmv",
        y="city",
        orientation="h",
        color="net_gmv",
        color_continuous_scale=[
            "#52645B",
            GREEN,
            GOLD
        ],
        title="Net GMV by City",
        labels={
            "net_gmv": "Net GMV (₹)",
            "city": "City"
        },
        text_auto=",.0f"
    )

    fig.update_layout(coloraxis_showscale=False)

    st.plotly_chart(
        style_chart(fig, 390),
        use_container_width=True
    )

    st.write("")

    section_heading(
        "NIGHT UNIT ECONOMICS",
        "Profitability by city"
    )

    city_economics = night_economics.reset_index()

    st.dataframe(
        city_economics.style.format({
            "revenue": "₹{:,.2f}",
            "rider": "₹{:,.2f}",
            "packaging": "₹{:,.2f}",
            "fixed_cost": "₹{:,.2f}",
            "contribution": "₹{:,.2f}",
            "contribution_per_order": "₹{:,.2f}"
        }),
        use_container_width=True,
        hide_index=True
    )

    fig = px.bar(
        city_economics.sort_values(
            "contribution_per_order"
        ),
        x="contribution_per_order",
        y="city",
        orientation="h",
        color="contribution_per_order",
        color_continuous_scale=[
            RED,
            GOLD,
            GREEN
        ],
        title="Night Contribution per Order by City",
        labels={
            "contribution_per_order": "Contribution per Order (₹)",
            "city": "City"
        },
        text_auto=".2f"
    )

    fig.add_vline(
        x=0,
        line_dash="dash",
        line_color=GOLD
    )

    fig.update_layout(coloraxis_showscale=False)

    st.plotly_chart(
        style_chart(fig, 390),
        use_container_width=True
    )

    worst_city = (
        night_economics["contribution_per_order"].idxmin()
    )

    best_city = (
        night_economics["contribution_per_order"].idxmax()
    )

    insight(
        f"Priority city: {worst_city}",
        f"{worst_city} has the weakest night contribution per order "
        f"at {money(night_economics.loc[worst_city, 'contribution_per_order'])}. "
        "This city deserves priority in night-cost optimization.",
        "warning"
    )

    insight(
        f"Relatively strongest city: {best_city}",
        f"{best_city} has the strongest night contribution per order "
        f"at {money(night_economics.loc[best_city, 'contribution_per_order'])}. "
        "Its operating model may provide useful lessons for other cities.",
        "success"
    )


# ============================================================
# 11. CUSTOMERS AND REFUNDS
# ============================================================

elif section == "👥 Customers & Refunds":

    hero(
        "Customer Retention & Refunds",
        "Measure repeat behaviour and compare refund exposure between night and day.",
        "CUSTOMER INTELLIGENCE"
    )

    section_heading(
        "CUSTOMER RETENTION",
        "Night customer behaviour"
    )

    c1, c2, c3 = st.columns(3)

    c1.metric(
        "Night customers",
        f"{night_customers:,}"
    )

    c2.metric(
        "Repeat night customers",
        f"{repeat_customers:,}"
    )

    c3.metric(
        "Night repeat rate",
        f"{repeat_rate:.2f}%"
    )

    customer_segments = pd.DataFrame({
        "Customer type": [
            "Repeat customers",
            "One-time customers"
        ],
        "Customers": [
            repeat_customers,
            night_customers - repeat_customers
        ]
    })

    left, right = st.columns(2)

    with left:

        fig = px.pie(
            customer_segments,
            names="Customer type",
            values="Customers",
            hole=0.70,
            title="Night Customer Segmentation",
            color="Customer type",
            color_discrete_map={
                "Repeat customers": GREEN,
                "One-time customers": BLUE
            }
        )

        fig.update_traces(
            textposition="outside",
            textinfo="percent+label",
            marker=dict(line=dict(color=BG, width=3))
        )

        st.plotly_chart(
            style_chart(fig),
            use_container_width=True
        )

    with right:

        refund_comparison = pd.DataFrame([
            {
                "Period": "Night",
                "Refund rate (%)": night_refund_rate
            },
            {
                "Period": "Day",
                "Refund rate (%)": day_refund_rate
            }
        ])

        fig = px.bar(
            refund_comparison,
            x="Period",
            y="Refund rate (%)",
            color="Period",
            title="Night vs Day Refund Rate",
            color_discrete_map={
                "Night": GOLD,
                "Day": BLUE
            },
            text_auto=".2f"
        )

        st.plotly_chart(
            style_chart(fig),
            use_container_width=True
        )

    st.write("")

    section_heading(
        "REFUND ANALYSIS",
        "Refund rate comparison"
    )

    st.dataframe(
        refund_comparison.style.format({
            "Refund rate (%)": "{:.2f}%"
        }),
        use_container_width=True,
        hide_index=True
    )

    insight(
        "Night refund rate is higher",
        f"Night refund rate is {night_refund_rate:.2f}%, compared "
        f"with {day_refund_rate:.2f}% during the day. This indicates "
        "an additional area to investigate in night operations.",
        "warning" if night_refund_rate > day_refund_rate else "success"
    )


# ============================================================
# 12. EXPERIMENT ANALYSIS
# ============================================================

elif section == "🧪 Experiment Analysis":

    hero(
        "Free Delivery Experiment",
        "Evaluate the association between free delivery assignment and night-order activity.",
        "EXPERIMENT INTELLIGENCE"
    )

    section_heading(
        "EXPERIMENT PERFORMANCE",
        "Delivered night orders per assigned user"
    )

    experiment_display = experiment_summary.reset_index()

    st.dataframe(
        experiment_display.style.format({
            "orders_per_user": "{:.6f}"
        }),
        use_container_width=True,
        hide_index=True
    )

    st.write("")

    c1, c2, c3 = st.columns(3)

    c1.metric(
        "Free delivery group",
        f"{free_rate:.6f}",
        "Orders per assigned user"
    )

    c2.metric(
        "Control group",
        f"{control_rate:.6f}",
        "Orders per assigned user"
    )

    c3.metric(
        "Relative lift",
        f"{experiment_lift:.2f}%",
        "Free delivery vs control"
    )

    st.write("")

    fig = px.bar(
        experiment_display,
        x="experiment_group",
        y="orders_per_user",
        color="experiment_group",
        title="Delivered Night Orders per Assigned User",
        color_discrete_map={
            "free_delivery": GREEN,
            "control": BLUE
        },
        text_auto=".4f",
        labels={
            "experiment_group": "Experiment group",
            "orders_per_user": "Orders per assigned user"
        }
    )

    st.plotly_chart(
        style_chart(fig, 390),
        use_container_width=True
    )

    insight(
        "Positive observed lift",
        f"The free-delivery group recorded {experiment_lift:.2f}% "
        "more delivered night orders per assigned user than the control group.",
        "success"
    )

    st.info(
        "Metric definition: delivered night orders divided by all users "
        "assigned to each experiment group. Cancelled orders and separate "
        "refund rows are excluded. This descriptive lift alone does not "
        "establish statistical significance or prove causation."
    )


# ============================================================
# 13. FOOTER
# ============================================================

st.divider()

st.markdown("""
<div class="footer">
    <strong style="color:#A78BFA; font-size:1rem;">
        Zippto · Night Owl
    </strong>
    <br>
    Operations Intelligence Dashboard
    <br>
    Built with Python · Pandas · SQLite · Streamlit · Plotly
</div>
""", unsafe_allow_html=True)
