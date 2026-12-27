import streamlit as st
import pandas as pd
import matplotlib.pyplot as plt
from database import create_users_table, register_user, verify_user

# Initialize SQLite database
create_users_table()

st.set_page_config(page_title="Heart Disease Risk Prediction", layout="wide")

if "logged_in" not in st.session_state:
    st.session_state.logged_in = False
    st.session_state.username = ""

# --- LOGIN & SIGNUP PORTAL ---
if not st.session_state.logged_in:
    st.title("Heart Disease Risk Prediction System")
    st.write("Please log in or create an account to access the AI dashboard.")

    tab1, tab2 = st.tabs(["Login", "Sign Up"])

    with tab1:
        st.subheader("User Login")
        login_user = st.text_input("Username", key="login_user")
        login_pass = st.text_input("Password", type="password", key="login_pass")

        if st.button("Login"):
            if not login_user or not login_pass:
                st.warning("Please enter both username and password.")
            elif verify_user(login_user, login_pass):
                st.session_state.logged_in = True
                st.session_state.username = login_user
                st.rerun()
            else:
                st.error("Invalid username or password.")

    with tab2:
        st.subheader("Create a New Account")
        new_user = st.text_input("Choose a Username", key="new_user")
        new_email = st.text_input("Email Address", key="new_email")
        new_pass = st.text_input("Choose a Password (min 6 characters)", type="password", key="new_pass")

        if st.button("Sign Up"):
            if not new_user or not new_email or not new_pass:
                st.warning("All fields are required.")
            elif len(new_pass) < 6:
                st.warning("Password must be at least 6 characters long.")
            elif "@" not in new_email:
                st.warning("Please enter a valid email address.")
            elif register_user(new_user, new_email, new_pass):
                st.success("Account registered successfully! Switch to the Login tab to sign in.")
            else:
                st.error("Username already exists. Please choose a different username.")

# --- MAIN DASHBOARD ---
else:
    st.sidebar.success(f"Welcome, {st.session_state.username}!")
    page = st.sidebar.radio("Navigation", ["Dataset & Visualizations", "Risk Prediction Prototype"])

    if st.sidebar.button("Logout"):
        st.session_state.logged_in = False
        st.session_state.username = ""
        st.rerun()

    # Load actual dataset
    df = pd.read_csv("data/heart.csv")

    if page == "Dataset & Visualizations":
        st.title("Heart Disease Dataset Overview")
        st.write("Initial exploration and visual summary of patient clinical records.")

        col1, col2, col3 = st.columns(3)
        col1.metric("Total Patient Records", len(df))
        col2.metric("Total Features", df.shape[1])
        col3.metric("Model Stage", "Prototype UI")

        st.subheader("Dataset Preview (First 10 Rows)")
        st.dataframe(df.head(10))

        st.subheader("Patient Age Distribution")
        age_col = "Age" if "Age" in df.columns else "age"
        fig, ax = plt.subplots(figsize=(8, 4))
        df[age_col].hist(bins=15, ax=ax, color="steelblue", edgecolor="black")
        ax.set_xlabel("Age (Years)")
        ax.set_ylabel("Number of Patients")
        st.pyplot(fig)

    elif page == "Risk Prediction Prototype":
        st.title("Simulated Heart Disease Risk Checker")
        st.write("Enter clinical measurements below to simulate a prediction:")

        col1, col2 = st.columns(2)
        with col1:
            age = st.number_input("Age (Years)", min_value=18, max_value=100, value=50)
            resting_bp = st.number_input("Resting Blood Pressure (mm Hg)", min_value=80, max_value=220, value=120)
            cholesterol = st.number_input("Cholesterol (mg/dl)", min_value=100, max_value=600, value=200)
        with col2:
            max_hr = st.number_input("Maximum Heart Rate Achieved", min_value=60, max_value=220, value=150)
            chest_pain = st.selectbox("Chest Pain Type", ["ATA (Atypical Angina)", "NAP (Non-Anginal Pain)", "ASY (Asymptomatic)", "TA (Typical Angina)"])
            exercise_angina = st.selectbox("Exercise-Induced Angina", ["N (No)", "Y (Yes)"])

        if st.button("Predict Heart Disease Risk"):
            if resting_bp > 140 or cholesterol > 240 or "Y" in exercise_angina:
                st.error("Simulated Result: HIGH RISK of Heart Disease Detected")
            else:
                st.success("Simulated Result: LOW RISK of Heart Disease")
