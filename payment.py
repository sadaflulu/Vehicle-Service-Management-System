import streamlit as st
from database import connect_database
from datetime import date
from decimal import Decimal


PAYMENT_STATUSES = ["Pending", "Paid", "Failed"]

PAYMENT_METHODS = ["Cash", "Card", "UPI", "Net Banking"]


# ==========================================
# ADD PAYMENT
# ==========================================

def add_payment():

    st.subheader("➕ Add New Payment")

    db = connect_database()

    if not db:
        return

    cursor = db.cursor()

    try:

        cursor.execute("""
            SELECT
                s.service_id,
                s.service_cost,
                v.registration_number
            FROM service s
            JOIN vehicle v ON s.vehicle_id = v.vehicle_id
            ORDER BY s.service_id
        """)

        services = cursor.fetchall()

        if not services:
            st.info("No services available!")
            return

        cursor.execute("""
            SELECT service_id
            FROM payment
        """)

        paid_services = {row[0] for row in cursor.fetchall()}

        available_services = [
            row for row in services
            if row[0] not in paid_services
        ]

        if not available_services:
            st.info("All existing services already have payment records.")
            return

        options = {
            f"Service {s[0]} - {s[2]} - ₹{s[1]}": s
            for s in available_services
        }

        with st.form("add_payment_form"):

            selected = st.selectbox(
                "Select Service",
                list(options.keys())
            )

            service = options[selected]

            st.info(f"Service Cost: ₹{service[1]}")

            payment_date = st.date_input(
                "Payment Date",
                value=date.today(),
                max_value=date.today()
            )

            payment_amount = st.number_input(
                "Payment Amount (₹)",
                min_value=0.01,
                max_value=float(service[1]),
                value=float(service[1]),
                step=100.0
            )

            payment_status = st.selectbox(
                "Payment Status",
                PAYMENT_STATUSES
            )

            payment_method = st.selectbox(
                "Payment Method",
                PAYMENT_METHODS
            )

            submitted = st.form_submit_button("Add Payment")

            if submitted:

                amount = Decimal(str(payment_amount))
                cost = Decimal(str(service[1]))

                if amount > cost:
                    st.error("Payment cannot exceed service cost.")

                elif payment_status == "Paid" and amount != cost:
                    st.error(
                        "Paid amount must be equal to the service cost."
                    )

                else:

                    cursor.execute("""
                        INSERT INTO payment
                        (
                            service_id,
                            payment_date,
                            payment_amount,
                            payment_status,
                            payment_method
                        )
                        VALUES (%s, %s, %s, %s, %s)
                    """, (
                        service[0],
                        payment_date,
                        amount,
                        payment_status,
                        payment_method
                    ))

                    db.commit()

                    st.success("Payment added successfully!")

                    st.info(
                        f"Payment ID: {cursor.lastrowid}"
                    )

    except Exception as e:

        db.rollback()
        st.error(f"Error adding payment: {e}")

    finally:

        cursor.close()
        db.close()


# ==========================================
# VIEW PAYMENTS
# ==========================================

def view_payments():

    st.subheader("📋 Payment Details")

    db = connect_database()

    if not db:
        return

    cursor = db.cursor()

    try:

        cursor.execute("""
            SELECT
                p.payment_id,
                p.service_id,
                v.registration_number,
                p.payment_date,
                p.payment_amount,
                p.payment_status,
                p.payment_method
            FROM payment p
            JOIN service s
                ON p.service_id = s.service_id
            JOIN vehicle v
                ON s.vehicle_id = v.vehicle_id
            ORDER BY p.payment_id
        """)

        payments = cursor.fetchall()

        if payments:

            columns = [
                "Payment ID",
                "Service ID",
                "Vehicle Number",
                "Payment Date",
                "Amount",
                "Status",
                "Method"
            ]

            st.dataframe(
                [dict(zip(columns, row)) for row in payments],
                use_container_width=True,
                hide_index=True
            )

            st.success(f"Total Payments: {len(payments)}")

        else:

            st.info("No payment records found!")

    except Exception as e:

        st.error(f"Error viewing payments: {e}")

    finally:

        cursor.close()
        db.close()


# ==========================================
# UPDATE PAYMENT
# ==========================================

def update_payment():

    st.subheader("✏️ Update Payment")

    db = connect_database()

    if not db:
        return

    cursor = db.cursor()

    try:

        cursor.execute("""
            SELECT
                p.payment_id,
                p.service_id,
                p.payment_date,
                p.payment_amount,
                p.payment_status,
                p.payment_method,
                s.service_cost
            FROM payment p
            JOIN service s
                ON p.service_id = s.service_id
            ORDER BY p.payment_id
        """)

        payments = cursor.fetchall()

        if not payments:
            st.info("No payment records available!")
            return

        options = {
            f"Payment ID {p[0]} - Service {p[1]}": p
            for p in payments
        }

        selected = st.selectbox(
            "Select Payment",
            list(options.keys())
        )

        payment = options[selected]

        with st.form("update_payment_form"):

            payment_date = st.date_input(
                "Payment Date",
                value=payment[2],
                max_value=date.today()
            )

            payment_amount = st.number_input(
                "Payment Amount (₹)",
                min_value=0.01,
                max_value=float(payment[6]),
                value=float(payment[3]),
                step=100.0
            )

            payment_status = st.selectbox(
                "Payment Status",
                PAYMENT_STATUSES,
                index=PAYMENT_STATUSES.index(payment[4])
            )

            payment_method = st.selectbox(
                "Payment Method",
                PAYMENT_METHODS,
                index=PAYMENT_METHODS.index(payment[5])
            )

            submitted = st.form_submit_button("Update Payment")

            if submitted:

                amount = Decimal(str(payment_amount))
                cost = Decimal(str(payment[6]))

                if amount > cost:

                    st.error(
                        "Payment amount cannot exceed service cost."
                    )

                elif payment_status == "Paid" and amount != cost:

                    st.error(
                        "Paid amount must equal the service cost."
                    )

                else:

                    cursor.execute("""
                        UPDATE payment
                        SET
                            payment_date = %s,
                            payment_amount = %s,
                            payment_status = %s,
                            payment_method = %s
                        WHERE payment_id = %s
                    """, (
                        payment_date,
                        amount,
                        payment_status,
                        payment_method,
                        payment[0]
                    ))

                    db.commit()

                    st.success("Payment updated successfully!")

    except Exception as e:

        db.rollback()
        st.error(f"Error updating payment: {e}")

    finally:

        cursor.close()
        db.close()


# ==========================================
# DELETE PAYMENT
# ==========================================

def delete_payment():

    st.subheader("🗑️ Delete Payment")

    db = connect_database()

    if not db:
        return

    cursor = db.cursor()

    try:

        cursor.execute("""
            SELECT
                payment_id,
                service_id,
                payment_amount,
                payment_status,
                payment_method
            FROM payment
            ORDER BY payment_id
        """)

        payments = cursor.fetchall()

        if not payments:
            st.info("No payment records available!")
            return

        options = {
            f"Payment ID {p[0]} - Service {p[1]}": p
            for p in payments
        }

        selected = st.selectbox(
            "Select Payment to Delete",
            list(options.keys())
        )

        payment = options[selected]

        st.write("### Payment Details")

        st.write("Payment ID:", payment[0])
        st.write("Service ID:", payment[1])
        st.write("Amount:", payment[2])
        st.write("Status:", payment[3])
        st.write("Method:", payment[4])

        confirm = st.checkbox(
            "I confirm that I want to delete this payment."
        )

        if st.button("Delete Payment"):

            if not confirm:

                st.warning("Please confirm before deleting.")

            else:

                cursor.execute("""
                    DELETE FROM payment
                    WHERE payment_id = %s
                """, (payment[0],))

                db.commit()

                st.success("Payment deleted successfully!")

    except Exception as e:

        db.rollback()
        st.error(f"Error deleting payment: {e}")

    finally:

        cursor.close()
        db.close()
# ==========================================
# VIEW MY PAYMENTS (CUSTOMER)
# ==========================================

def view_my_payments(customer_id):

    st.subheader("My Payment History")

    db = connect_database()

    if not db:
        return

    cursor = db.cursor()

    try:

        cursor.execute("""
            SELECT
                p.payment_id,
                p.service_id,
                v.registration_number,
                p.payment_date,
                p.payment_amount,
                p.payment_status,
                p.payment_method

            FROM payment p

            JOIN service s
                ON p.service_id = s.service_id

            JOIN vehicle v
                ON s.vehicle_id = v.vehicle_id

            WHERE v.customer_id = %s

            ORDER BY p.payment_date DESC
        """, (customer_id,))

        payments = cursor.fetchall()

        if payments:

            columns = [
                "Payment ID",
                "Service ID",
                "Vehicle Number",
                "Payment Date",
                "Amount",
                "Status",
                "Payment Method"
            ]

            st.dataframe(
                [dict(zip(columns, row)) for row in payments],
                use_container_width=True,
                hide_index=True
            )

            st.success(
                f"Total Payment Records: {len(payments)}"
            )

        else:

            st.info("No payment records found.")

    except Exception as e:

        st.error(f"Error viewing your payments: {e}")

    finally:

        cursor.close()
        db.close()
