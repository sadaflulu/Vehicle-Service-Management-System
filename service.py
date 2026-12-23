import streamlit as st
from database import connect_database
from datetime import date
from decimal import Decimal


# ==========================================
# GET AVAILABLE DATA
# ==========================================

def get_service_data():

    db = connect_database()

    if not db:
        return None

    try:
        cursor = db.cursor()

        cursor.execute("""
            SELECT vehicle_id, registration_number, brand, model
            FROM vehicle
            ORDER BY vehicle_id
        """)
        vehicles = cursor.fetchall()

        cursor.execute("""
            SELECT mechanic_id, mechanic_name, specialization
            FROM mechanic
            ORDER BY mechanic_id
        """)
        mechanics = cursor.fetchall()

        cursor.execute("""
            SELECT service_type_id, service_name, estimated_cost
            FROM service_type
            ORDER BY service_type_id
        """)
        service_types = cursor.fetchall()

        return vehicles, mechanics, service_types

    except Exception as e:
        st.error(f"Error loading service data: {e}")
        return None

    finally:
        cursor.close()
        db.close()


# ==========================================
# ADD SERVICE
# ==========================================

def add_service():

    st.subheader("➕ Add New Service")

    data = get_service_data()

    if data is None:
        return

    vehicles, mechanics, service_types = data

    if not vehicles:
        st.warning("No vehicles available. Add a vehicle first.")
        return

    if not mechanics:
        st.warning("No mechanics available. Add a mechanic first.")
        return

    if not service_types:
        st.warning("No service types available.")
        return

    vehicle_options = {
        f"{v[1]} - {v[2]} {v[3]} (ID: {v[0]})": v[0]
        for v in vehicles
    }

    mechanic_options = {
        f"{m[1]} - {m[2]} (ID: {m[0]})": m[0]
        for m in mechanics
    }

    type_options = {
        f"{t[1]} (ID: {t[0]})": t[0]
        for t in service_types
    }

    with st.form("add_service_form"):

        vehicle_label = st.selectbox(
            "Select Vehicle",
            list(vehicle_options.keys())
        )

        service_date = st.date_input(
            "Service Date",
            value=date.today(),
            max_value=date.today()
        )

        service_cost = st.number_input(
            "Service Cost (₹)",
            min_value=0.0,
            value=0.0,
            step=100.0
        )

        has_next_date = st.checkbox(
            "Add Next Service Date"
        )

        next_service_date = None

        if has_next_date:

            next_service_date = st.date_input(
                "Next Service Date",
                value=date.today(),
                min_value=date.today()
            )

        mechanic_label = st.selectbox(
            "Select Mechanic",
            list(mechanic_options.keys())
        )

        type_label = st.selectbox(
            "Select Service Type",
            list(type_options.keys())
        )

        submitted = st.form_submit_button(
            "Add Service"
        )

        if submitted:

            if has_next_date and next_service_date <= service_date:
                st.error(
                    "Next service date must be after the service date."
                )
                return

            db = connect_database()

            if not db:
                return

            cursor = db.cursor()

            try:

                cursor.execute("""
                    INSERT INTO service
                    (
                        vehicle_id,
                        service_date,
                        service_cost,
                        next_service_date,
                        mechanic_id,
                        service_type_id
                    )
                    VALUES (%s, %s, %s, %s, %s, %s)
                """, (
                    vehicle_options[vehicle_label],
                    service_date,
                    Decimal(str(service_cost)),
                    next_service_date,
                    mechanic_options[mechanic_label],
                    type_options[type_label]
                ))

                db.commit()

                st.success(
                    f"Service added successfully! Service ID: {cursor.lastrowid}"
                )

            except Exception as e:

                db.rollback()
                st.error(f"Error adding service: {e}")

            finally:
                cursor.close()
                db.close()


# ==========================================
# VIEW SERVICES
# ==========================================

def view_services():

    st.subheader("📋 All Service Records")

    db = connect_database()

    if not db:
        return

    cursor = db.cursor()

    try:

        cursor.execute("""
            SELECT
                s.service_id,
                v.registration_number,
                s.service_date,
                s.service_cost,
                s.next_service_date,
                m.mechanic_name,
                st.service_name
            FROM service s
            JOIN vehicle v
                ON s.vehicle_id = v.vehicle_id
            JOIN mechanic m
                ON s.mechanic_id = m.mechanic_id
            JOIN service_type st
                ON s.service_type_id = st.service_type_id
            ORDER BY s.service_date DESC
        """)

        records = cursor.fetchall()

        if records:

            columns = [
                "Service ID",
                "Registration Number",
                "Service Date",
                "Service Cost",
                "Next Service Date",
                "Mechanic",
                "Service Type"
            ]

            st.dataframe(
                [dict(zip(columns, row)) for row in records],
                use_container_width=True,
                hide_index=True
            )

            st.success(f"Total service records: {len(records)}")

        else:
            st.info("No service records found.")

    except Exception as e:
        st.error(f"Error viewing services: {e}")

    finally:
        cursor.close()
        db.close()


# ==========================================
# UPDATE SERVICE
# ==========================================

def update_service():

    st.subheader("✏️ Update Service")

    db = connect_database()

    if not db:
        return

    cursor = db.cursor()

    try:

        cursor.execute("""
            SELECT
                s.service_id,
                v.registration_number,
                s.service_date,
                s.service_cost,
                s.next_service_date,
                s.mechanic_id,
                s.service_type_id
            FROM service s
            JOIN vehicle v
                ON s.vehicle_id = v.vehicle_id
            ORDER BY s.service_id
        """)

        records = cursor.fetchall()

        if not records:
            st.info("No service records available.")
            return

        options = {
            f"Service ID {r[0]} - {r[1]} - {r[2]}": r
            for r in records
        }

        selected = st.selectbox(
            "Select Service",
            list(options.keys())
        )

        record = options[selected]

        cursor.execute("""
            SELECT mechanic_id, mechanic_name
            FROM mechanic
        """)
        mechanics = cursor.fetchall()

        cursor.execute("""
            SELECT service_type_id, service_name
            FROM service_type
        """)
        service_types = cursor.fetchall()

        if not mechanics or not service_types:
            st.warning("Mechanics or service types are unavailable.")
            return

        mechanic_options = {
            f"{m[1]} (ID: {m[0]})": m[0]
            for m in mechanics
        }

        type_options = {
            f"{t[1]} (ID: {t[0]})": t[0]
            for t in service_types
        }

        mechanic_label = next(
            (k for k, v in mechanic_options.items() if v == record[5]),
            None
        )

        type_label = next(
            (k for k, v in type_options.items() if v == record[6]),
            None
        )

        with st.form("update_service_form"):

            service_date = st.date_input(
                "Service Date",
                value=record[2],
                max_value=date.today()
            )

            service_cost = st.number_input(
                "Service Cost (₹)",
                min_value=0.0,
                value=float(record[3]),
                step=100.0
            )

            has_next_date = st.checkbox(
                "Add Next Service Date",
                value=record[4] is not None
            )

            next_service_date = None

            if has_next_date:

                next_service_date = st.date_input(
                    "Next Service Date",
                    value=record[4] or date.today()
                )

            selected_mechanic = st.selectbox(
                "Mechanic",
                list(mechanic_options.keys()),
                index=list(mechanic_options.keys()).index(mechanic_label)
            )

            selected_type = st.selectbox(
                "Service Type",
                list(type_options.keys()),
                index=list(type_options.keys()).index(type_label)
            )

            submitted = st.form_submit_button(
                "Update Service"
            )

            if submitted:

                if has_next_date and next_service_date <= service_date:
                    st.error(
                        "Next service date must be after the service date."
                    )
                    return

                cursor.execute("""
                    UPDATE service
                    SET
                        service_date = %s,
                        service_cost = %s,
                        next_service_date = %s,
                        mechanic_id = %s,
                        service_type_id = %s
                    WHERE service_id = %s
                """, (
                    service_date,
                    Decimal(str(service_cost)),
                    next_service_date,
                    mechanic_options[selected_mechanic],
                    type_options[selected_type],
                    record[0]
                ))

                db.commit()

                st.success("Service updated successfully!")

    except Exception as e:

        db.rollback()
        st.error(f"Error updating service: {e}")

    finally:
        cursor.close()
        db.close()


# ==========================================
# DELETE SERVICE
# ==========================================

def delete_service():

    st.subheader("🗑️ Delete Service")

    db = connect_database()

    if not db:
        return

    cursor = db.cursor()

    try:

        cursor.execute("""
            SELECT
                s.service_id,
                v.registration_number,
                s.service_date,
                s.service_cost
            FROM service s
            JOIN vehicle v
                ON s.vehicle_id = v.vehicle_id
            ORDER BY s.service_id
        """)

        records = cursor.fetchall()

        if not records:
            st.info("No service records available.")
            return

        options = {
            f"Service ID {r[0]} - {r[1]} - {r[2]}": r
            for r in records
        }

        selected = st.selectbox(
            "Select Service to Delete",
            list(options.keys())
        )

        record = options[selected]

        st.write("### Service Details")

        st.write("Service ID:", record[0])
        st.write("Registration Number:", record[1])
        st.write("Service Date:", record[2])
        st.write("Service Cost:", record[3])

        cursor.execute("""
            SELECT payment_id
            FROM payment
            WHERE service_id = %s
        """, (record[0],))

        payment = cursor.fetchone()

        if payment:

            st.warning(
                "This service cannot be deleted because a payment is linked to it."
            )

        else:

            confirm = st.checkbox(
                "I confirm that I want to delete this service."
            )

            if st.button("Delete Service"):

                if not confirm:
                    st.warning("Please confirm before deleting.")

                else:

                    cursor.execute("""
                        DELETE FROM service
                        WHERE service_id = %s
                    """, (record[0],))

                    db.commit()

                    st.success("Service deleted successfully!")

    except Exception as e:

        db.rollback()
        st.error(f"Error deleting service: {e}")

    finally:
        cursor.close()
        db.close()
# ==========================================
# VIEW MY SERVICES (CUSTOMER)
# ==========================================

def view_my_services(customer_id):

    st.subheader("My Service History")

    db = connect_database()

    if not db:
        return

    cursor = db.cursor()

    try:

        cursor.execute("""
            SELECT
                s.service_id,
                v.registration_number,
                st.service_name,
                s.service_date,
                s.service_cost,
                s.next_service_date,
                m.mechanic_name

            FROM service s

            JOIN vehicle v
                ON s.vehicle_id = v.vehicle_id

            JOIN service_type st
                ON s.service_type_id = st.service_type_id

            JOIN mechanic m
                ON s.mechanic_id = m.mechanic_id

            WHERE v.customer_id = %s

            ORDER BY s.service_date DESC
        """, (customer_id,))

        services = cursor.fetchall()

        if services:

            columns = [
                "Service ID",
                "Vehicle Number",
                "Service Type",
                "Service Date",
                "Service Cost",
                "Next Service Date",
                "Mechanic"
            ]

            st.dataframe(
                [dict(zip(columns, row)) for row in services],
                use_container_width=True,
                hide_index=True
            )

            st.success(
                f"Total Service Records: {len(services)}"
            )

        else:

            st.info("No service records found for your vehicles.")

    except Exception as e:

        st.error(f"Error viewing your services: {e}")

    finally:

        cursor.close()
        db.close()