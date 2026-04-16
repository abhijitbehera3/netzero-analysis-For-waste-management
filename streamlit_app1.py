import streamlit as st
import pandas as pd
import plotly.express as px
from datetime import date
from pathlib import Path

from db import (
    init_db,
    create_user,
    verify_user,
    insert_record,
    query_data,
    load_sample
)

from models import predict_co2, train_model

# ---------------------------------
# INITIAL SETUP
# ---------------------------------
st.set_page_config(
    page_title="Net-Zero Waste & Carbon Analytics",
    layout="wide"
)

init_db()

if "logged_in" not in st.session_state:
    st.session_state.logged_in = False

# ---------------------------------
# SIDEBAR
# ---------------------------------
st.sidebar.title("🌍 Net-Zero Analytics Platform")

page = st.sidebar.selectbox(
    "Navigation",
    ["Login", "Register", "Data Entry", "Dashboard", "ML Prediction", "Utilities"]
)

# ---------------------------------
# REGISTER
# ---------------------------------
if page == "Register":
    st.header("📝 User Registration")

    username = st.text_input("Username")
    fullname = st.text_input("Full Name (optional)")
    password = st.text_input("Password", type="password")

    if st.button("Create Account"):
        if create_user(username, password, fullname):
            st.success("Account created successfully. Please login.")
        else:
            st.error("Username already exists.")

# ---------------------------------
# LOGIN
# ---------------------------------
elif page == "Login":
    st.header("🔐 Login")

    username = st.text_input("Username")
    password = st.text_input("Password", type="password")

    if st.button("Login"):
        if verify_user(username, password):
            st.session_state.logged_in = True
            st.session_state.username = username
            st.success("Logged in successfully")
        else:
            st.error("Invalid username or password")

# ---------------------------------
# DATA ENTRY
# ---------------------------------
elif page == "Data Entry":
    if not st.session_state.logged_in:
        st.warning("Please login first.")
    else:
        st.header("🗑️ Waste & Carbon Data Entry")

        with st.form("data_form"):
            record_date = st.date_input("Record Date", value=date.today())
            city = st.text_input("City")
            waste_tons = st.number_input("Waste Generated (tons)", min_value=0.0)
            energy_mwh = st.number_input("Energy Consumption (MWh)", min_value=0.0)
            transport_km = st.number_input("Transport Distance (km)", min_value=0.0)
            co2_emission = st.number_input("CO₂ Emissions (tons)", min_value=0.0)

            submitted = st.form_submit_button("Save Record")

            if submitted:
                insert_record({
                    "record_date": record_date.isoformat(),
                    "city": city,
                    "waste_tons": waste_tons,
                    "energy_mwh": energy_mwh,
                    "transport_km": transport_km,
                    "co2_emission": co2_emission
                })
                st.success("Record saved successfully")

# ---------------------------------
# DASHBOARD
# ---------------------------------
elif page == "Dashboard":
    st.header("📊 Sustainability Dashboard")

    data = query_data()

    if not data:
        st.info("No data available. Please add records first.")
    else:
        df = pd.DataFrame(data)
        df["record_date"] = pd.to_datetime(df["record_date"])

        # KPIs
        c1, c2, c3, c4 = st.columns(4)
        c1.metric("Total Waste (tons)", round(df["waste_tons"].sum(), 2))
        c2.metric("Total CO₂ (tons)", round(df["co2_emission"].sum(), 2))
        c3.metric("Energy Used (MWh)", round(df["energy_mwh"].sum(), 2))
        c4.metric("Avg CO₂ / Day", round(df["co2_emission"].mean(), 2))

        # Charts
        fig1 = px.line(df, x="record_date", y="co2_emission", title="CO₂ Emissions Over Time")
        fig2 = px.bar(df.groupby("city", as_index=False)["waste_tons"].sum(),
                      x="city", y="waste_tons", title="Total Waste by City")
        fig3 = px.scatter(df, x="waste_tons", y="co2_emission",
                          size="energy_mwh", color="city",
                          title="Waste vs CO₂")

        st.plotly_chart(fig1, use_container_width=True)
        st.plotly_chart(fig2, use_container_width=True)
        st.plotly_chart(fig3, use_container_width=True)

        st.subheader("📋 Raw Data")
        st.dataframe(df)

        # ---------------------------------
        # 🔮 FUTURE PREDICTION GRAPH
        # ---------------------------------
        st.subheader("📈 Future CO₂ Prediction")

        future_days = st.slider("Days to Predict", 1, 30, 7)

        future_data = []

        last_waste = df["waste_tons"].iloc[-1]
        last_energy = df["energy_mwh"].iloc[-1]
        last_transport = df["transport_km"].iloc[-1]

        for i in range(future_days):
            pred = predict_co2(last_waste, last_energy, last_transport)
            future_data.append(pred)

        future_df = pd.DataFrame({
            "Day": range(1, future_days + 1),
            "Predicted_CO2": future_data
        })

        fig_future = px.line(future_df, x="Day", y="Predicted_CO2",
                            title="Future CO₂ Prediction")

        st.plotly_chart(fig_future, use_container_width=True)

# ---------------------------------
# ML PREDICTION
# ---------------------------------
elif page == "ML Prediction":
    st.header("🤖 CO₂ Emission Prediction")

    waste = st.number_input("Waste (tons)", min_value=0.0)
    energy = st.number_input("Energy (MWh)", min_value=0.0)
    transport = st.number_input("Transport (km)", min_value=0.0)

    if st.button("Predict CO₂"):
        result = predict_co2(waste, energy, transport)
        st.success(f"Predicted CO₂ Emission: {round(result, 2)} tons")

    # ---------------------------------
    # 📊 MODEL ACCURACY
    # ---------------------------------
    st.subheader("📊 Model Accuracy")

    if st.button("Train Model & Show Accuracy"):
        model, metrics = train_model()

        if metrics:
            st.write(f"R² Score: {round(metrics['r2'], 3)}")
            st.write(f"Mean Absolute Error: {round(metrics['mae'], 3)}")
        else:
            st.warning("Not enough data to train model")

# ---------------------------------
# UTILITIES
# ---------------------------------
elif page == "Utilities":
    st.header("⚙️ Utilities")

    if st.button("Load Sample Dataset"):
        sample = Path(__file__).parent / "sample_data.csv"
        load_sample(sample)
        st.success("Sample data loaded successfully")

    if st.button("Export Data as CSV"):
        df = pd.DataFrame(query_data())
        st.download_button(
            "Download CSV",
            df.to_csv(index=False),
            file_name="net_zero_data.csv"
        )