import streamlit as st
import pandas as pd
import sqlite3
import plotly.express as px
import plotly.graph_objects as go
from statsmodels.tsa.arima.model import ARIMA

st.set_page_config(page_title="E-commerce Dashboard", layout="wide")

# ============================
# DB
# ============================
conn = sqlite3.connect("data/olist.db")

# ============================
# LOAD DATA
# ============================
df = pd.read_sql("""
SELECT c.customer_unique_id,
       o.order_id,
       o.order_purchase_timestamp,
       p.payment_value,
       pr.product_category_name
FROM customers c
JOIN orders o ON c.customer_id = o.customer_id
JOIN payments p ON o.order_id = p.order_id
JOIN order_items oi ON o.order_id = oi.order_id
JOIN products pr ON oi.product_id = pr.product_id
""", conn)

df['date'] = pd.to_datetime(df['order_purchase_timestamp'])
df['month'] = df['date'].dt.to_period('M')

# ============================
# SIDEBAR FILTERS
# ============================
st.sidebar.header("Filters")

min_date, max_date = df['date'].min(), df['date'].max()
date_range = st.sidebar.date_input("Date Range", [min_date, max_date])

categories = df['product_category_name'].dropna().unique()
selected_categories = st.sidebar.multiselect("Category", categories)

# APPLY FILTERS
filtered_df = df.copy()

if len(date_range) == 2:
    filtered_df = filtered_df[
        (filtered_df['date'] >= pd.to_datetime(date_range[0])) &
        (filtered_df['date'] <= pd.to_datetime(date_range[1]))
    ]

if selected_categories:
    filtered_df = filtered_df[
        filtered_df['product_category_name'].isin(selected_categories)
    ]

# ============================
# TITLE
# ============================
st.title("E-commerce Analytics Dashboard")

# ============================
# KPIs
# ============================
revenue = filtered_df['payment_value'].sum()
orders = filtered_df['order_id'].nunique()
customers = filtered_df['customer_unique_id'].nunique()
aov = revenue / orders if orders else 0

col1, col2, col3, col4 = st.columns(4)
col1.metric("Revenue", f"{int(revenue):,}")
col2.metric("Orders", f"{orders:,}")
col3.metric("Customers", f"{customers:,}")
col4.metric("Avg Order Value", f"{int(aov):,}")

# ============================
# STORY INSIGHTS
# ============================
st.subheader("Key Insights")

top_category = filtered_df.groupby('product_category_name')['payment_value'] \
                         .sum().idxmax()

st.write(f"• Top category: **{top_category}**")
st.write(f"• Avg order value: **{int(aov)}**")
st.write(f"• Total customers: **{customers}**")

st.divider()

# ============================
# MONTHLY TREND
# ============================
df_time = filtered_df.groupby('month')['payment_value'].sum().reset_index()
df_time['month'] = df_time['month'].astype(str)

fig = px.line(df_time, x='month', y='payment_value',
              markers=True, title="Monthly Revenue")

st.plotly_chart(fig, use_container_width=True)

# ============================
# DRILL-DOWN
# ============================
st.subheader("Category Drill-down")

selected_cat = st.selectbox(
    "Select Category",
    filtered_df['product_category_name'].dropna().unique()
)

df_cat = filtered_df[
    filtered_df['product_category_name'] == selected_cat
]

fig2 = px.histogram(df_cat, x='payment_value',
                    title=f"{selected_cat} Order Value")

st.plotly_chart(fig2, use_container_width=True)

# ============================
# TOP CATEGORIES
# ============================
df_top = filtered_df.groupby('product_category_name')['payment_value'] \
                    .sum().reset_index().sort_values(by='payment_value',
                                                     ascending=False).head(10)

fig3 = px.bar(df_top,
              x='payment_value',
              y='product_category_name',
              orientation='h',
              title="Top Categories")

st.plotly_chart(fig3, use_container_width=True)

# ============================
# PAYMENT DISTRIBUTION
# ============================
df_pay = pd.read_sql("""
SELECT payment_type, COUNT(*) AS count
FROM payments
GROUP BY payment_type
""", conn)

fig4 = px.pie(df_pay,
              names='payment_type',
              values='count',
              title="Payment Methods")

st.plotly_chart(fig4, use_container_width=True)

# ============================
# COHORT
# ============================
st.subheader("Cohort Retention")

filtered_df['cohort'] = filtered_df.groupby('customer_unique_id')['month'].transform('min')
filtered_df['cohort_index'] = (filtered_df['month'] - filtered_df['cohort']).apply(lambda x: x.n)

cohort = filtered_df.groupby(['cohort', 'cohort_index'])['customer_unique_id'] \
                    .nunique().reset_index()

pivot = cohort.pivot(index='cohort', columns='cohort_index',
                     values='customer_unique_id')

retention = pivot.divide(pivot.iloc[:, 0], axis=0).fillna(0)

retention.index = retention.index.astype(str)
retention.columns = retention.columns.astype(int)

fig_cohort = px.imshow(retention,
                       text_auto=True,
                       color_continuous_scale="Reds")

st.plotly_chart(fig_cohort, use_container_width=True)

# ============================
# FORECAST (OPTIONAL)
# ============================
st.subheader("Revenue Trend (Forecast)")

ts = filtered_df.groupby('month')['payment_value'].sum()
ts.index = ts.index.to_timestamp()

if len(ts) > 10:
    model = ARIMA(ts, order=(1,1,1))
    model_fit = model.fit()
    forecast = model_fit.forecast(steps=6)

    fig_forecast = go.Figure()
    fig_forecast.add_trace(go.Scatter(x=ts.index, y=ts.values, name="Actual"))
    fig_forecast.add_trace(go.Scatter(x=forecast.index, y=forecast.values, name="Forecast"))

    st.plotly_chart(fig_forecast, use_container_width=True)