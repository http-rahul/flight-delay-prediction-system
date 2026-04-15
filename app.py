# ================================
# 1. IMPORT LIBRARIES
# ================================
import streamlit as st
import pandas as pd
import joblib
from api_utils import get_flight_data

# ================================
# 2. LOAD MODEL + ENCODERS + DATA
# ================================
model = joblib.load("model.pkl")
le_airline = joblib.load("le_airline.pkl")
le_origin = joblib.load("le_origin.pkl")
le_dest = joblib.load("le_dest.pkl")

df = pd.read_csv("clean_flight_data.csv")

# ================================
# FULL FORM MAPPING
# ================================
airline_map = {
    "DL": "Delta Air Lines",
    "AA": "American Airlines",
    "UA": "United Airlines",
    "WN": "Southwest Airlines",
    "B6": "JetBlue Airways",
    "AS": "Alaska Airlines",
    "NK": "Spirit Airlines",
    "F9": "Frontier Airlines",
    "G4": "Allegiant Air"
}

airport_map = {
    "MSP": "Minneapolis–Saint Paul",
    "RDU": "Raleigh–Durham",
    "JFK": "New York (JFK)",
    "LAX": "Los Angeles",
    "ORD": "Chicago O'Hare",
    "ATL": "Atlanta",
    "DFW": "Dallas/Fort Worth",
    "DEN": "Denver",
    "SFO": "San Francisco",
    "SEA": "Seattle",
    "MIA": "Miami",
    "PHX": "Phoenix",
    "IAH": "Houston",
    "LAS": "Las Vegas",
    "BOS": "Boston",
    "CLT": "Charlotte",
    "EWR": "Newark",
    "DTW": "Detroit",
    "PHL": "Philadelphia"
}

df['AIRLINE_NAME'] = df['MARKETING_AIRLINE_NETWORK'].map(airline_map)
df['ORIGIN_NAME'] = df['ORIGIN'].map(airport_map)
df['DEST_NAME'] = df['DEST'].map(airport_map)

df['AIRLINE_NAME'].fillna(df['MARKETING_AIRLINE_NETWORK'], inplace=True)
df['ORIGIN_NAME'].fillna(df['ORIGIN'], inplace=True)
df['DEST_NAME'].fillna(df['DEST'], inplace=True)

# ================================
# 3. PAGE CONFIG
# ================================
st.set_page_config(page_title="Flight Delay Prediction", layout="wide")

st.title("✈️ Flight Delay Prediction System")
st.markdown("Real-time (API) + Manual Prediction System")

st.markdown("---")

# ================================
# 4. MODE SELECTION
# ================================
mode = st.radio("Select Mode", ["API Mode (Live)", "Manual Mode (Safe)"])

# ================================
# 5. API MODE
# ================================
if mode == "API Mode (Live)":

    st.header("🔎 Flight Lookup")

    flight_no = st.text_input("Enter Flight Number (e.g., DL123)")
    check_btn = st.button("Check Flight")

    if check_btn:

        if flight_no.strip() == "":
            st.warning("Please enter flight number")

        else:
            result = get_flight_data(flight_no)

            if result is None:
                st.error("❌ Flight not found (Try Manual Mode)")

            else:
                airline, origin, dest, time = result

                # FULL NAME DISPLAY
                airline_name = airline_map.get(airline, airline)
                origin_name = airport_map.get(origin, origin)
                dest_name = airport_map.get(dest, dest)

                st.success("Flight Found ✅")
                st.write("✈️ Airline:", airline_name)
                st.write("📍 Route:", origin_name, "→", dest_name)

                # Encoding
                try:
                    airline_enc = le_airline.transform([airline])[0]
                    origin_enc = le_origin.transform([origin])[0]
                    dest_enc = le_dest.transform([dest])[0]
                except:
                    st.warning("⚠️ New route → using default values")
                    airline_enc = 0
                    origin_enc = 0
                    dest_enc = 0

                sample = pd.DataFrame(
                    [[airline_enc, origin_enc, dest_enc, 150]],
                    columns=['MARKETING_AIRLINE_NETWORK', 'ORIGIN', 'DEST', 'CRSELAPSEDTIME']
                )

                prediction = model.predict(sample)[0]
                # ================================
                # 🔥 AIRLINE ANALYTICS (MAIN FEATURE)
                # ================================
                st.markdown("---")
                st.header(f"📊 Insights for {airline_name}")

                filtered = df[df['MARKETING_AIRLINE_NETWORK'] == airline]

                if len(filtered) > 0:

                    # ----------------------------
                    # 1. BASIC STATS
                    # ----------------------------
                    total_flights = len(filtered)
                    avg_delay = filtered['ARRDELAY'].mean()
                    avg_distance = filtered['DISTANCE'].mean()
                    diverted_count = filtered['DIVERTED'].sum()

                    # Reliability Score (out of 10)
                    on_time_ratio = (filtered['ARRDELAY'] <= 15).mean()
                    reliability_score = round(on_time_ratio * 10, 2)

                    st.subheader("📌 Key Metrics")

                    col1, col2, col3 = st.columns(3)

                    col1.metric("Total Flights", total_flights)
                    col2.metric("Avg Delay (min)", round(avg_delay, 2))
                    col3.metric("Reliability (/10)", reliability_score)

                    col4, col5 = st.columns(2)
                    col4.metric("Avg Distance", round(avg_distance, 2))
                    col5.metric("Diverted Flights", int(diverted_count))

                    # ----------------------------
                    # 2. DELAY DISTRIBUTION
                    # ----------------------------
                    st.subheader("📉 Delay Distribution")
                    st.bar_chart(filtered['ARRDELAY'].head(100))

                    # ----------------------------
                    # 3. MOST COMMON ROUTES
                    # ----------------------------
                    st.subheader("🛫 Most Frequent Routes")

                    routes = filtered.groupby(['ORIGIN', 'DEST']).size().sort_values(ascending=False).head(5)
                    st.write(routes)

                    # ----------------------------
                    # 4. DISTANCE ANALYSIS
                    # ----------------------------
                    st.subheader("📏 Distance Analysis")
                    st.bar_chart(filtered['DISTANCE'].head(100))

                else:
                    st.warning("No data available for this airline")





                if prediction == 1:
                    st.error("⚠️ Flight may be DELAYED")
                else:
                    st.success("✅ Flight likely ON TIME")

# ================================
# 6. MANUAL MODE (UPDATED 🔥)
# ================================
else:

    st.header("🛠 Manual Prediction")

    # FULL NAME DROPDOWN
    airline_options = dict(zip(df['AIRLINE_NAME'], df['MARKETING_AIRLINE_NETWORK']))
    origin_options = dict(zip(df['ORIGIN_NAME'], df['ORIGIN']))
    dest_options = dict(zip(df['DEST_NAME'], df['DEST']))

    airline_name = st.selectbox("Select Airline", list(airline_options.keys()))
    origin_name = st.selectbox("Select Origin", list(origin_options.keys()))
    dest_name = st.selectbox("Select Destination", list(dest_options.keys()))

    airline_manual = airline_options[airline_name]
    origin_manual = origin_options[origin_name]
    dest_manual = dest_options[dest_name]

    manual_btn = st.button("Predict")

    if manual_btn:

        airline_enc = le_airline.transform([airline_manual])[0]
        origin_enc = le_origin.transform([origin_manual])[0]
        dest_enc = le_dest.transform([dest_manual])[0]

        sample = pd.DataFrame(
            [[airline_enc, origin_enc, dest_enc, 150]],
            columns=['MARKETING_AIRLINE_NETWORK', 'ORIGIN', 'DEST', 'CRSELAPSEDTIME']
        )

        prediction = model.predict(sample)[0]
        # ================================
        # 🔥 AIRLINE ANALYTICS (MAIN FEATURE)
        # ================================
        st.markdown("---")
        st.header(f"📊 Insights for {airline_name}")

        filtered = df[df['MARKETING_AIRLINE_NETWORK'] == airline_manual]

        if len(filtered) > 0:

            # ----------------------------
            # 1. BASIC STATS
            # ----------------------------
            total_flights = len(filtered)
            avg_delay = filtered['ARRDELAY'].mean()
            avg_distance = filtered['DISTANCE'].mean()
            diverted_count = filtered['DIVERTED'].sum()

            # Reliability Score (out of 10)
            on_time_ratio = (filtered['ARRDELAY'] <= 15).mean()
            reliability_score = round(on_time_ratio * 10, 2)

            st.subheader("📌 Key Metrics")

            col1, col2, col3 = st.columns(3)

            col1.metric("Total Flights", total_flights)
            col2.metric("Avg Delay (min)", round(avg_delay, 2))
            col3.metric("Reliability (/10)", reliability_score)

            col4, col5 = st.columns(2)
            col4.metric("Avg Distance", round(avg_distance, 2))
            col5.metric("Diverted Flights", int(diverted_count))

            # ----------------------------
            # 2. DELAY DISTRIBUTION
            # ----------------------------
            st.subheader("📉 Delay Distribution")
            st.bar_chart(filtered['ARRDELAY'].head(100))

            # ----------------------------
            # 3. MOST COMMON ROUTES
            # ----------------------------
            st.subheader("🛫 Most Frequent Routes")

            routes = filtered.groupby(['ORIGIN', 'DEST']).size().sort_values(ascending=False).head(5)
            st.write(routes)

            # ----------------------------
            # 4. DISTANCE ANALYSIS
            # ----------------------------
            st.subheader("📏 Distance Analysis")
            st.bar_chart(filtered['DISTANCE'].head(100))

        else:
            st.warning("No data available for this airline")

        st.write("📍 Route:", origin_name, "→", dest_name)

        if prediction == 1:
            st.error("⚠️ Flight will be DELAYED")
        else:
            st.success("✅ Flight will be ON TIME")

# ================================
# 7. GLOBAL INSIGHTS
# ================================
st.markdown("---")
st.header("📊 Dataset Insights")

df['Delay'] = (df['ARRDELAY'] > 15).astype(int)

col1, col2 = st.columns(2)

with col1:
    st.subheader("Delay vs On-Time")
    st.bar_chart(df['Delay'].value_counts())

with col2:
    st.subheader("Distance Distribution")
    st.bar_chart(df['DISTANCE'].head(100))

st.markdown("---")

st.subheader("✈️ Airline-wise Average Delay")
st.bar_chart(df.groupby('AIRLINE_NAME')['ARRDELAY'].mean())