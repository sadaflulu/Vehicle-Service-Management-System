import streamlit as st

st.set_page_config(
    page_title="Vehicle Service Management System",
    page_icon="🚗",
    layout="wide"
)

st.title("🚗 Vehicle Service Management System")

st.write("Welcome to the Vehicle Service Management System!")

st.sidebar.title("Navigation")

menu = st.sidebar.selectbox(
    "Select Module",
    [
        "Dashboard",
        "Customers",
        "Vehicles",
        "Services",
        "Mechanics",
        "Payments"
    ]
)

st.header(menu)

if menu == "Dashboard":
    st.info("Dashboard will be implemented here.")

elif menu == "Customers":
    st.info("Customer management will be implemented here.")

elif menu == "Vehicles":
    st.info("Vehicle management will be implemented here.")

elif menu == "Services":
    st.info("Service management will be implemented here.")

elif menu == "Mechanics":
    st.info("Mechanic management will be implemented here.")

elif menu == "Payments":
    st.info("Payment management will be implemented here.")
