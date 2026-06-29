import os
import pandas as pd
import streamlit as st
import plotly.express as px
import plotly.graph_objects as go

# --------------------------------------------------------
# PAGE SETUP
# --------------------------------------------------------
st.set_page_config(
    page_title="Customer RFM Analytics Portal",
    layout="wide",
    initial_sidebar_state="expanded"
)

# Set base paths
BASE_DIR = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
RAW_DATA_PATH = os.path.join(BASE_DIR, "data", "raw", "customers.csv")
PROCESSED_DATA_PATH = os.path.join(BASE_DIR, "data", "processed", "rfm_segmented_customers.csv")

# --------------------------------------------------------
# DATA LOADING FUNCTION
# --------------------------------------------------------
@st.cache_data
def load_data():
    if not os.path.exists(RAW_DATA_PATH) or not os.path.exists(PROCESSED_DATA_PATH):
        return None
    
    # Load datasets
    df_raw_cust = pd.read_csv(RAW_DATA_PATH)
    df_rfm = pd.read_csv(PROCESSED_DATA_PATH)
    
    # Merge datasets on CustomerID
    df_merged = pd.merge(df_rfm, df_raw_cust, on="CustomerID", how="inner")
    return df_merged

df = load_data()

st.markdown("""
    <div style="border-bottom: 2px solid #e2e8f0; padding-bottom: 20px; margin-bottom: 30px;">
        <h1 style="color: #000000; margin: 0; font-family: 'Inter', sans-serif; font-size: 2.2rem; font-weight: 700; letter-spacing: -0.02em; text-transform: uppercase;">Customer Segmentation Portal</h1>
        <p style="color: #475569; margin: 5px 0 0 0; font-size: 0.95rem; font-weight: 500; letter-spacing: 0.05em; text-transform: uppercase;">Advanced RFM (Recency, Frequency, Monetary) Analytical Engine</p>
    </div>
""", unsafe_allow_html=True)

if df is None:
    st.error("Data files not found! Please run the data generation and analysis scripts first:")
    st.code("python scripts/data_generation.py\npython scripts/run_analysis.py")
    st.stop()

# --------------------------------------------------------
# SIDEBAR FILTERS
# --------------------------------------------------------
st.sidebar.markdown("## Segmentation Filters")

# Country filter
all_countries = sorted(df["Country"].unique().tolist())
selected_countries = st.sidebar.multiselect("Select Countries", all_countries, default=all_countries)

# Customer Segment filter
all_segments = sorted(df["Customer_Segment"].unique().tolist())
selected_segments = st.sidebar.multiselect("Select Customer Segments", all_segments, default=all_segments)

# Total Spent slider filter
min_spend = float(df["Total_Spent"].min())
max_spend = float(df["Total_Spent"].max())
spend_range = st.sidebar.slider("Monetary Value Range ($)", min_spend, max_spend, (min_spend, max_spend))

# Filter dataframe
filtered_df = df[
    (df["Country"].isin(selected_countries)) &
    (df["Customer_Segment"].isin(selected_segments)) &
    (df["Total_Spent"] >= spend_range[0]) &
    (df["Total_Spent"] <= spend_range[1])
]

# --------------------------------------------------------
# KPI METRICS
# --------------------------------------------------------
col1, col2, col3, col4 = st.columns(4)

total_cust = len(filtered_df)
total_rev = filtered_df["Total_Spent"].sum()
avg_orders = filtered_df["Total_Orders"].mean() if total_cust > 0 else 0
avg_recency = filtered_df["Days_Since_Last_Purchase"].mean() if total_cust > 0 else 0

with col1:
    st.markdown(f"""
        <div style="background-color: #1e293b; padding: 20px; border-radius: 12px; border-left: 5px solid #3b82f6; box-shadow: 0 4px 6px rgba(0,0,0,0.15);">
            <div style="color: #94a3b8; font-size: 0.85rem; font-weight: 600; text-transform: uppercase;">Total Customers</div>
            <div style="color: #f8fafc; font-size: 2rem; font-weight: 700; margin-top: 5px;">{total_cust:,}</div>
        </div>
    """, unsafe_allow_html=True)

with col2:
    st.markdown(f"""
        <div style="background-color: #1e293b; padding: 20px; border-radius: 12px; border-left: 5px solid #10b981; box-shadow: 0 4px 6px rgba(0,0,0,0.15);">
            <div style="color: #94a3b8; font-size: 0.85rem; font-weight: 600; text-transform: uppercase;">Total Revenue</div>
            <div style="color: #f8fafc; font-size: 2rem; font-weight: 700; margin-top: 5px;">${total_rev:,.2f}</div>
        </div>
    """, unsafe_allow_html=True)

with col3:
    st.markdown(f"""
        <div style="background-color: #1e293b; padding: 20px; border-radius: 12px; border-left: 5px solid #f59e0b; box-shadow: 0 4px 6px rgba(0,0,0,0.15);">
            <div style="color: #94a3b8; font-size: 0.85rem; font-weight: 600; text-transform: uppercase;">Avg Frequency (Orders)</div>
            <div style="color: #f8fafc; font-size: 2rem; font-weight: 700; margin-top: 5px;">{avg_orders:.2f}</div>
        </div>
    """, unsafe_allow_html=True)

with col4:
    st.markdown(f"""
        <div style="background-color: #1e293b; padding: 20px; border-radius: 12px; border-left: 5px solid #ec4899; box-shadow: 0 4px 6px rgba(0,0,0,0.15);">
            <div style="color: #94a3b8; font-size: 0.85rem; font-weight: 600; text-transform: uppercase;">Avg Recency (Days)</div>
            <div style="color: #f8fafc; font-size: 2rem; font-weight: 700; margin-top: 5px;">{avg_recency:.1f}</div>
        </div>
    """, unsafe_allow_html=True)

st.write("")

# --------------------------------------------------------
# CHARTS ROW
# --------------------------------------------------------
chart_col1, chart_col2 = st.columns(2)

with chart_col1:
    st.markdown("### Customer Segments Distribution")
    if not filtered_df.empty:
        segment_counts = filtered_df["Customer_Segment"].value_counts().reset_index()
        segment_counts.columns = ["Segment", "Count"]
        
        fig_bar = px.bar(
            segment_counts,
            x="Count",
            y="Segment",
            orientation="h",
            color="Segment",
            color_discrete_sequence=px.colors.qualitative.Pastel,
            text_auto=True
        )
        fig_bar.update_layout(
            paper_bgcolor='rgba(0,0,0,0)',
            plot_bgcolor='rgba(0,0,0,0)',
            yaxis={'categoryorder':'total ascending'},
            showlegend=False,
            height=350,
            margin=dict(l=10, r=10, t=10, b=10)
        )
        st.plotly_chart(fig_bar, use_container_width=True)
    else:
        st.warning("No data matches the selected filters.")

with chart_col2:
    st.markdown("### Revenue Contribution by Country")
    if not filtered_df.empty:
        country_revenue = filtered_df.groupby("Country")["Total_Spent"].sum().reset_index()
        
        fig_pie = px.pie(
            country_revenue,
            values="Total_Spent",
            names="Country",
            color_discrete_sequence=px.colors.qualitative.Safe,
            hole=0.4
        )
        fig_pie.update_layout(
            paper_bgcolor='rgba(0,0,0,0)',
            height=350,
            margin=dict(l=10, r=10, t=10, b=10)
        )
        fig_pie.update_traces(textinfo='percent+label')
        st.plotly_chart(fig_pie, use_container_width=True)
    else:
        st.warning("No data matches the selected filters.")

# --------------------------------------------------------
# RFM 3D/2D SCATTER SCENARIOS
# --------------------------------------------------------
st.markdown("### RFM Distribution (Frequency vs Recency vs Spending)")
if not filtered_df.empty:
    fig_scatter = px.scatter(
        filtered_df,
        x="Days_Since_Last_Purchase",
        y="Total_Spent",
        size="Total_Orders",
        color="Customer_Segment",
        hover_name="CustomerName",
        labels={
            "Days_Since_Last_Purchase": "Recency (Days Since Last Purchase)",
            "Total_Spent": "Monetary (Total Spent in $)",
            "Total_Orders": "Frequency (Total Orders)"
        },
        color_discrete_sequence=px.colors.qualitative.Bold
    )
    fig_scatter.update_layout(
        paper_bgcolor='rgba(0,0,0,0)',
        plot_bgcolor='rgba(0,0,0,0)',
        height=450,
        margin=dict(l=10, r=10, t=20, b=10)
    )
    st.plotly_chart(fig_scatter, use_container_width=True)

# --------------------------------------------------------
# DATA TABLE & DOWNLOADS
# --------------------------------------------------------
st.markdown("### Customer Profile Directory")
if not filtered_df.empty:
    display_df = filtered_df[[
        "CustomerID", "CustomerName", "Country", "JoinDate",
        "Days_Since_Last_Purchase", "Total_Orders", "Total_Spent",
        "RFM_Cell_ID", "Customer_Segment"
    ]].rename(columns={
        "Days_Since_Last_Purchase": "Recency (Days)",
        "Total_Orders": "Frequency",
        "Total_Spent": "Monetary ($)",
        "RFM_Cell_ID": "RFM Code",
        "Customer_Segment": "Segment"
    })
    
    st.dataframe(
        display_df,
        use_container_width=True,
        hide_index=True
    )
    
    # Download Button
    csv = display_df.to_csv(index=False).encode('utf-8')
    st.download_button(
        label="Export Segments to CSV",
        data=csv,
        file_name="segmented_customers_export.csv",
        mime="text/csv"
    )
else:
    st.info("Filter selection yielded zero results.")
