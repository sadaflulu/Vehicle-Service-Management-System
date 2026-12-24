import streamlit as st
import pandas as pd
from database import connect_database

FUEL_TYPES = ["Petrol", "Diesel", "CNG", "Electric", "Hybrid"]


# ==========================================
# VALIDATION FUNCTIONS
# ==========================================

def valid_registration(registration):
    return 6 <= len(registration) <= 20


def valid_brand(brand):
    return bool(brand) and all(
        char.isalpha() or char.isspace() for char in brand
    )


def valid_model(model):
    return bool(model) and any(char.isalpha() for char in model)


# ==========================================
# ADD VEHICLE
# ==========================================

def add_vehicle():

    st.subheader("Add Vehicle")

    db = connect_database()

    if db is None:
        st.error("Database connection failed.")
        return

    cursor = db.cursor()

    try:
        with st.form("add_vehicle_form"):

            customer_id = st.number_input(
                "Customer ID",
                min_value=1,
                step=1
            )

            registration_number = st.text_input(
                "Registration Number"
            ).strip().upper()

            brand = st.text_input("Brand").strip().title()

            model = st.text_input("Model").strip().title()

            fuel_type = st.selectbox(
                "Fuel Type",
                FUEL_TYPES
            )

            submitted = st.form_submit_button("Add Vehicle")

        if submitted:

            if not valid_registration(registration_number):
                st.error("Registration number must contain 6–20 characters.")

            elif not valid_brand(brand):
                st.error("Enter a valid vehicle brand.")

            elif not valid_model(model):
                st.error("Enter a valid vehicle model.")

            else:
                cursor.execute(
                    "SELECT customer_id FROM customer WHERE customer_id = %s",
                    (customer_id,)
                )

                customer = cursor.fetchone()

                if not customer:
                    st.error("Customer ID does not exist.")

                else:
                    cursor.execute(
                        """
                        SELECT vehicle_id FROM vehicle
                        WHERE registration_number = %s
                        """,
                        (registration_number,)
                    )

                    if cursor.fetchone():
                        st.error("Registration number already exists.")

                    else:
                        cursor.execute(
                            """
                            INSERT INTO vehicle
                            (customer_id, registration_number, brand, model, fuel_type)
                            VALUES (%s, %s, %s, %s, %s)
                            """,
                            (
                                customer_id,
                                registration_number,
                                brand,
                                model,
                                fuel_type
                            )
                        )

                        db.commit()
                        st.success("Vehicle added successfully!")

    except Exception as e:
        db.rollback()
        st.error(f"Error adding vehicle: {e}")

    finally:
        cursor.close()
        db.close()


# ==========================================
# VIEW VEHICLES
# ==========================================

def view_vehicles():

    st.subheader("View All Vehicles")

    db = connect_database()

    if db is None:
        st.error("Database connection failed.")
        return

    cursor = db.cursor()

    try:
        cursor.execute(
            """
            SELECT
                vehicle_id,
                customer_id,
                registration_number,
                brand,
                model,
                fuel_type
            FROM vehicle
            ORDER BY vehicle_id
            """
        )

        records = cursor.fetchall()

        if records:
            columns = [
                "Vehicle ID",
                "Customer ID",
                "Registration Number",
                "Brand",
                "Model",
                "Fuel Type"
            ]

            df = pd.DataFrame(records, columns=columns)

            st.dataframe(
                df,
                use_container_width=True,
                hide_index=True
            )

            st.success(f"Total Vehicles: {len(records)}")

        else:
            st.info("No vehicles found.")

    except Exception as e:
        st.error(f"Error retrieving vehicles: {e}")

    finally:
        cursor.close()
        db.close()


# ==========================================
# UPDATE VEHICLE
# ==========================================

def update_vehicle():

    st.subheader("Update Vehicle")

    db = connect_database()

    if db is None:
        st.error("Database connection failed.")
        return

    cursor = db.cursor(dictionary=True)

    try:
        cursor.execute(
            """
            SELECT vehicle_id, registration_number, brand, model, fuel_type
            FROM vehicle
            ORDER BY vehicle_id
            """
        )

        vehicles = cursor.fetchall()

        if not vehicles:
            st.info("No vehicles available to update.")
            return

        vehicle_options = {
            f"{v['vehicle_id']} - {v['registration_number']}": v
            for v in vehicles
        }

        selected = st.selectbox(
            "Select Vehicle",
            list(vehicle_options.keys())
        )

        vehicle = vehicle_options[selected]

        with st.form("update_vehicle_form"):

            new_registration = st.text_input(
                "Registration Number",
                value=vehicle["registration_number"]
            ).strip().upper()

            new_brand = st.text_input(
                "Brand",
                value=vehicle["brand"]
            ).strip().title()

            new_model = st.text_input(
                "Model",
                value=vehicle["model"]
            ).strip().title()

            current_fuel = vehicle["fuel_type"]

            fuel_index = (
                FUEL_TYPES.index(current_fuel)
                if current_fuel in FUEL_TYPES else 0
            )

            new_fuel = st.selectbox(
                "Fuel Type",
                FUEL_TYPES,
                index=fuel_index
            )

            submitted = st.form_submit_button("Update Vehicle")

        if submitted:

            if not valid_registration(new_registration):
                st.error("Registration number must contain 6–20 characters.")

            elif not valid_brand(new_brand):
                st.error("Enter a valid vehicle brand.")

            elif not valid_model(new_model):
                st.error("Enter a valid vehicle model.")

            else:
                cursor.execute(
                    """
                    SELECT vehicle_id FROM vehicle
                    WHERE registration_number = %s
                    AND vehicle_id != %s
                    """,
                    (new_registration, vehicle["vehicle_id"])
                )

                if cursor.fetchone():
                    st.error("Registration number already exists.")

                else:
                    cursor.execute(
                        """
                        UPDATE vehicle
                        SET registration_number = %s,
                            brand = %s,
                            model = %s,
                            fuel_type = %s
                        WHERE vehicle_id = %s
                        """,
                        (
                            new_registration,
                            new_brand,
                            new_model,
                            new_fuel,
                            vehicle["vehicle_id"]
                        )
                    )

                    db.commit()
                    st.success("Vehicle updated successfully!")

    except Exception as e:
        db.rollback()
        st.error(f"Error updating vehicle: {e}")

    finally:
        cursor.close()
        db.close()


# ==========================================
# DELETE VEHICLE
# ==========================================

def delete_vehicle():

    st.subheader("Delete Vehicle")

    db = connect_database()

    if db is None:
        st.error("Database connection failed.")
        return

    cursor = db.cursor(dictionary=True)

    try:
        cursor.execute(
            """
            SELECT vehicle_id, registration_number, brand, model
            FROM vehicle
            ORDER BY vehicle_id
            """
        )

        vehicles = cursor.fetchall()

        if not vehicles:
            st.info("No vehicles available to delete.")
            return

        vehicle_options = {
            f"{v['vehicle_id']} - {v['registration_number']}": v
            for v in vehicles
        }

        selected = st.selectbox(
            "Select Vehicle to Delete",
            list(vehicle_options.keys())
        )

        vehicle = vehicle_options[selected]

        st.warning(
            f"Selected: {vehicle['brand']} {vehicle['model']} "
            f"({vehicle['registration_number']})"
        )

        confirm = st.checkbox(
            "I confirm that I want to delete this vehicle."
        )

        if st.button("Delete Vehicle", type="primary"):

            if not confirm:
                st.error("Please confirm before deleting.")

            else:
                cursor.execute(
                    """
                    SELECT service_id FROM service
                    WHERE vehicle_id = %s
                    LIMIT 1
                    """,
                    (vehicle["vehicle_id"],)
                )

                linked_service = cursor.fetchone()

                if linked_service:
                    st.error(
                        "Cannot delete this vehicle because it has "
                        "associated service records."
                    )

                else:
                    cursor.execute(
                        "DELETE FROM vehicle WHERE vehicle_id = %s",
                        (vehicle["vehicle_id"],)
                    )

                    db.commit()
                    st.success("Vehicle deleted successfully!")

    except Exception as e:
        db.rollback()
        st.error(f"Error deleting vehicle: {e}")

    finally:
        cursor.close()
        db.close()


# ==========================================
# CUSTOMER: VIEW MY VEHICLES
# ==========================================

def view_my_vehicles(customer_id):

    st.subheader("My Vehicles")

    db = connect_database()

    if db is None:
        st.error("Database connection failed.")
        return

    cursor = db.cursor()

    try:
        cursor.execute(
            """
            SELECT
                vehicle_id,
                registration_number,
                brand,
                model,
                fuel_type
            FROM vehicle
            WHERE customer_id = %s
            ORDER BY vehicle_id
            """,
            (customer_id,)
        )

        records = cursor.fetchall()

        if records:
            columns = [
                "Vehicle ID",
                "Registration Number",
                "Brand",
                "Model",
                "Fuel Type"
            ]

            df = pd.DataFrame(records, columns=columns)

            st.dataframe(
                df,
                use_container_width=True,
                hide_index=True
            )

        else:
            st.info("You have no registered vehicles.")

    except Exception as e:
        st.error(f"Error retrieving your vehicles: {e}")

    finally:
        cursor.close()
        db.close()