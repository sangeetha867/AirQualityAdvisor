import os
import requests
import pandas as pd
import streamlit as st

st.set_page_config(page_title="Air Quality Health Advisor", page_icon="🌿", layout="wide")

API_BASE = os.getenv("API_BASE_URL", "http://127.0.0.1:8000").rstrip("/")


def aqi_status(aqi):
    if aqi is None:
        return "Unavailable", "AQI data was not returned by the API."
    if aqi <= 50:
        return "Good", "Air quality is generally satisfactory."
    if aqi <= 100:
        return "Moderate", "Some unusually sensitive people may experience effects."
    if aqi <= 150:
        return "Unhealthy for Sensitive Groups", "Sensitive groups should consider reducing prolonged outdoor exertion."
    if aqi <= 200:
        return "Unhealthy", "Everyone may begin to experience effects; sensitive groups may experience more serious effects."
    if aqi <= 300:
        return "Very Unhealthy", "Health alert: reduce outdoor exposure."
    return "Hazardous", "Health warning: avoid outdoor exposure where possible."


def get_data(city):
    response = requests.get(f"{API_BASE}/data/{city}", timeout=45)
    response.raise_for_status()
    return response.json()


st.title("🌿 Air Quality Health Advisor")
st.caption("Live air-quality and weather information with understandable health guidance")

with st.sidebar:
    st.header("Location")
    city = st.text_input("Enter a city", value="Bengaluru")
    fetch = st.button("Get latest report", type="primary", use_container_width=True)
    st.divider()
    st.caption("Data source: your team's FastAPI backend, which retrieves data from Open-Meteo.")
    st.code(API_BASE, language="text")

if "report" not in st.session_state:
    st.session_state.report = None
if "last_city" not in st.session_state:
    st.session_state.last_city = "Bengaluru"

if fetch:
    if not city.strip():
        st.warning("Please enter a city name.")
    else:
        with st.spinner(f"Fetching current information for {city.strip()}..."):
            try:
                st.session_state.report = get_data(city.strip())
                st.session_state.last_city = city.strip()
            except requests.exceptions.ConnectionError:
                st.error("Cannot connect to the backend. Start FastAPI first (instructions below).")
            except requests.exceptions.HTTPError as exc:
                detail = exc.response.text if exc.response is not None else str(exc)
                st.error(f"The backend returned an error: {detail}")
            except requests.exceptions.RequestException as exc:
                st.error(f"Could not fetch the report: {exc}")
            except ValueError:
                st.error("The backend returned data in an unexpected format.")

report = st.session_state.report
if report:
    location = report.get("location", {})
    air = report.get("air_quality", {})
    weather = report.get("weather", {})
    city_name = location.get("city", st.session_state.last_city)
    country = location.get("country", "")
    aqi = air.get("us_aqi")
    status, explanation = aqi_status(aqi)

    st.subheader(f"Current report: {city_name}{', ' + country if country else ''}")
    st.caption(f"Collected at: {report.get('collected_at', 'Time not provided')}")

    c1, c2, c3, c4 = st.columns(4)
    c1.metric("US AQI", aqi if aqi is not None else "N/A", status)
    c2.metric("PM2.5", f"{air.get('pm2_5', 'N/A')} µg/m³")
    c3.metric("PM10", f"{air.get('pm10', 'N/A')} µg/m³")
    c4.metric("Temperature", f"{weather.get('temperature_2m', 'N/A')} °C")

    st.info(f"**Air-quality category: {status}.** {explanation} This is general information, not a medical diagnosis.")

    st.subheader("Weather right now")
    w1, w2, w3 = st.columns(3)
    w1.metric("Humidity", f"{weather.get('relative_humidity_2m', 'N/A')}%")
    w2.metric("Wind speed", f"{weather.get('wind_speed_10m', 'N/A')} km/h")
    w3.metric("Condition", weather.get("condition", "Not available"))

    st.subheader("Pollutant readings")
    pollutant_map = {
        "PM2.5": air.get("pm2_5"),
        "PM10": air.get("pm10"),
        "Carbon monoxide": air.get("carbon_monoxide"),
        "Nitrogen dioxide": air.get("nitrogen_dioxide"),
        "Sulphur dioxide": air.get("sulphur_dioxide"),
        "Ozone": air.get("ozone"),
    }
    available = {k: v for k, v in pollutant_map.items() if isinstance(v, (int, float))}
    if available:
        chart_df = pd.DataFrame({"Pollutant": list(available.keys()), "Value (µg/m³)": list(available.values())})
        st.bar_chart(chart_df.set_index("Pollutant"))
    else:
        st.write("No individual pollutant measurements were returned.")

    with st.expander("View raw API response"):
        st.json(report)
else:
    st.info("Enter a city in the sidebar and select **Get latest report** to load live data.")
    st.markdown("### What this dashboard provides")
    st.write("- Current air-quality index and particulate matter readings")
    st.write("- Weather conditions that provide context for outdoor activity")
    st.write("- A clear summary of the reported AQI category")

st.divider()
st.header("Explainable AI and conversational advisor")
st.warning("These sections are integration placeholders until the machine-learning and AI-chatbot modules are pushed and connected by your teammates. They are not presented as working AI features yet.")

left, right = st.columns(2)
with left:
    st.subheader("Prediction explanation")
    st.write("When the ML module is integrated, this section will show its predicted air-quality category and the most influential features (for example, SHAP feature contributions).")
with right:
    st.subheader("Ask the health advisor")
    question = st.text_input("Example: Is it a good idea to jog outdoors today?", key="chat_question")
    if st.button("Send question", key="chat_send"):
        if question.strip():
            st.info("The chatbot endpoint is not connected yet. This will be enabled when the AI teammate's code and API contract are available.")
        else:
            st.warning("Please type a question first.")

with st.expander("How to run this project"):
    st.markdown("""
    **1. Open a terminal in the project root** (the folder containing `backend` and `frontend`).

    **2. Install backend dependencies:**
    ```bash
    py -m pip install -r backend/requirements.txt
    ```

    **3. Start the backend in that terminal:**
    ```bash
    py -m uvicorn backend.main:app --reload
    ```

    **4. Open a second terminal and install frontend dependencies:**
    ```bash
    py -m pip install -r frontend/requirements.txt
    ```

    **5. Start the dashboard:**
    ```bash
    py -m streamlit run frontend/app.py
    ```

    Keep both terminals running while using the dashboard.
    """)
