import streamlit as st
import pandas as pd
import pickle

# ===== LOAD MODEL & COLUMNS =====
models = pickle.load(open("models.pkl", "rb"))
columns = pickle.load(open("columns.pkl", "rb"))

# ===== AVERAGE USAGE (for optimization) =====
avg_usage = {
    'ac': 0.5,
    'fridge': 0.4,
    'lights': 0.4,
    'fans': 0.4,
    'washing_machine': 0.5,
    'tv': 0.3
}

# ===== PAGE CONFIG =====
st.set_page_config(page_title="Energy Predictor", layout="wide")

# ===== TITLE =====
st.title("⚡ Smart Energy Consumption Predictor")
st.markdown("Predict appliance-wise energy usage, cost, and savings 💡")

# ===== INPUT SECTION =====
col1, col2, col3 = st.columns(3)

with col1:
    date_input = st.date_input("📅 Select Date")

with col2:
    price_per_unit = st.number_input("💰 Price per unit (₹)", value=8)

with col3:
    house = st.selectbox("🏠 Select House",
                         ["House_1","House_2","House_3","House_4","House_5"])

# ===== BUTTON =====
if st.button("🔮 Predict"):

    hour = 14
    day = date_input.day
    month = date_input.month

    # ===== CREATE INPUT =====
    input_df = pd.DataFrame(columns=columns)
    input_df.loc[0] = 0

    input_df['hour'] = hour
    input_df['day'] = day
    input_df['month'] = month
    input_df['festival'] = 0

    # ===== SEASON =====
    if "season_summer" in input_df.columns:
        input_df['season_summer'] = 1 if month in [3,4,5,6] else 0

    if "season_winter" in input_df.columns:
        input_df['season_winter'] = 1 if month in [10,11,12,1,2] else 0

    if "season_rainy" in input_df.columns:
        input_df['season_rainy'] = 1 if month in [7,8,9] else 0

    # ===== HOUSE =====
    for col in input_df.columns:
        if "house_id_" in col:
            input_df[col] = 0

    house_col = f"house_id_{house}"
    if house_col in input_df.columns:
        input_df[house_col] = 1

    # ===== PREDICTIONS =====
    predictions = {}
    costs = {}
    total_units = 0
    total_cost = 0
    total_savings = 0

    st.subheader("🔌 Appliance-wise Consumption")

    for app in models:
        pred = round(models[app].predict(input_df)[0], 2)
        cost = round(pred * price_per_unit, 2)

        predictions[app] = pred
        costs[app] = cost

        # ===== OPTIMIZATION =====
        if pred > avg_usage[app] * 1.2:
            saved = (pred - avg_usage[app]) * price_per_unit
            total_savings += saved
            suggestion = f"⚠️ Save ₹{round(saved,2)}"
        else:
            suggestion = "✅ Optimal"

        total_units += pred
        total_cost += cost

        st.write(f"**{app.upper()}** → {pred} units | ₹{cost} | {suggestion}")

    # ===== TOTAL =====
    st.markdown("---")
    colA, colB, colC = st.columns(3)

    colA.metric("Total Units", round(total_units,2))
    colB.metric("Total Cost (₹)", round(total_cost,2))
    colC.metric("Potential Savings (₹)", round(total_savings,2))

    # ===== CHART DATA =====
    df_plot = pd.DataFrame({
        "Appliance": list(predictions.keys()),
        "Units": list(predictions.values()),
        "Cost": list(costs.values())
    }).set_index("Appliance")

    # ===== CHARTS =====
    st.markdown("## 📊 Visual Analysis")

    col1, col2 = st.columns(2)

    with col1:
        st.subheader("⚡ Energy Usage")
        st.bar_chart(df_plot["Units"])

    with col2:
        st.subheader("💰 Cost Breakdown")
        st.bar_chart(df_plot["Cost"])

    st.subheader("📈 Trend Overview")
    st.line_chart(df_plot)

    st.success(f"💡 You can save up to ₹{round(total_savings,2)} per day")