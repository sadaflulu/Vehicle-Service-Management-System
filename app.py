import streamlit as st
import ui

from login import (
    login_user,
    create_customer_account,
    create_staff
)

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
# USER DATA NORMALIZATION
# ==========================================

def normalize_user(user):

    if isinstance(user, dict):
        return user

    if isinstance(user, (tuple, list)) and len(user) >= 3:

        return {
            "user_id": user[0],
            "username": user[1],
            "role": user[2],
            "customer_id": user[3] if len(user) > 3 else None
        }

    return None


# ==========================================
# LIGHT / DARK MODE
# ==========================================

def apply_theme():

    st.sidebar.markdown("### Appearance")

    dark_mode = st.sidebar.toggle(
        "Dark Mode",
        key="dark_mode"
    )

    ui.inject_css(dark_mode)


# ==========================================
# LOGIN PAGE
# ==========================================

def login_page():

    brand, panel = st.columns([1.1, 1], gap="large")

    with brand:
        ui.hero()

    login_tab, signup_tab = panel.tabs([
        "Login",
        "Create Customer Account"
    ])

    # ======================================
    # LOGIN
    # ======================================

    with login_tab:

        st.subheader("Login to Your Account")

        with st.form("login_form"):

            username = st.text_input(
                "Username",
                key="login_username"
            )

            password = st.text_input(
                "Password",
                type="password",
                key="login_password"
            )

            login_button = st.form_submit_button("Login")

        if login_button:

            if not username.strip() or not password:

                st.warning(
                    "Please enter both username and password."
                )

            else:

                user = login_user(username, password)

                if user:

                    normalized_user = normalize_user(user)

                    if not normalized_user:

                        st.error("Invalid login information.")

                    elif normalized_user.get("role") not in [
                        "Admin",
                        "Staff",
                        "Customer"
                    ]:

                        st.error("Invalid user role.")

                    else:

                        st.session_state.user = normalized_user
                        st.session_state.logged_in = True

                        st.success("Login successful!")

                        st.rerun()

                else:

                    st.error("Invalid username or password.")

    # ======================================
    # CUSTOMER SELF REGISTRATION
    # ======================================

    with signup_tab:

        st.subheader("Create Customer Account")

        st.info(
            "You must already be registered as a customer "
            "by the service centre. Enter your existing "
            "Customer ID and registered email."
        )

        with st.form("customer_signup_form"):

            customer_id = st.number_input(
                "Customer ID",
                min_value=1,
                step=1
            )

            registered_email = st.text_input(
                "Registered Email Address"
            )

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

            signup_button = st.form_submit_button(
                "Create Account"
            )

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

                st.error(
                    "Password must contain at least 8 characters."
                )

            else:

                success, message = create_customer_account(
                    int(customer_id),
                    new_username.strip(),
                    new_password,
                    registered_email.strip()
                )

                if success:

                    st.success(
                        message + " You can now log in."
                    )

                else:

                    st.error(message)


# ==========================================
# ROLE-BASED NAVIGATION
# ==========================================

def get_menu_options(role):

    if role == "Admin":

        return [
            "Dashboard",
            "Account Management",
            "Customers",
            "Vehicles",
            "Services",
            "Mechanics",
            "Payments"
        ]

    elif role == "Staff":

        return [
            "Dashboard",
            "Customers",
            "Vehicles",
            "Services",
            "Mechanics",
            "Payments"
        ]

    elif role == "Customer":

        return [
            "Dashboard",
            "My Vehicles",
            "My Services",
            "My Payments"
        ]

    return []


# ==========================================
# ACCOUNT MANAGEMENT
# ADMIN ONLY
# ==========================================

def account_management():

    st.subheader("👤 Account Management")

    st.write(
        "Create login accounts for Staff and existing Customers."
    )

    staff_tab, customer_tab = st.tabs([
        "Create Staff Account",
        "Create Customer Account"
    ])

    # ======================================
    # CREATE STAFF ACCOUNT
    # ======================================

    with staff_tab:

        st.subheader("Create Staff Account")

        with st.form("admin_create_staff"):

            staff_username = st.text_input(
                "Staff Username"
            )

            staff_password = st.text_input(
                "Staff Password",
                type="password"
            )

            staff_confirm = st.text_input(
                "Confirm Password",
                type="password"
            )

            staff_submit = st.form_submit_button(
                "Create Staff Account"
            )

        if staff_submit:

            if not staff_username.strip() or not staff_password:

                st.warning("All fields are required.")

            elif staff_password != staff_confirm:

                st.error("Passwords do not match.")

            elif len(staff_password) < 8:

                st.error(
                    "Password must contain at least 8 characters."
                )

            else:

                success, message = create_staff(
                    staff_username.strip(),
                    staff_password
                )

                if success:

                    st.success(message)

                else:

                    st.error(message)

    # ======================================
    # CREATE CUSTOMER ACCOUNT
    # ======================================

    with customer_tab:

        st.subheader("Create Customer Account")

        st.info(
            "Enter an existing Customer ID and its registered email."
        )

        with st.form("admin_create_customer"):

            customer_id = st.number_input(
                "Customer ID",
                min_value=1,
                step=1,
                key="admin_customer_id"
            )

            customer_email = st.text_input(
                "Registered Email",
                key="admin_customer_email"
            )

            customer_username = st.text_input(
                "Choose Username",
                key="admin_customer_username"
            )

            customer_password = st.text_input(
                "Choose Password",
                type="password",
                key="admin_customer_password"
            )

            customer_confirm = st.text_input(
                "Confirm Password",
                type="password",
                key="admin_customer_confirm"
            )

            customer_submit = st.form_submit_button(
                "Create Customer Account"
            )

        if customer_submit:

            if (
                not customer_email.strip()
                or not customer_username.strip()
                or not customer_password
            ):

                st.warning("Please fill in all fields.")

            elif customer_password != customer_confirm:

                st.error("Passwords do not match.")

            elif len(customer_password) < 8:

                st.error(
                    "Password must contain at least 8 characters."
                )

            else:

                success, message = create_customer_account(
                    int(customer_id),
                    customer_username.strip(),
                    customer_password,
                    customer_email.strip()
                )

                if success:

                    st.success(message)

                else:

                    st.error(message)


# ==========================================
# MAIN APPLICATION
# ==========================================

def main_application():

    user = normalize_user(st.session_state.user)

    if not user:

        st.error("Invalid user session.")

        st.session_state.logged_in = False
        st.session_state.user = None

        st.rerun()
        return

    role = user["role"]

    # ======================================
    # SIDEBAR
    # ======================================

    ui.user_card(user['username'], role)

    if st.sidebar.button("Logout", use_container_width=True):

        st.session_state.logged_in = False
        st.session_state.user = None

        st.rerun()

    menu_options = get_menu_options(role)

    if not menu_options:

        st.error("Invalid user role.")
        return

    icons = {
        "Dashboard": "dashboard", "Account Management": "manage_accounts",
        "Customers": "group", "Vehicles": "directions_car",
        "Services": "build", "Mechanics": "engineering",
        "Payments": "payments", "My Vehicles": "directions_car",
        "My Services": "build", "My Payments": "payments"
    }

    menu = st.sidebar.radio(
        "Navigation",
        menu_options,
        format_func=lambda item: f":material/{icons[item]}: {item}"
    )

    ui.banner(menu)

    # ==========================================
    # DASHBOARD
    # ==========================================

    if menu == "Dashboard":

        view_dashboard()

    # ==========================================
    # ACCOUNT MANAGEMENT
    # ADMIN ONLY
    # ==========================================

    elif menu == "Account Management":

        if role != "Admin":

            st.error("Access denied.")

        else:

            account_management()

    # ==========================================
    # CUSTOMERS
    # ==========================================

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

        customer_menu = st.radio(
            "Customer Management",
            customer_options,
            horizontal=True
        )

        ui.action_style(customer_menu)

        if customer_menu == "Add Customer":

            add_customer()

        elif customer_menu == "View Customers":

            view_customers()

        elif customer_menu == "Update Customer":

            update_customer()

        elif customer_menu == "Manage Phone and Email":

            manage_contacts()

        elif customer_menu == "Delete Customer":

            if role == "Admin":
                delete_customer()
            else:
                st.error("Only Admin can delete customers.")

    # ==========================================
    # VEHICLES
    # ==========================================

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

        vehicle_menu = st.radio(
            "Vehicle Management",
            vehicle_options,
            horizontal=True
        )

        ui.action_style(vehicle_menu)

        if vehicle_menu == "Add Vehicle":

            add_vehicle()

        elif vehicle_menu == "View Vehicles":

            view_vehicles()

        elif vehicle_menu == "Update Vehicle":

            update_vehicle()

        elif vehicle_menu == "Delete Vehicle":

            if role == "Admin":
                delete_vehicle()
            else:
                st.error("Only Admin can delete vehicles.")

    # ==========================================
    # SERVICES
    # ==========================================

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

        service_menu = st.radio(
            "Service Management",
            service_options,
            horizontal=True
        )

        ui.action_style(service_menu)

        if service_menu == "Add Service":

            add_service()

        elif service_menu == "View Services":

            view_services()

        elif service_menu == "Update Service":

            update_service()

        elif service_menu == "Delete Service":

            if role == "Admin":
                delete_service()
            else:
                st.error("Only Admin can delete services.")

    # ==========================================
    # MECHANICS
    # ==========================================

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

            mechanic_options = [
                "View Mechanics"
            ]

        mechanic_menu = st.radio(
            "Mechanic Management",
            mechanic_options,
            horizontal=True
        )

        ui.action_style(mechanic_menu)

        if mechanic_menu == "Add Mechanic":

            add_mechanic()

        elif mechanic_menu == "View Mechanics":

            view_mechanics()

        elif mechanic_menu == "Update Mechanic":

            if role == "Admin":
                update_mechanic()
            else:
                st.error("Access denied.")

        elif mechanic_menu == "Delete Mechanic":

            if role == "Admin":
                delete_mechanic()
            else:
                st.error("Access denied.")

    # ==========================================
    # PAYMENTS
    # ==========================================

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

        payment_menu = st.radio(
            "Payment Management",
            payment_options,
            horizontal=True
        )

        ui.action_style(payment_menu)

        if payment_menu == "Add Payment":

            add_payment()

        elif payment_menu == "View Payments":

            view_payments()

        elif payment_menu == "Update Payment":

            if role == "Admin":
                update_payment()
            else:
                st.error("Access denied.")

        elif payment_menu == "Delete Payment":

            if role == "Admin":
                delete_payment()
            else:
                st.error("Access denied.")

    # ==========================================
    # CUSTOMER SELF-SERVICE
    # ==========================================

    elif menu == "My Vehicles":

        if role != "Customer":

            st.error("Access denied.")
            return

        customer_id = user.get("customer_id")

        if customer_id is None:

            st.error(
                "Your account is not linked to a Customer ID."
            )

        else:

            view_my_vehicles(customer_id)

    elif menu == "My Services":

        if role != "Customer":

            st.error("Access denied.")
            return

        customer_id = user.get("customer_id")

        if customer_id is None:

            st.error(
                "Your account is not linked to a Customer ID."
            )

        else:

            view_my_services(customer_id)

    elif menu == "My Payments":

        if role != "Customer":

            st.error("Access denied.")
            return

        customer_id = user.get("customer_id")

        if customer_id is None:

            st.error(
                "Your account is not linked to a Customer ID."
            )

        else:

            view_my_payments(customer_id)


# ==========================================
# APPLICATION START
# ==========================================

apply_theme()

if st.session_state.logged_in:

    main_application()

else:

    login_page()