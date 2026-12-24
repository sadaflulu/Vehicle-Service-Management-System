import streamlit as st
from database import connect_database


def view_dashboard():

    st.write("Overview of your Vehicle Service Management System.")

    db = connect_database()

    if db is None:
        st.error("Database connection failed.")
        return

    cursor = db.cursor()

    try:
        cursor.execute("SELECT COUNT(*) FROM customer")
        customers = cursor.fetchone()[0]

        cursor.execute("SELECT COUNT(*) FROM vehicle")
        vehicles = cursor.fetchone()[0]

        cursor.execute("SELECT COUNT(*) FROM service")
        services = cursor.fetchone()[0]

        cursor.execute("SELECT COUNT(*) FROM mechanic")
        mechanics = cursor.fetchone()[0]

        cursor.execute("SELECT COUNT(*) FROM payment")
        payments = cursor.fetchone()[0]

        cursor.execute("""
            SELECT COALESCE(SUM(payment_amount), 0)
            FROM payment
            WHERE payment_status = 'Paid'
        """)
        paid_amount = cursor.fetchone()[0]

        cursor.execute("""
            SELECT COALESCE(SUM(payment_amount), 0)
            FROM payment
            WHERE payment_status = 'Pending'
        """)
        pending_amount = cursor.fetchone()[0]

        st.subheader("System Summary")

        col1, col2, col3 = st.columns(3)
        col1.metric(":material/group: Total Customers", customers)
        col2.metric(":material/directions_car: Total Vehicles", vehicles)
        col3.metric(":material/build: Total Services", services)

        col4, col5 = st.columns(2)
        col4.metric(":material/engineering: Total Mechanics", mechanics)
        col5.metric(":material/receipt_long: Total Payments", payments)

        st.subheader("Payment Summary")

        pay1, pay2 = st.columns(2)
        pay1.metric(":material/check_circle: Total Paid Amount", f"₹ {paid_amount:,.2f}")
        pay2.metric(":material/schedule: Total Pending Amount", f"₹ {pending_amount:,.2f}")

        chart1, chart2 = st.columns(2)

        with chart1:
            st.subheader("Records by category")
            st.bar_chart(
                {
                    "Category": ["Customers", "Vehicles", "Services", "Mechanics", "Payments"],
                    "Records": [customers, vehicles, services, mechanics, payments]
                },
                x="Category", y="Records", color="#3b6fd4"
            )

        with chart2:
            st.subheader("Paid and pending (₹)")
            st.bar_chart(
                {
                    "Status": ["Paid", "Pending"],
                    "Amount": [float(paid_amount), float(pending_amount)]
                },
                x="Status", y="Amount", color="#f2a900"
            )

    except Exception as e:
        st.error(f"Dashboard Error: {e}")

    finally:
        cursor.close()
        db.close()