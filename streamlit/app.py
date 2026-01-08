import streamlit as st
import pandas as pd
import plotly.express as px
import plotly.graph_objects as go
import os

# --- PAGE CONFIGURATION ---
st.set_page_config(
    page_title="NYC Traffic Safety Analytics",
    page_icon="🚦",
    layout="wide",
    initial_sidebar_state="expanded",
)

# --- CUSTOM CSS FOR PREMIUM LOOK ---
st.markdown("""
    <style>
    .main {
        background-color: #f8f9fa;
    }
    .stMetric {
        background-color: #ffffff;
        padding: 20px;
        border-radius: 15px;
        box-shadow: 0 4px 6px rgba(0,0,0,0.05);
        border: 1px solid #eee;
    }
    div[data-testid="stExpander"] {
        border-radius: 15px;
        border: none;
        box-shadow: 0 2px 4px rgba(0,0,0,0.05);
    }
    .stTabs [data-baseweb="tab-list"] {
        gap: 24px;
    }
    .stTabs [data-baseweb="tab"] {
        height: 50px;
        white-space: pre-wrap;
        background-color: #fff;
        border-radius: 10px 10px 0px 0px;
        gap: 1px;
        padding-top: 10px;
        padding-bottom: 10px;
    }
    </style>
    """, unsafe_allow_html=True)

# --- DATA LOADING ---
@st.cache_data
def load_data():
    path = 'data/processed/collisions_cleaned.parquet'
    if os.path.exists(path):
        df = pd.read_parquet(path)
        # Ensure boroughs are capitalized and cleaned
        df['borough'] = df['borough'].str.upper().replace('UNKNOWN', 'UNSPECIFIED')
        return df
    return None

df = load_data()

if df is None:
    st.error("🚨 **Data Not Found!** Please run `src/data_loader.py` and `src/preprocessing.py` first.")
    st.stop()

# --- SIDEBAR: ADVANCED FILTERS ---
with st.sidebar:
    st.image("https://upload.wikimedia.org/wikipedia/commons/thumb/3/36/Vision_Zero_logo.svg/1200px-Vision_Zero_logo.svg.png", width=200)
    st.title("Control Panel")
    
    st.markdown("---")
    boroughs = st.multiselect("Borough Context", options=sorted(df['borough'].unique()), default=df['borough'].unique())
    years = st.slider("Timeline", int(df['year'].min()), int(df['year'].max()), (2023, int(df['year'].max())))
    
    with st.expander("Advanced Safety Filters"):
        factors = st.multiselect("Contributing Factors", options=df['contributing_factor_vehicle_1'].dropna().unique())
        min_severity = st.number_input("Min Severity Score (0-100)", 0, 100, 0)

# Filter Dataset
mask = (df['borough'].isin(boroughs)) & (df['year'].between(years[0], years[1]))
if factors:
    mask &= df['contributing_factor_vehicle_1'].isin(factors)
mask &= (df['severity_score'] >= min_severity)

filtered_df = df[mask]

# --- HEADER SECTION ---
st.title("🚦 NYC Traffic Safety & Spatio-Temporal Analytics")
st.markdown(f"""
    **Analyzing {len(filtered_df):,} Police-Reported Collisions** | Vision Zero Strategy Hub
    *Context: Data from {years[0]} to {years[1]} across {", ".join(boroughs)}*
""")

# --- KPI STRIP ---
k1, k2, k3, k4 = st.columns(4)
with k1:
    st.metric("Total Crashes", f"{len(filtered_df):,}", help="Total number of reported incidents in selected period.")
with k2:
    st.metric("Injuries", f"{int(filtered_df['number_of_persons_injured'].sum()):,}", delta=None, delta_color="inverse")
with k3:
    st.metric("Fatalities", f"{int(filtered_df['number_of_persons_killed'].sum()):,}", delta=None, delta_color="inverse")
with k4:
    avg_severity = filtered_df['severity_score'].mean()
    st.metric("Avg Severity", f"{avg_severity:.2f}", help="Weighted score: 10 per death, 1 per injury.")

# --- TABS: THE TWO-LAYER PHILOSOPHY ---
tab_public, tab_expert, tab_inequality = st.tabs([
    "📍 Public Safety Overview (Layman)", 
    "🔬 Risk & Spatio-Temporal (Expert)", 
    "⚖️ Location Inequality Lens"
])

# --- TAB 1: LAYMAN VIEW ---
with tab_public:
    st.subheader("Community Safety Pulse")
    col_a, col_b = st.columns([1, 1])
    
    with col_a:
        st.markdown("**Which Boroughs have the highest volume?**")
        vol_data = filtered_df['borough'].value_counts().reset_index()
        fig_vol = px.bar(vol_data, x='borough', y='count', color='borough',
                         color_discrete_sequence=px.colors.sequential.Tealgrn_r,
                         labels={'borough':'Borough', 'count':'Incidents'})
        fig_vol.update_layout(showlegend=False, margin=dict(t=20, b=20, l=20, r=20))
        st.plotly_chart(fig_vol, use_container_width=True)

    with col_b:
        st.markdown("**When is the most dangerous time to be on the road?**")
        hourly = filtered_df.groupby('hour').size().reset_index(name='count')
        fig_hour = px.area(hourly, x='hour', y='count', color_discrete_sequence=['#FF4B4B'])
        fig_hour.update_layout(margin=dict(t=20, b=20, l=20, r=20))
        st.plotly_chart(fig_hour, use_container_width=True)

    st.info("💡 **Layman Insight:** Crash volume peaks during morning and evening rush hours, but raw volume doesn't always equal lethality. Check the 'Expert' tab for severity analysis.")

# --- TAB 2: EXPERT VIEW ---
with tab_expert:
    st.subheader("High-Fidelity Risk Corelation")
    
    col_x, col_y = st.columns([2, 1])
    
    with col_x:
        st.markdown("**Geospatial Severity Hotspots**")
        # Optimization: Map only significant crashes or sample for speed
        map_df = filtered_df[filtered_df['severity_score'] > 0]
        fig_map = px.scatter_mapbox(map_df, lat="latitude", lon="longitude", 
                                    color="severity_score", size="severity_score",
                                    color_continuous_scale="Reds", size_max=12, zoom=10,
                                    mapbox_style="carto-positron",
                                    hover_data=['crash_date', 'contributing_factor_vehicle_1'])
        fig_map.update_layout(margin=dict(t=0, b=0, l=0, r=0), height=500)
        st.plotly_chart(fig_map, use_container_width=True)

    with col_y:
        st.markdown("**Spatio-Temporal Matrix**")
        pivot = filtered_df.pivot_table(index='day_of_week', columns='hour', values='severity_score', aggfunc='mean')
        days_order = ['Monday', 'Tuesday', 'Wednesday', 'Thursday', 'Friday', 'Saturday', 'Sunday']
        pivot = pivot.reindex(days_order)
        fig_heat = px.imshow(pivot, color_continuous_scale="YlOrRd", labels=dict(x="Hour", y="Day", color="Avg Risk"))
        fig_heat.update_layout(margin=dict(t=20, b=20, l=20, r=20))
        st.plotly_chart(fig_heat, use_container_width=True)

    st.warning("🧐 **Analyst Observation:** Note the high-severity cluster between 11 PM and 3 AM on weekends. Despite lower traffic volume, the 'Weighted Impact Score' indicates higher lethality per incident.")

# --- TAB 3: INEQUALITY LENS ---
with tab_inequality:
    st.subheader("Traffic Safety Equity Analysis")
    st.markdown("Comparing safety outcomes across different urban environments.")
    
    # Calculate Severity per Incident by Borough
    equity_data = filtered_df.groupby('borough').agg({
        'severity_score': 'mean',
        'number_of_persons_killed': 'sum',
        'number_of_pedestrians_injured': 'sum',
        'number_of_cyclist_injured': 'sum'
    }).reset_index().rename(columns={'severity_score': 'Avg_Severity'})
    
    c1, c2 = st.columns(2)
    
    with c1:
        st.markdown("**Vulnerable Road User Exposure (Pedestrians/Cyclists)**")
        vr_data = pd.melt(equity_data, id_vars=['borough'], value_vars=['number_of_pedestrians_injured', 'number_of_cyclist_injured'])
        fig_equ = px.bar(vr_data, x='borough', y='value', color='variable', barmode='group',
                         labels={'value':'Injuries', 'variable':'User Type'},
                         color_discrete_map={'number_of_pedestrians_injured': '#FFA15A', 'number_of_cyclist_injured': '#19D3F3'})
        st.plotly_chart(fig_equ, use_container_width=True)

    with c2:
        st.markdown("**Borough Lethality Index (Deaths per Incident)**")
        equity_data['Death_Rate'] = (equity_data['number_of_persons_killed'] / filtered_df.groupby('borough').size().values) * 100
        fig_death = px.scatter(equity_data, x='borough', y='Death_Rate', size='Death_Rate', color='borough',
                               title="Lethality Percentage (%)")
        st.plotly_chart(fig_death, use_container_width=True)

    st.markdown("""
        ### ⚖️ Equity Commentary
        - **Infrastructure Gaps**: High pedestrian injury rates in specific boroughs often correlate with a lack of dedicated 'LPI' (Leading Pedestrian Intervals).
        - **Exposure vs. Safety**: While Manhattan has high volume, its fatality-per-crash rate is often lower than peripheral boroughs, indicating effective but localized calming measures.
    """)

# --- FOOTER ---
st.markdown("---")
st.markdown("🚀 *Project built for NYC Traffic Safety & Spatio-Temporal Analysis Portfolio.*")
