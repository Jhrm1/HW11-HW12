# app_weather_client.py — client - HW11
# Run with:  streamlit run app_weather_client.py
import pandas as pd
import requests
import streamlit as st

BASE = "https://api.open-meteo.com/v1/forecast"
PARAMS = {
    "latitude": 40.71,          # New York; the user can change these
    "longitude": -74.01,
    "hourly": "temperature_2m,precipitation_probability,relative_humidity_2m",
    "forecast_days": 3,
    "timezone": "auto",
}

st.set_page_config(page_title="Live Weather Client", page_icon="🌦️")
st.title("🌦️ Live Weather — Open-Meteo")
st.caption("Week 11 client: fetch, parse, visualize — with caching and error handling.")


# --- caching -------------------------------------------------------------
# The API is free but not instant. Cache for 10 minutes; Streamlit reuses the
# result until the ttl expires, so the slider below is instant after the first
# fetch.
@st.cache_data(ttl=600, show_spinner="Fetching forecast…")
def fetch_forecast(lat: float, lon: float, days: int) -> dict:
    params = dict(PARAMS, latitude=lat, longitude=lon, forecast_days=days)
    r = requests.get(BASE, params=params, timeout=10)
    r.raise_for_status()          # turns a 4xx/5xx into an exception we catch
    return r.json()


@st.cache_data(ttl=600)
def parse_forecast(payload: dict) -> pd.DataFrame:
    """Turn the nested JSON into one tidy DataFrame — the job the client owns.
    The API hands back parallel arrays; the chart wants a table."""
    hourly = payload["hourly"]
    df = pd.DataFrame({
        "time": pd.to_datetime(hourly["time"]),
        "temperature_2m": hourly["temperature_2m"],
        "precipitation_probability": hourly["precipitation_probability"],
        "relative_humidity_2m": hourly["relative_humidity_2m"],
    })
    df["hour"] = df["time"].dt.hour
    return df


# --- controls ------------------------------------------------------------
lat = st.slider("Latitude", -90.0, 90.0, 40.71, 0.01)
lon = st.slider("Longitude", -180.0, 180.0, -74.01, 0.01)
days = st.slider("Forecast days", 1, 7, 3)

try:
    payload = fetch_forecast(lat, lon, days)
    df = parse_forecast(payload)
except requests.exceptions.Timeout:
    st.error("The API took too long to respond. Try again in a minute.")
    st.stop()
except requests.exceptions.HTTPError as e:
    st.error(f"The API refused the request ({e.response.status_code}). "
             "Check the coordinates.")
    st.stop()
except requests.exceptions.RequestException as e:
    st.error(f"Could not reach the API: {e}")
    st.stop()
except (KeyError, ValueError) as e:
    # The API answered but not with the shape we expected — this is why we
    # checked the parse step separately from the fetch step.
    st.error(f"The response was not what we expected: {e}")
    st.stop()

# --- visualize -----------------------------------------------------------
col1, col2, col3 = st.columns(3)
col1.metric("Hours of data", len(df))
col2.metric("Peak temp (°C)", f"{df.temperature_2m.max():.1f}")
col3.metric("Max precip chance", f"{df.precipitation_probability.max()}%")

st.subheader("Temperature (°C)")
st.line_chart(df, x="time", y="temperature_2m")

st.subheader("Precipitation probability (%)")
st.bar_chart(df, x="time", y="precipitation_probability")

st.subheader("Humidity vs. temperature")
st.scatter_chart(df, x="temperature_2m", y="relative_humidity_2m")

with st.expander("Raw response (first 5 rows)"):
    st.dataframe(df.head())