import streamlit as st
import pandas as pd
from pymongo import MongoClient
import certifi

from utils.utils import Buttons
from styling.colours import COLOURS

Buttons.home_button()
st.title("Imported data")

from utils.APIs.NVE_API import get_nve_data


# Connect to MongoDB
@st.cache_resource
def get_client():
    return MongoClient(st.secrets["MONGO_URI"], tlsCAFile=certifi.where())


client = get_client()
db = client["power_data"]

# Load weekly averages from MongoDB
magasin_df = pd.DataFrame(list(db["weekly_averages_magasin"].find({}, {"_id": 0})))

power_flows_df = pd.DataFrame(
    list(db["weekly_averages_net_power_flows"].find({}, {"_id": 0}))
)

weather_df = pd.DataFrame(list(db["weekly_averages_weather"].find({}, {"_id": 0})))


st.dataframe(magasin_df)
st.dataframe(power_flows_df)
st.dataframe(weather_df)


# this function uses the api to fetch data
df = get_nve_data()


def display_data_table(df):
    df["date"] = pd.to_datetime(df["date"])

    last_month = df["date"].max() - pd.DateOffset(months=1)

    last_month_df = df[(df["date"] > last_month) & (df["date"] <= df["date"].max())]

    rows = []

    for column in [
        "reservoir level",
        "capacity (TWh)",
        "level (TWh)",
        "reservoir level last week",
        "change level",
    ]:
        rows.append({"Column": column, "Data": last_month_df[column].tolist()})

    table_df = pd.DataFrame(rows)

    st.dataframe(
        table_df,
        column_config={
            "Data": st.column_config.LineChartColumn(
                "Last month", color=COLOURS["PINK"]
            )
        },
        hide_index=True,
        use_container_width=True,
    )


# Select area
areas = df["area type"].unique().tolist()

selected_area = st.radio("Select area", areas, horizontal=True)

# Date selector
min_date = df["date"].min().date()
max_date = df["date"].max().date()

start_date, end_date = st.date_input(
    "Select date range",
    value=(max_date - pd.DateOffset(months=1), max_date),
    min_value=min_date,
    max_value=max_date,
)

# Filter data by area
filtered_df = df[df["area type"] == selected_area]

# Filter data by selected dates
filtered_df = filtered_df[
    (filtered_df["date"].dt.date >= start_date)
    & (filtered_df["date"].dt.date <= end_date)
]

# Display table
display_data_table(filtered_df)
