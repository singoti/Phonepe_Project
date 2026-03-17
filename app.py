import sqlite3
import pandas as pd
import streamlit as st
import plotly.express as px

DB_PATH = "phonepe_transactions.db"

@st.cache_data
def load_data():
    conn = sqlite3.connect(DB_PATH)
    agg = pd.read_sql_query("SELECT * FROM aggregated_transaction", conn)
    map_txn = pd.read_sql_query("SELECT * FROM map_transaction", conn)
    top_txn = pd.read_sql_query("SELECT * FROM top_transaction", conn)
    conn.close()
    return agg, map_txn, top_txn

agg, map_txn, top_txn = load_data()

st.title("PhonePe Transaction Insights")

# Sidebar filters
years = sorted(agg["year"].unique())
year = st.sidebar.selectbox("Select Year", years, index=len(years)-1)

states = sorted(agg["state"].unique())
state = st.sidebar.selectbox("Select State", states)

st.subheader("Overall Transaction Trend by State")

agg_year = agg[agg["year"] == year]
state_summary = agg_year.groupby("state", as_index=False)["txn_amount"].sum().sort_values("txn_amount", ascending=False)

fig_states = px.bar(state_summary.head(10),
                    x="state", y="txn_amount",
                    title=f"Top 10 States by Transaction Amount ({year})")
st.plotly_chart(fig_states, use_container_width=True)

st.subheader(f"Transaction Types in {state} ({year})")
state_type = agg[(agg["year"] == year) & (agg["state"] == state)]
type_summary = state_type.groupby("txn_type", as_index=False)["txn_amount"].sum()

fig_types = px.pie(type_summary, names="txn_type", values="txn_amount",
                   title=f"Transaction Amount by Type in {state} ({year})")
st.plotly_chart(fig_types, use_container_width=True)

st.subheader(f"Top Districts in {state} ({year})")
map_state = map_txn[(map_txn["year"] == year) & (map_txn["state"] == state)]
dist_summary = map_state.groupby("district", as_index=False)["txn_amount"].sum().sort_values("txn_amount", ascending=False).head(10)

fig_dist = px.bar(dist_summary, x="district", y="txn_amount",
                  title=f"Top 10 Districts by Amount in {state} ({year})")
st.plotly_chart(fig_dist, use_container_width=True)

st.subheader(f"Top Pincodes in {state} ({year})")
top_state = top_txn[(top_txn["year"] == year) & (top_txn["state"] == state) & (top_txn["entity_type"] == "pincode")]
pin_summary = top_state.groupby("entity_name", as_index=False)["txn_amount"].sum().sort_values("txn_amount", ascending=False).head(10)

fig_pin = px.bar(pin_summary, x="entity_name", y="txn_amount",
                 title=f"Top 10 Pincodes by Amount in {state} ({year})")
st.plotly_chart(fig_pin, use_container_width=True)
