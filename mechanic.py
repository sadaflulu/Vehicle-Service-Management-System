
import streamlit as st
import re
from database import connect_database


# ==========================================
# VALIDATION FUNCTIONS
# ==========================================

def validate_mechanic_name(name):
    name = name.strip()

    if not name:
        return False, "Mechanic name cannot be empty!"

    if not re.fullmatch(r"[A-Za-z ]+", name):
        return False, "Name must contain letters only!"

    if len(name) < 3:
        return False, "Name must contain at least 3 characters!"

    return True, ""


def validate_phone_number(phone):
    phone = phone.strip()

    if not re.fullmatch(r"[0-9]{10}", phone):
        return False, "Phone number must contain exactly 10 digits!"

    return True, ""


def validate_specialization(specialization):
    specialization = specialization.strip()

    if not specialization:
        return False, "Specialization cannot be empty!"

    if not re.fullmatch(r"[A-Za-z ]+", specialization):
        return False, "Specialization must contain letters only!"

    if len(specialization) < 3:
        return False, "Specialization must contain at least 3 characters!"

    return True, ""


def validate_duplicate_phone(phone, exclude_id=None):
    db = connect_database()

    if db is None:
        return False

    cursor = None

    try:
        cursor = db.cursor()

        if exclude_id is None:
            query = """
                SELECT mechanic_id
                FROM mechanic
                WHERE phone_number = %s
            """
            cursor.execute(query, (phone,))
        else:
            query = """
                SELECT mechanic_id
                FROM mechanic
                WHERE phone_number = %s
                AND mechanic_id != %s
            """
            cursor.execute(query, (phone, exclude_id))

        return cursor.fetchone() is not None

    except Exception as e:
        st.error(f"Database error: {e}")
        return False

    finally:
        if cursor:
            cursor.close()
        db.close()


# ==========================================
# ADD MECHANIC
# ==========================================

def add_mechanic():

    st.subheader("Add New Mechanic")

    with st.form("add_mechanic_form"):

        mechanic_name = st.text_input("Mechanic Name")

        phone_number = st.text_input(
            "Phone Number",
            max_chars=10
        )

        specialization = st.text_input("Specialization")

        submitted = st.form_submit_button("Add Mechanic")

        if submitted:

            name_valid, name_error = validate_mechanic_name(mechanic_name)
            phone_valid, phone_error = validate_phone_number(phone_number)
            spec_valid, spec_error = validate_specialization(specialization)

            if not name_valid:
                st.error(name_error)

            elif not phone_valid:
                st.error(phone_error)

            elif not spec_valid:
                st.error(spec_error)

            elif validate_duplicate_phone(phone_number):
                st.error("This phone number already exists!")

            else:
                db = connect_database()

                if db is None:
                    st.error("Database connection failed!")
                    return

                cursor = None

                try:
                    cursor = db.cursor()

                    query = """
                        INSERT INTO mechanic
                        (mechanic_name, phone_number, specialization)
                        VALUES (%s, %s, %s)
                    """

                    values = (
                        mechanic_name.strip(),
                        phone_number.strip(),
                        specialization.strip()
                    )

                    cursor.execute(query, values)
                    db.commit()

                    st.success("Mechanic added successfully!")
                    st.info(f"Mechanic ID: {cursor.lastrowid}")

                except Exception as e:
                    db.rollback()
                    st.error(f"Error adding mechanic: {e}")

                finally:
                    if cursor:
                        cursor.close()
                    db.close()


# ==========================================
# VIEW MECHANICS
# ==========================================

def view_mechanics():

    st.subheader("Mechanic Details")

    db = connect_database()

    if db is None:
        st.error("Database connection failed!")
        return

    cursor = None

    try:
        cursor = db.cursor()

        query = """
            SELECT
                mechanic_id,
                mechanic_name,
                phone_number,
                specialization
            FROM mechanic
            ORDER BY mechanic_id
        """

        cursor.execute(query)
        records = cursor.fetchall()

        if records:

            import pandas as pd

            df = pd.DataFrame(
                records,
                columns=[
                    "Mechanic ID",
                    "Mechanic Name",
                    "Phone Number",
                    "Specialization"
                ]
            )

            st.dataframe(df, use_container_width=True)

        else:
            st.info("No mechanics found!")

    except Exception as e:
        st.error(f"Error loading mechanics: {e}")

    finally:
        if cursor:
            cursor.close()
        db.close()


# ==========================================
# UPDATE MECHANIC
# ==========================================

def update_mechanic():

    st.subheader("Update Mechanic")

    db = connect_database()

    if db is None:
        st.error("Database connection failed!")
        return

    cursor = None

    try:
        cursor = db.cursor()

        cursor.execute("""
            SELECT mechanic_id, mechanic_name,
                   phone_number, specialization
            FROM mechanic
            ORDER BY mechanic_id
        """)

        mechanics = cursor.fetchall()

    except Exception as e:
        st.error(f"Error loading mechanics: {e}")
        return

    finally:
        if cursor:
            cursor.close()
        db.close()

    if not mechanics:
        st.info("No mechanics available!")
        return

    mechanic_options = {
        f"{row[0]} - {row[1]}": row
        for row in mechanics
    }

    selected = st.selectbox(
        "Select Mechanic",
        list(mechanic_options.keys()),
        key="update_mechanic_select"
    )

    record = mechanic_options[selected]

    mechanic_id = record[0]

    with st.form("update_mechanic_form"):

        mechanic_name = st.text_input(
            "Mechanic Name",
            value=record[1]
        )

        phone_number = st.text_input(
            "Phone Number",
            value=str(record[2]),
            max_chars=10
        )

        specialization = st.text_input(
            "Specialization",
            value=record[3]
        )

        submitted = st.form_submit_button("Update Mechanic")

        if submitted:

            name_valid, name_error = validate_mechanic_name(mechanic_name)
            phone_valid, phone_error = validate_phone_number(phone_number)
            spec_valid, spec_error = validate_specialization(specialization)

            if not name_valid:
                st.error(name_error)

            elif not phone_valid:
                st.error(phone_error)

            elif not spec_valid:
                st.error(spec_error)

            elif validate_duplicate_phone(phone_number, mechanic_id):
                st.error("This phone number already exists!")

            else:
                db = connect_database()

                if db is None:
                    st.error("Database connection failed!")
                    return

                cursor = None

                try:
                    cursor = db.cursor()

                    query = """
                        UPDATE mechanic
                        SET mechanic_name = %s,
                            phone_number = %s,
                            specialization = %s
                        WHERE mechanic_id = %s
                    """

                    values = (
                        mechanic_name.strip(),
                        phone_number.strip(),
                        specialization.strip(),
                        mechanic_id
                    )

                    cursor.execute(query, values)
                    db.commit()

                    st.success("Mechanic updated successfully!")

                except Exception as e:
                    db.rollback()
                    st.error(f"Error updating mechanic: {e}")

                finally:
                    if cursor:
                        cursor.close()
                    db.close()


# ==========================================
# DELETE MECHANIC
# ==========================================

def delete_mechanic():

    st.subheader("Delete Mechanic")

    db = connect_database()

    if db is None:
        st.error("Database connection failed!")
        return

    cursor = None

    try:
        cursor = db.cursor()

        cursor.execute("""
            SELECT mechanic_id, mechanic_name,
                   phone_number, specialization
            FROM mechanic
            ORDER BY mechanic_id
        """)

        mechanics = cursor.fetchall()

    except Exception as e:
        st.error(f"Error loading mechanics: {e}")
        return

    finally:
        if cursor:
            cursor.close()
        db.close()

    if not mechanics:
        st.info("No mechanics available!")
        return

    mechanic_options = {
        f"{row[0]} - {row[1]}": row
        for row in mechanics
    }

    selected = st.selectbox(
        "Select Mechanic to Delete",
        list(mechanic_options.keys()),
        key="delete_mechanic_select"
    )

    record = mechanic_options[selected]
    mechanic_id = record[0]

    st.write("**Mechanic Details**")
    st.write(f"Name: {record[1]}")
    st.write(f"Phone: {record[2]}")
    st.write(f"Specialization: {record[3]}")

    confirm = st.checkbox(
        "I confirm that I want to delete this mechanic."
    )

    if st.button("Delete Mechanic", type="primary"):

        if not confirm:
            st.warning("Please confirm before deleting.")

        else:
            db = connect_database()

            if db is None:
                st.error("Database connection failed!")
                return

            cursor = None

            try:
                cursor = db.cursor()

                # Check whether mechanic is assigned to services
                cursor.execute("""
                    SELECT COUNT(*)
                    FROM service
                    WHERE mechanic_id = %s
                """, (mechanic_id,))

                result = cursor.fetchone()

                if result[0] > 0:

                    st.error(
                        "Cannot delete this mechanic! "
                        "This mechanic is assigned to existing services."
                    )

                else:

                    cursor.execute("""
                        DELETE FROM mechanic
                        WHERE mechanic_id = %s
                    """, (mechanic_id,))

                    db.commit()

                    st.success("Mechanic deleted successfully!")

            except Exception as e:
                db.rollback()
                st.error(f"Error deleting mechanic: {e}")

            finally:
                if cursor:
                    cursor.close()
                db.close()
