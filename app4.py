"""
COVID-19 Vaccine Distribution Dashboard
Final Professional Version | Light Theme | Perfect Readability
"""

import pandas as pd
import plotly.express as px
import streamlit as st

# Page configuration
st.set_page_config(
    page_title="COVID-19 Vaccine Distribution Dashboard",
    page_icon="chart_with_upwards_trend",
    layout="wide",
    initial_sidebar_state="expanded",
)

# Complete CSS – including dark hover tooltip with white text
st.markdown(
    """
<style>
/* Main app */
.stApp {background-color: #FFFFFF !important; color: #000000 !important;}

/* All headings */
h1, h2, h3, h4, h5, h6 {color: #000000 !important; font-weight: 600 !important;}

/* Metric cards */
.metric-card {
    background: #F9FAFB; border-radius: 14px; padding: 24px 20px; margin: 10px 5px;
    text-align: center; box-shadow: 0 6px 16px rgba(0,0,0,0.1); border: 1px solid #E5E7EB;
}
.metric-card h3 {font-size: 1rem; color: #1F2937; margin-bottom: 8px;}
.metric-card p   {font-size: 2rem; font-weight: 700; color: #111827; margin: 0;}
.metric-card span{font-size: 0.9rem; color: #6B7280;}

/* Plotly text */
.js-plotly-plot .plotly text {fill: #000000 !important; font-weight: 500 !important;}

/* All widget text */
.stSelectbox > div > div,
.stMultiSelect > div > div,
.stSlider > div > div,
.stTextInput > div > div > input,
.stDateInput > div > div > input {color: #000000 !important;}

/* Radio button labels – now 100% black */
.stRadio > div[role="radiogroup"] label {color: #000000 !important; font-weight: 500 !important;}
.stRadio > div[role="radiogroup"] > label > div:first-child {
    background-color: #000000 !important;
}
.stRadio > div[role="radiogroup"] > label[data-checked="true"] > div:first-child {
    background-color: #DC2626 !important; border-color: #DC2626 !important;
}

/* Selectbox dropdown */
div[data-baseweb="select"] > div,
div[data-baseweb="select"] ul,
div[data-baseweb="select"] li {background-color: #FFFFFF !important; color: #000000 !important;}

/* Tabs */
.stTabs [data-baseweb="tab"] {color: #374151 !important; font-weight: 600;}
.stTabs [data-baseweb="tab"]:hover {color: #DC2626 !important;}
.stTabs [data-baseweb="tab"].is-active {color: #DC2626 !important; border-bottom: 4px solid #DC2626;}

/* Sidebar */
section[data-testid="stSidebar"] {background-color: #F3F4F6;}

/* CRITICAL: Dark hover tooltip with white text on choropleth map */
.plotly .hoverlayer text {
    fill: #FFFFFF !important;
    font-weight: 600 !important;
}
.plotly .hoverlayer .hovertext {
    background-color: rgba(0, 0, 0, 0.85) !important;
    border-radius: 6px !important;
    padding: 8px !important;
    box-shadow: 0 4px 12px rgba(0,0,0,0.3) !important;
}
</style>
""",
    unsafe_allow_html=True,
)

# Load data
@st.cache_data
def load_data():
    df = pd.read_csv("/Users/domo/Library/Mobile Documents/com~apple~CloudDocs/Desktop/University/Master/Semester 3/Courses/Data Analytics/code/II/project/M5/Individual/WHO-COVID-19-global-data.csv")
    df["Date_reported"] = pd.to_datetime(df["Date_reported"])
    df[["New_cases", "Cumulative_cases", "New_deaths", "Cumulative_deaths"]] = df[
        ["New_cases", "Cumulative_cases", "New_deaths", "Cumulative_deaths"]
    ].fillna(0)
    return df

df = load_data()

# Header
st.title("COVID-19 Vaccine Distribution Dashboard")
st.markdown("**Professional role:** Vaccine Distribution Analyst")
st.markdown("**Stakeholders:** Logistics planners and public health officials")
st.markdown("Evidence-based prioritization of vaccine allocation using WHO global case data.")

# Metrics
latest_date = df["Date_reported"].max()
latest = df[df["Date_reported"] == latest_date]
total_cases = latest["Cumulative_cases"].sum()
total_deaths = latest["Cumulative_deaths"].sum()

def metric_card(title: str, value: str, subtitle: str = ""):
    st.markdown(f'<div class="metric-card"><h3>{title}</h3><p>{value}</p><span>{subtitle}</span></div>', unsafe_allow_html=True)

c1, c2, c3, c4 = st.columns(4)
with c1: metric_card("Total Cases", f"{total_cases/1e6:,.1f}M", f"As of {latest_date.strftime('%d %b %Y')}")
with c2: metric_card("Total Deaths", f"{total_deaths/1e6:,.1f}M", f"As of {latest_date.strftime('%d %b %Y')}")
with c3: metric_card("Countries Reported", str(df["Country"].nunique()))
with c4: metric_card("Latest Report", latest_date.strftime("%d %B %Y"))

st.divider()

# Tabs
tab1, tab2, tab3, tab4 = st.tabs(
    ["Global Demand Trend", "Regional Trajectories", "Top Countries", "Geographic Distribution"]
)

with tab1:
    st.subheader("Global Daily New Cases (Proxy for Vaccine Demand)")
    daily = df.groupby("Date_reported")["New_cases"].sum().reset_index()
    daily["Cases (Millions)"] = daily["New_cases"] / 1e6
    fig = px.line(daily, x="Date_reported", y="Cases (Millions)", color_discrete_sequence=["#DC2626"])
    fig.update_traces(line_width=3)
    fig.update_layout(height=520, plot_bgcolor="white", paper_bgcolor="white")
    st.plotly_chart(fig, use_container_width=True)

with tab2:
    st.subheader("Regional Case Trajectories (Ordered by Peak Date)")
    region_data = df.groupby(["Date_reported", "WHO_region"])["New_cases"].sum().reset_index()
    peaks = region_data.loc[region_data.groupby("WHO_region")["New_cases"].idxmax()]
    ordered_regions = peaks.sort_values("Date_reported")["WHO_region"].tolist()
    selected = st.multiselect("Select WHO regions:", ordered_regions, default=ordered_regions[:6])
    cols = st.columns(2)
    for i, region in enumerate([r for r in ordered_regions if r in selected]):
        with cols[i % 2]:
            data = region_data[region_data["WHO_region"] == region].copy()
            data["Cases (Millions)"] = data["New_cases"] / 1e6
            fig = px.line(data, x="Date_reported", y="Cases (Millions)", title=region,
                          color_discrete_sequence=["#DC2626"])
            fig.update_layout(height=340, margin=dict(t=60), showlegend=False,
                              plot_bgcolor="white", paper_bgcolor="white")
            st.plotly_chart(fig, use_container_width=True)

with tab3:
    st.subheader("Top Countries by Cumulative Cases")
    n = st.slider("Number of countries:", 5, 25, 15)
    top = latest.nlargest(n, "Cumulative_cases")[["Country", "Cumulative_cases"]].copy()
    top["Cases (Millions)"] = top["Cumulative_cases"] / 1e6
    fig = px.bar(top.sort_values("Cumulative_cases"), x="Cases (Millions)", y="Country", orientation="h",
                 color="Cumulative_cases",
                 color_continuous_scale=["#FEF3F2", "#FCA5A5", "#F87171", "#EF4444", "#DC2626", "#991B1B"],
                 title=f"Top {n} Countries – {latest_date.strftime('%d %b %Y')}")
    fig.update_traces(texttemplate="%{x:.1f}M", textposition="outside")
    fig.update_layout(height=600, plot_bgcolor="white", paper_bgcolor="white", coloraxis_showscale=False)
    st.plotly_chart(fig, use_container_width=True)

with tab4:
    st.subheader("Geographic Distribution of Cumulative Cases")
    
    option = st.radio(
        "Time period:",
        ["Entire period", "By year", "Custom range"],
        horizontal=True,
        key="map_period"
    )

    if option == "Entire period":
        map_data = latest
    elif option == "By year":
        year = st.selectbox("Year:", sorted(df["Date_reported"].dt.year.unique()))
        year_data = df[df["Date_reported"].dt.year == year]
        map_data = year_data[year_data["Date_reported"] == year_data["Date_reported"].max()]
    else:
        start, end = st.date_input("Date range:", [df["Date_reported"].min().date(), df["Date_reported"].max().date()])
        filtered = df[(df["Date_reported"] >= pd.to_datetime(start)) & (df["Date_reported"] <= pd.to_datetime(end))]
        map_data = filtered[filtered["Date_reported"] == filtered["Date_reported"].max()]

    display_date = map_data["Date_reported"].iloc[0].strftime("%d %B %Y")
    
    fig = px.choropleth(
        map_data,
        locations="Country",
        locationmode="country names",
        color="Cumulative_cases",
        color_continuous_scale=["#FEF3F2", "#FCA5A5", "#F87171", "#EF4444", "#DC2626", "#991B1B"],
        title=f"Cumulative Cases Worldwide – {display_date}",
        hover_name="Country",
        hover_data={"Cumulative_cases": ":,.0f", "Country": False}
    )
    
    # Final layout – ensures perfect contrast
    fig.update_layout(
        height=620,
        plot_bgcolor="white",
        paper_bgcolor="white",
        hoverlabel=dict(bgcolor="rgba(0,0,0,0.85)", font_size=14, font_family="Arial")
    )
    
    st.plotly_chart(fig, use_container_width=True)
    st.info("Countries in dark red represent highest priority for vaccine allocation.")

