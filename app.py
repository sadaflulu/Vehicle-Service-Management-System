import streamlit as st

from database import connect_database
from login import login_user, create_customer_account, create_staff
from dashboard import view_dashboard
from customer import (
    add_customer,
    view_customers,
    update_customer,
    delete_customer,
    manage_contacts
)
from vehicle import (
    add_vehicle,
    view_vehicles,
    update_vehicle,
    delete_vehicle,
    view_my_vehicles
)
from service import (
    add_service,
    view_services,
    update_service,
    delete_service,
    view_my_services
)
from mechanic import (
    add_mechanic,
    view_mechanics,
    update_mechanic,
    delete_mechanic
)
from payment import (
    add_payment,
    view_payments,
    update_payment,
    delete_payment,
    view_my_payments
)


# ==========================================
# PAGE CONFIGURATION
# ==========================================

st.set_page_config(
    page_title="Vehicle Service Management System",
    page_icon="🚗",
    layout="wide"
)


# ==========================================
# SESSION STATE
# ==========================================

if "logged_in" not in st.session_state:
    st.session_state.logged_in = False

if "user" not in st.session_state:
    st.session_state.user = None

if "dark_mode" not in st.session_state:
    st.session_state.dark_mode = False


# ==========================================
# LIGHT / DARK MODE
# ==========================================

def apply_theme():
    st.sidebar.markdown("### Appearance")

    dark_mode = st.sidebar.toggle(
        "Dark Mode",
        key="dark_mode"
    )

    if dark_mode:
        background = "#121212"
        sidebar = "#1E1E1E"
        text = "#FFFFFF"
        secondary = "#2A2A2A"
        border = "#444444"
        button_bg = "#FFFFFF"
        button_text = "#000000"
    else:
        background = "#FFFFFF"
        sidebar = "#F2F2F2"
        text = "#111111"
        secondary = "#F5F5F5"
        border = "#DDDDDD"
        button_bg = "#000000"
        button_text = "#FFFFFF"

    st.markdown(f"""
    <style>
    .stApp {{
        background-color: {background};
        color: {text};
    }}

    [data-testid="stSidebar"] {{
        background-color: {sidebar};
    }}

    .stApp, .stApp p, .stApp label,
    .stApp h1, .stApp h2, .stApp h3 {{
        color: {text};
    }}

    .stButton > button {{
        background-color: {button_bg};
        color: {button_text};
        border: 1px solid {border};
        border-radius: 8px;
    }}

    .stButton > button:hover {{
        border-color: {text};
        color: {button_text};
    }}

    input, textarea {{
        background-color: {secondary} !important;
        color: {text} !important;
        border: 1px solid {border} !important;
    }}

    div[data-baseweb="select"] > div {{
        background-color: {secondary};
        color: {text};
        border-color: {border};
    }}

    div[data-testid="stMetric"] {{
        background-color: {secondary};
        border: 1px solid {border};
        padding: 15px;
        border-radius: 10px;
    }}
    </style>
    """, unsafe_allow_html=True)


# ==========================================
# LOGIN PAGE
# ==========================================

def login_page():
    st.title("🚗 Vehicle Service Management System")

    login_tab, signup_tab = st.tabs(
        ["Login", "Create Customer Account"]
    )

    with login_tab:
        st.subheader("Login to Your Account")
        st.write("Please enter your username and password.")

        with st.form("login_form"):
            username = st.text_input("Username", key="login_username")
            password = st.text_input(
                "Password",
                type="password",
                key="login_password"
            )
            login_button = st.form_submit_button("Login")

        if login_button:
            if not username or not password:
                st.warning("Please enter both username and password.")
            else:
                user = login_user(username, password)

                if user:
                    st.session_state.logged_in = True
                    st.session_state.user = user
                    st.success("Login successful!")
                    st.rerun()
                else:
                    st.error("Invalid username or password.")

    with signup_tab:
        st.subheader("Create Customer Account")
        st.info(
            "You must already be registered as a customer by the "
            "service centre. Enter your Customer ID below."
        )

        with st.form("customer_signup_form"):
            customer_id = st.number_input(
                "Customer ID",
                min_value=1,
                step=1
            )
            registered_email = st.text_input("Registered Email Address")
            new_username = st.text_input(
                "Choose Username",
                key="signup_username"
            )
            new_password = st.text_input(
                "Choose Password",
                type="password",
                key="signup_password"
            )
            confirm_password = st.text_input(
                "Confirm Password",
                type="password"
            )
            signup_button = st.form_submit_button("Create Account")

        if signup_button:
            if (
                not registered_email.strip()
                or not new_username.strip()
                or not new_password
            ):
                st.warning("Please fill in all fields.")
            elif new_password != confirm_password:
                st.error("Passwords do not match.")
            elif len(new_password) < 8:
                st.error("Password must contain at least 8 characters.")
            else:
                success, message = create_customer_account(
                    int(customer_id),
                    new_username,
                    new_password,
                    registered_email
                )

                if success:
                    st.success(message + " You can now log in.")
                else:
                    st.error(message)


# ==========================================
# ROLE-BASED NAVIGATION
# ==========================================

def get_menu_options(role):
    """Return only the pages that the logged-in role may access."""

    if role == "Admin":
        return [
            "Dashboard",
            "Customers",
            "Vehicles",
            "Services",
            "Mechanics",
            "Payments",
            "Create Staff Account"
        ]

    if role == "Staff":
        return [
            "Dashboard",
            "Customers",
            "Vehicles",
            "Services",
            "Mechanics",
            "Payments"
        ]

    if role == "Customer":
        return [
            "Dashboard",
            "My Vehicles",
            "My Services",
            "My Payments"
        ]

    return []


# ==========================================
# MAIN APPLICATION
# ==========================================

def main_application():
    user = st.session_state.user
    role = user.get("role")

    st.title("🚗 Vehicle Service Management System")

    st.sidebar.title("User Information")
    st.sidebar.write("Username:", user["username"])
    st.sidebar.write("Role:", role)

    if st.sidebar.button("Logout"):
        st.session_state.logged_in = False
        st.session_state.user = None
        st.rerun()

    menu_options = get_menu_options(role)

    if not menu_options:
        st.error("Invalid user role.")
        return

    menu = st.sidebar.selectbox("Navigation", menu_options)

    st.header(menu)

    # --------------------------------------
    # DASHBOARD
    # --------------------------------------

    if menu == "Dashboard":
        view_dashboard()

    # --------------------------------------
    # CREATE STAFF ACCOUNT - ADMIN ONLY
    # --------------------------------------

    elif menu == "Create Staff Account":
        if role != "Admin":
            st.error("Access denied. Only Admin can create Staff accounts.")
            return

        st.subheader("Create Staff Login")

        with st.form("create_staff_form"):
            staff_username = st.text_input("Staff Username")
            staff_password = st.text_input(
                "Staff Password",
                type="password"
            )
            staff_confirm = st.text_input(
                "Confirm Staff Password",
                type="password"
            )
            create_staff_button = st.form_submit_button(
                "Create Staff Account"
            )

        if create_staff_button:
            if not staff_username.strip() or not staff_password:
                st.warning("Please enter a username and password.")
            elif staff_password != staff_confirm:
                st.error("Passwords do not match.")
            elif len(staff_password) < 8:
                st.error("Password must contain at least 8 characters.")
            else:
                success, message = create_staff(
                    staff_username,
                    staff_password
                )

                if success:
                    st.success(message)
                else:
                    st.error(message)

    # --------------------------------------
    # CUSTOMERS
    # Admin: Add, View, Update, Delete, Manage contacts
    # Staff: Add, View, Update, Manage contacts
    # --------------------------------------

    elif menu == "Customers":
        if role not in ["Admin", "Staff"]:
            st.error("Access denied.")
            return

        customer_options = [
            "Add Customer",
            "View Customers",
            "Update Customer",
            "Manage Phone and Email"
        ]

        if role == "Admin":
            customer_options.append("Delete Customer")

        customer_menu = st.selectbox(
            "Customer Management",
            customer_options
        )

        if customer_menu == "Add Customer":
            add_customer()
        elif customer_menu == "View Customers":
            view_customers()
        elif customer_menu == "Update Customer":
            update_customer()
        elif customer_menu == "Manage Phone and Email":
            manage_contacts()
        elif customer_menu == "Delete Customer":
            if role != "Admin":
                st.error("Only Admin can delete customers.")
            else:
                delete_customer()

    # --------------------------------------
    # VEHICLES
    # Admin: Add, View, Update, Delete
    # Staff: Add, View, Update
    # --------------------------------------

    elif menu == "Vehicles":
        if role not in ["Admin", "Staff"]:
            st.error("Access denied.")
            return

        vehicle_options = [
            "Add Vehicle",
            "View Vehicles",
            "Update Vehicle"
        ]

        if role == "Admin":
            vehicle_options.append("Delete Vehicle")

        vehicle_menu = st.selectbox(
            "Vehicle Management",
            vehicle_options
        )

        if vehicle_menu == "Add Vehicle":
            add_vehicle()
        elif vehicle_menu == "View Vehicles":
            view_vehicles()
        elif vehicle_menu == "Update Vehicle":
            update_vehicle()
        elif vehicle_menu == "Delete Vehicle":
            if role != "Admin":
                st.error("Only Admin can delete vehicles.")
            else:
                delete_vehicle()

    # --------------------------------------
    # SERVICES
    # Admin: Add, View, Update, Delete
    # Staff: Add, View, Update
    # --------------------------------------

    elif menu == "Services":
        if role not in ["Admin", "Staff"]:
            st.error("Access denied.")
            return

        service_options = [
            "Add Service",
            "View Services",
            "Update Service"
        ]

        if role == "Admin":
            service_options.append("Delete Service")

        service_menu = st.selectbox(
            "Service Management",
            service_options
        )

        if service_menu == "Add Service":
            add_service()
        elif service_menu == "View Services":
            view_services()
        elif service_menu == "Update Service":
            update_service()
        elif service_menu == "Delete Service":
            if role != "Admin":
                st.error("Only Admin can delete services.")
            else:
                delete_service()

    # --------------------------------------
    # MECHANICS
    # Admin: Add, View, Update, Delete
    # Staff: View only
    # --------------------------------------

    elif menu == "Mechanics":
        if role not in ["Admin", "Staff"]:
            st.error("Access denied.")
            return

        if role == "Admin":
            mechanic_options = [
                "Add Mechanic",
                "View Mechanics",
                "Update Mechanic",
                "Delete Mechanic"
            ]
        else:
            mechanic_options = ["View Mechanics"]

        mechanic_menu = st.selectbox(
            "Mechanic Management",
            mechanic_options
        )

        if mechanic_menu == "Add Mechanic":
            add_mechanic()
        elif mechanic_menu == "View Mechanics":
            view_mechanics()
        elif mechanic_menu == "Update Mechanic":
            if role != "Admin":
                st.error("Only Admin can update mechanic records.")
            else:
                update_mechanic()
        elif mechanic_menu == "Delete Mechanic":
            if role != "Admin":
                st.error("Only Admin can delete mechanic records.")
            else:
                delete_mechanic()

    # --------------------------------------
    # PAYMENTS
    # Admin: Add, View, Update, Delete
    # Staff: Add, View
    # --------------------------------------

    elif menu == "Payments":
        if role not in ["Admin", "Staff"]:
            st.error("Access denied.")
            return

        if role == "Admin":
            payment_options = [
                "Add Payment",
                "View Payments",
                "Update Payment",
                "Delete Payment"
            ]
        else:
            payment_options = [
                "Add Payment",
                "View Payments"
            ]

        payment_menu = st.selectbox(
            "Payment Management",
            payment_options
        )

        if payment_menu == "Add Payment":
            add_payment()
        elif payment_menu == "View Payments":
            view_payments()
        elif payment_menu == "Update Payment":
            if role != "Admin":
                st.error("Only Admin can update payments.")
            else:
                update_payment()
        elif payment_menu == "Delete Payment":
            if role != "Admin":
                st.error("Only Admin can delete payments.")
            else:
                delete_payment()

    # --------------------------------------
    # CUSTOMER SELF-SERVICE PAGES
    # --------------------------------------

    elif menu == "My Vehicles":
        if role != "Customer":
            st.error("Access denied.")
            return
        view_my_vehicles(user["customer_id"])

    elif menu == "My Services":
        if role != "Customer":
            st.error("Access denied.")
            return
        view_my_services(user["customer_id"])

    elif menu == "My Payments":
        if role != "Customer":
            st.error("Access denied.")
            return
        view_my_payments(user["customer_id"])


# ==========================================
# APPLICATION START
# ==========================================

apply_theme()

if st.session_state.logged_in:
    main_application()
else:
    login_page()
