import plotly.express as px
import plotly.graph_objects as go
import pandas as pd

# THEME

PALETTE = [
    "#2DD4BF", "#0F766E", "#14B8A6", "#0D9488",
    "#F59E0B", "#EF4444", "#8B5CF6", "#F97316"
]

LAYOUT_DEFAULTS = dict(
    paper_bgcolor="rgba(0,0,0,0)",
    plot_bgcolor="rgba(0,0,0,0)",
    font=dict(family="Inter, sans-serif", color="#CBD5E1"),
    margin=dict(l=20, r=20, t=40, b=20),
    legend=dict(bgcolor="rgba(0,0,0,0)"),
)

def _apply_theme(fig):
    fig.update_layout(**LAYOUT_DEFAULTS)
    fig.update_xaxes(showgrid=False, color="#94A3B8")
    fig.update_yaxes(gridcolor="#1E293B", color="#94A3B8")
    return fig

def _empty_fig(message="No data available"):
    fig = go.Figure()
    fig.add_annotation(text=message, x=0.5, y=0.5, showarrow=False,
                       font=dict(size=16, color="#94A3B8"))
    fig.update_layout(**LAYOUT_DEFAULTS)
    return fig

def bar_visits_by_department(df: pd.DataFrame):
    if df.empty:
        return _empty_fig("No data")
    fig = px.bar(
        df, x="department_name", y="visits",
        color="department_name",
        color_discrete_sequence=PALETTE,
        title="Visits by Department",
        labels={"department_name": "Department", "visits": "Total Visits"},
        text="visits",
    )
    fig.update_traces(textposition="outside", marker_line_width=0)
    fig.update_layout(showlegend=False)
    return _apply_theme(fig)

def bar_revenue_by_department(df: pd.DataFrame):
    if df.empty:
        return _empty_fig("No data")
    fig = px.bar(
        df, x="revenue", y="department_name",
        orientation="h",
        color="department_name",
        color_discrete_sequence=PALETTE,
        title="Revenue by Department (₦)",
        labels={"department_name": "Department", "revenue": "Revenue (₦)"},
        text="revenue",
    )
    fig.update_traces(texttemplate="₦%{text:.0f}", textposition="outside", marker_line_width=0)
    fig.update_layout(showlegend=False)
    return _apply_theme(fig)

def line_monthly_visits(df: pd.DataFrame):
    if df.empty:
        return _empty_fig("No data")
    fig = go.Figure()
    fig.add_trace(go.Scatter(
        x=df["period"], y=df["visits"],
        mode="lines+markers",
        name="Visits",
        line=dict(color="#2DD4BF", width=2.5),
        marker=dict(size=7, color="#2DD4BF"),
        fill="tozeroy",
        fillcolor="rgba(45, 212, 191, 0.12)",
    ))
    fig.update_layout(
        title="Monthly Visits Trend",
        xaxis_title="Month",
        yaxis_title="Visits",
        **LAYOUT_DEFAULTS,
    )
    fig.update_xaxes(tickangle=-45, showgrid=False, color="#94A3B8")
    fig.update_yaxes(gridcolor="#1E293B", color="#94A3B8")
    return fig

def line_monthly_wait(df: pd.DataFrame):
    if df.empty:
        return _empty_fig("No data")
    fig = go.Figure()
    fig.add_trace(go.Scatter(
        x=df["period"], y=df["avg_wait"],
        mode="lines+markers",
        name="Avg Wait (mins)",
        line=dict(color="#FF9900", width=2.5),
        marker=dict(size=7, color="#FF9900"),
        fill="tozeroy",
        fillcolor="rgba(255, 153, 11, 0.10)",
    ))
    fig.update_layout(
        title="Monthly Avg. Wait Time (mins)",
        xaxis_title="Month",
        yaxis_title="Wait Time (mins)",
        **LAYOUT_DEFAULTS,
    )
    fig.update_xaxes(tickangle=-45, showgrid=False, color="#94A3B8")
    fig.update_yaxes(gridcolor="#1E293B", color="#94A3B8")
    return fig

def pie_status_distribution(df: pd.DataFrame):
    if df.empty:
        return _empty_fig("No data")
    fig = px.pie(
        df, names="status", values="count",
        color_discrete_sequence=PALETTE,
        title="Visit Status Distribution",
        hole=0.45,
    )
    fig.update_traces(textinfo="percent+label", pull=[0.03] * len(df))
    return _apply_theme(fig)

def bar_age_groups(df: pd.DataFrame):
    if df.empty:
        return _empty_fig("No data")
    ORDER = ["0-17 (Child)", "18-34 (Young Adult)", "35-54 (Adult)", "55-69 (Senior)", "70+ (Elderly)"]
    df["age_group"] = pd.Categorical(df["age_group"], categories=ORDER, ordered=True)
    df = df.sort_values("age_group")
    fig = px.bar(
        df, x="age_group", y="Visits",
        color="age_group",
        color_discrete_sequence=PALETTE,
        title="Visits by Age Group",
        labels={"age_group": "Age Group", "visits": "Visits"},
        text="visits",
    )
    fig.update_traces(textposition="outside", marker_line_width=0)
    fig.update_layout(showlegend=False)
    return _apply_theme(fig)

def donut_gender(df: pd.DataFrame):
    if df.empty:
        return _empty_fig("No data")
    fig = px.pie(
        df, names="gender", values="visits",
        color_discrete_sequence=["#0EA5E9", "#EC4899"],
        title="Gender Split",
        hole=0.55,
    )
    fig.update_traces(textinfo="percent+label")
    return _apply_theme(fig)

def heatmap_wait_time(df: pd.DataFrame):
    if df.empty:
        return _empty_fig("No data")
    DAY_ORDER = ["Monday", "Tuesday", "Wednesday", "Thursday", "Friday", "Saturday", "Sunday"]
    pivot = df.pivot_table(index="department_name", columns="weekday_name", values="avg_wait", aggfunc="mean")
    pivot = pivot.reindex(columns=[d for d in DAY_ORDER if d in pivot.columns])
    fig = px.imshow(
        pivot,
        color_continuous_scale="Blues",
        title="Avg Wait Time Heatmap (mins) - Dept * Weekday",
        labels=dict(color="Avg Wait (mins)"),
        aspect="auto",
    )
    fig.update_layout(**LAYOUT_DEFAULTS)
    return fig

def bar_top_doctors(df: pd.DataFrame):
    if df.empty:
        return _empty_fig("No data")
    fig = px.bar(
        df, x="visits", y="doctor_name",
        orientation="h",
        color="department_name",
        color_discrete_sequence=PALETTE,
        title="Top Doctors by Visits",
        labels={"doctor_name": "Doctor", "visits": "Visits"},
        text="visits",
    )
    fig.update_traces(textposition="outside", marker_line_width=0)
    return _apply_theme(fig)

def bar_top_diagnosis(df: pd.DataFrame):
    if df.empty:
        return _empty_fig("No data")
    fig = px.bar(
        df, x="count", y="diagnosis",
        orientation="h",
        color_discrete_sequence=["#10B981"],
        title="Top Diagnosis",
        labels={"diagnosis": "Diagnosis", "count": "Count"},
        text="count",
    )
    fig.update_traces(textposition="outside", marker_line_width=0)
    fig.update_layout(showlegend=False)
    return _apply_theme(fig)

def bar_city_visits(df: pd.DataFrame):
    if df.empty:
        return _empty_fig("No data")
    fig = px.bar(
        df, x="city", y="visits",
        color="city",
        color_discrete_sequence=PALETTE,
        title="Visits by City",
        labels={"city": "City", "visits": "Visits"},
        text="visits",
    )
    fig.update_traces(textposition="outside", marker_line_width=0)
    fig.update_layout(showlegend=False)
    return _apply_theme(fig)