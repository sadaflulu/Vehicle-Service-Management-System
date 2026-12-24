import streamlit as st
from database import connect_database


def view_dashboard():

    st.title("📊 Vehicle Service Dashboard")
    st.write("Overview of your Vehicle Service Management System.")

    db = connect_database()

    if not db:
        st.error("Unable to connect to the database.")
        return

    cursor = db.cursor()

    try:

        # Total Customers
        cursor.execute("SELECT COUNT(*) FROM customer")
        customers = cursor.fetchone()[0]

        # Total Vehicles
        cursor.execute("SELECT COUNT(*) FROM vehicle")
        vehicles = cursor.fetchone()[0]

        # Total Services
        cursor.execute("SELECT COUNT(*) FROM service")
        services = cursor.fetchone()[0]

        # Total Mechanics
        cursor.execute("SELECT COUNT(*) FROM mechanic")
        mechanics = cursor.fetchone()[0]

        # Total Payments
        cursor.execute("SELECT COUNT(*) FROM payment")
        payments = cursor.fetchone()[0]

        # Paid Amount
        cursor.execute("""
            SELECT COALESCE(SUM(payment_amount), 0)
            FROM payment
            WHERE payment_status = 'Paid'
        """)
        paid_amount = cursor.fetchone()[0]

        # Pending Amount
        cursor.execute("""
            SELECT COALESCE(SUM(payment_amount), 0)
            FROM payment
            WHERE payment_status = 'Pending'
        """)
        pending_amount = cursor.fetchone()[0]

        st.subheader("System Summary")

        col1, col2, col3 = st.columns(3)

        col1.metric("Total Customers", customers)
        col2.metric("Total Vehicles", vehicles)
        col3.metric("Total Services", services)

        col4, col5, col6 = st.columns(3)

        col4.metric("Total Mechanics", mechanics)
        col5.metric("Total Payments", payments)

        st.subheader("Payment Summary")

        pay1, pay2 = st.columns(2)

        pay1.metric("Total Paid Amount", f"₹ {paid_amount:,.2f}")
        pay2.metric("Total Pending Amount", f"₹ {pending_amount:,.2f}")

    except Exception as e:

        st.error(f"Dashboard Error: {e}")

    finally:

        cursor.close()
        db.close()
