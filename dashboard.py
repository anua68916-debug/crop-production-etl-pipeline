"""Streamlit dashboard that reads crop data through the FastAPI service."""

import os

import pandas as pd
import requests
import streamlit as st

API_URL = os.getenv("CROP_API_URL", "http://127.0.0.1:8000").rstrip("/")


def get_api(path: str, params: dict | None = None):
    try:
        response = requests.get(
            f"{API_URL}{path}",
            params=params,
            timeout=10,
        )
        response.raise_for_status()
        return response.json()
    except requests.RequestException as exc:
        st.error(
            f"Could not reach the API at {API_URL}. "
            f"Start it with the command in the README. ({exc})"
        )
        st.stop()


st.set_page_config(page_title="India Crop Production", layout="wide")
st.title("India Crop Production")
st.caption("Data is loaded by the ETL pipeline and served by the FastAPI backend.")

summary = get_api("/summary")
col1, col2, col3, col4 = st.columns(4)
col1.metric("Clean records", f"{summary['records']:,}")
col2.metric("Crops", f"{summary['crops']:,}")
col3.metric("States / territories", f"{summary['states']:,}")
col4.metric("Production (tonnes)", f"{summary['production_tonnes']:,.0f}")

available_states = get_api("/states")
state_options = ["All states"] + available_states
selected_state = st.selectbox("Filter by state", state_options)

params = {"limit": 500}
if selected_state != "All states":
    params["state"] = selected_state

rows = get_api("/production", params=params)

if not rows:
    st.info("No production records were returned for this selection.")
else:
    data = pd.DataFrame(rows)
    left, right = st.columns(2)

    with left:
        st.subheader("Top crops by production")
        production_chart = (
            data.nlargest(10, "production_tonnes")
            .set_index("crop")["production_tonnes"]
        )
        st.bar_chart(production_chart, y_label="Production (tonnes)")

    with right:
        st.subheader("Top crops by weighted yield")
        yield_chart = (
            data.nlargest(10, "weighted_yield_tonnes_per_hectare")
            .set_index("crop")["weighted_yield_tonnes_per_hectare"]
        )
        st.bar_chart(yield_chart, y_label="Tonnes per hectare")

    st.subheader("Crop details")
    st.dataframe(data, width="stretch", hide_index=True)

st.subheader("Recent pipeline runs")
runs = get_api("/runs", params={"limit": 10})

if runs:
    st.dataframe(pd.DataFrame(runs), width="stretch", hide_index=True)
else:
    st.info("No pipeline runs have been recorded yet.")