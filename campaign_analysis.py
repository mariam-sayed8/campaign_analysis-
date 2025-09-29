import pandas as pd
import streamlit as st
import plotly.express as px
import plotly.figure_factory as ff

# =========================
# 1. Load Data
# =========================
@st.cache_data
def load_data():
    df = pd.read_csv("marketing_campaign_processed.csv", parse_dates=['Date'])
    return df

# =========================
# 2. KPI Calculation
# =========================
def calculate_kpis(df):
    total_impressions = df['Impressions'].sum()
    total_clicks = df['Clicks'].sum()
    total_conversions = df['conversions'].sum()
    total_cost = df['total_cost'].sum()
    total_revenue = df['Revenue'].sum()
    total_profit = df['Profit'].sum()

    ctr = (total_clicks / total_impressions * 100) if total_impressions > 0 else 0
    roi = (total_profit / total_cost) if total_cost > 0 else 0
    engagement_rate = df['Engagement_Rate'].mean()

    return total_impressions, total_clicks, total_conversions, total_cost, total_revenue, total_profit, ctr, roi, engagement_rate

# =========================
# 3. Formatting Helper
# =========================
def human_format(num):
    try:
        num = float(num)
    except:
        return str(num)
    if abs(num) >= 1_000_000_000:
        return f"{num/1_000_000_000:.1f}B"
    elif abs(num) >= 1_000_000:
        return f"{num/1_000_000:.1f}M"
    elif abs(num) >= 1_000:
        return f"{num/1_000:.1f}K"
    else:
        return str(round(num,2))

# =========================
# 4. Visualizations
# =========================
def plot_engagement_rate(df):
    temp = df.groupby("Channel_Used")['Engagement_Rate'].mean().reset_index()
    temp['ER_fmt'] = temp['Engagement_Rate'].apply(lambda x: f"{x:.2f}%")
    fig = px.bar(temp, x="Channel_Used", y="Engagement_Rate",
                 title="Average Engagement Rate by Channel",
                 text="ER_fmt", color="Engagement_Rate",
                 color_continuous_scale="Oranges")
    fig.update_traces(hovertemplate="Channel: %{x}<br>Engagement Rate: %{y:.2f}%")
    return fig

def plot_roi_by_channel(df):
    temp = df.groupby("Channel_Used").agg({"ROI":"mean","Profit":"sum"}).reset_index()
    temp['ROI_fmt'] = temp['ROI'].apply(lambda x: f"{x:.2f}x")
    fig = px.bar(temp, x="Channel_Used", y="ROI", color="Profit",
                 title="ROI by Channel", text="ROI_fmt",
                 color_continuous_scale="Blues")
    fig.update_traces(hovertemplate="Channel: %{x}<br>ROI: %{y:.2f}x")
    return fig

def plot_profit_by_campaign(df):
    temp = df.groupby("Campaign_Type").agg({"Profit":"sum"}).reset_index()
    temp['Profit_fmt'] = temp['Profit'].apply(human_format)
    fig = px.bar(temp, x="Campaign_Type", y="Profit", color="Profit",
                 title="Profit by Campaign Type", text="Profit_fmt",
                 color_continuous_scale="Greens")
    fig.update_traces(hovertemplate="Campaign: %{x}<br>Profit: %{y}")
    return fig

def plot_ctr_by_segment(df):
    temp = df.groupby("Customer_Segment").agg({"Clicks":"sum","Impressions":"sum"}).reset_index()
    temp['CTR'] = temp['Clicks'] / temp['Impressions'] * 100
    temp['CTR_fmt'] = temp['CTR'].apply(lambda x: f"{x:.2f}%")
    fig = px.bar(temp.sort_values("CTR",ascending=False),
                 x="Customer_Segment", y="CTR",
                 title="CTR by Customer Segment", text="CTR_fmt",
                 color="CTR", color_continuous_scale="Purples")
    fig.update_traces(hovertemplate="Segment: %{x}<br>CTR: %{y:.2f}%")
    return fig

def plot_conversions_by_age_gender(df):
    temp = df.groupby(["Age_group_label","Gender"]).agg({"conversions":"sum"}).reset_index()
    fig = px.bar(temp, x="Age_group_label", y="conversions", color="Gender",
                 barmode="group", title="Conversions by Age Group & Gender",
                 text="conversions")
    fig.update_traces(texttemplate='%{text}', hovertemplate="Age Group: %{x}<br>Gender: %{color}<br>Conversions: %{y}")
    return fig

def plot_revenue_trend(df):
    temp = df.groupby(df['Date'].dt.to_period("M")).agg({"Revenue":"sum"}).reset_index()
    temp['Date'] = temp['Date'].astype(str)
    temp['Revenue_fmt'] = temp['Revenue'].apply(human_format)
    fig = px.line(temp, x="Date", y="Revenue", markers=True,
                  title="Revenue Trend Over Time", text="Revenue_fmt")
    fig.update_traces(hovertemplate="Date: %{x}<br>Revenue: %{text}")
    return fig

def plot_cost_distribution(df):
    temp = df.groupby("Channel_Used")['total_cost'].sum().reset_index()
    temp['Cost_fmt'] = temp['total_cost'].apply(human_format)
    fig = px.pie(temp, values="total_cost", names="Channel_Used",
                 title="Cost Distribution by Channel", hole=0.4)
    fig.update_traces(hovertemplate="Channel: %{label}<br>Cost: %{value}")
    return fig

def plot_correlation(df):
    corr = df[['Clicks','Impressions','Conversion_Rate','CPC','Profit','ROI','Revenue','Engagement_Rate']].corr()
    fig = ff.create_annotated_heatmap(
        z=corr.values,
        x=list(corr.columns),
        y=list(corr.index),
        annotation_text=corr.round(2).values,
        showscale=True
    )
    fig.update_layout(title="Correlation Heatmap")
    return fig

def plot_roi_distribution(df):
    fig = px.box(df, x="Campaign_Type", y="ROI", color="Campaign_Type",
                 title="ROI Distribution by Campaign Type")
    return fig

# =========================
# 5. Main Dashboard
# =========================
def run_dashboard():
    st.set_page_config(layout="wide")
    st.title("📊 Advanced Marketing Campaign Performance Dashboard")

    df = load_data()

    # Sidebar Filters
    st.sidebar.header("🔎 Filters")

    # Date range
    min_date, max_date = df['Date'].min(), df['Date'].max()
    date_range = st.sidebar.date_input("Select Date Range", [min_date, max_date])
    if len(date_range) == 2:
        df = df[(df['Date'] >= pd.to_datetime(date_range[0])) &
                (df['Date'] <= pd.to_datetime(date_range[1]))]

    # Filters
    filters = {
        "Channel": "Channel_Used",
        "Campaign Type": "Campaign_Type",
        "Customer Segment": "Customer_Segment",
        "Gender": "Gender",
        "Company": "Company",
        "Location": "Location",
        "Language": "Language"
    }

    for label, col in filters.items():
        selected = st.sidebar.multiselect(label, df[col].unique())
        if selected:
            df = df[df[col].isin(selected)]

    # KPIs
    total_impressions, total_clicks, total_conversions, total_cost, total_revenue, total_profit, ctr, roi, engagement_rate = calculate_kpis(df)
    st.markdown("## 📌 Key Metrics")
    col1, col2, col3, col4 = st.columns(4)
    col1.metric("Total Impressions", human_format(total_impressions))
    col2.metric("Total Clicks", human_format(total_clicks))
    col3.metric("Conversions", human_format(total_conversions))
    col4.metric("CTR", f"{ctr:.2f}%")

    col5, col6, col7, col8, col9 = st.columns(5)
    col5.metric("Total Cost", "$" + human_format(total_cost))
    col6.metric("Revenue", "$" + human_format(total_revenue))
    col7.metric("Profit", "$" + human_format(total_profit))
    col8.metric("ROI", f"{roi:.2f}x")
    col9.metric("Engagement Rate", f"{engagement_rate:.2f}%")

    # Charts
    st.markdown("## 📈 Performance Insights")
    st.plotly_chart(plot_roi_by_channel(df), use_container_width=True)
    st.plotly_chart(plot_profit_by_campaign(df), use_container_width=True)
    st.plotly_chart(plot_ctr_by_segment(df), use_container_width=True)
    st.plotly_chart(plot_conversions_by_age_gender(df), use_container_width=True)
    st.plotly_chart(plot_engagement_rate(df), use_container_width=True)

    st.markdown("##  Spend & ROI Analysis")
    st.plotly_chart(plot_cost_distribution(df), use_container_width=True)
    st.plotly_chart(plot_roi_distribution(df), use_container_width=True)

    st.markdown("##  Time & Correlation Analysis")
    st.plotly_chart(plot_revenue_trend(df), use_container_width=True)
    st.plotly_chart(plot_correlation(df), use_container_width=True)

if __name__ == "__main__":
    run_dashboard()
