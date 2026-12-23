import streamlit as st
import re
from database import connect_database


# ==========================================
# VALIDATION FUNCTIONS
# ==========================================

def validate_phone(phone):
    return phone.isdigit() and 10 <= len(phone) <= 15


def validate_email(email):
    pattern = r'^[\w.-]+@[\w.-]+\.[a-zA-Z]{2,}$'
    return re.match(pattern, email) is not None


def validate_name(name):
    return bool(name.strip()) and all(
        char.isalpha() or char.isspace() for char in name
    )


# ==========================================
# ADD CUSTOMER
# ==========================================

def add_customer():

    st.subheader("➕ Add New Customer")

    with st.form("add_customer_form"):

        name = st.text_input("Customer Name")
        address = st.text_area("Address")
        phone = st.text_input("Phone Number")
        email = st.text_input("Email Address")

        submitted = st.form_submit_button("Add Customer")

        if submitted:

            name = name.strip()
            address = address.strip()
            phone = phone.strip()
            email = email.strip()

            if not validate_name(name):
                st.error("Enter a valid customer name.")

            elif not address or not any(c.isalpha() for c in address):
                st.error("Enter a valid address.")

            elif not validate_phone(phone):
                st.error("Phone number must contain 10-15 digits.")

            elif not validate_email(email):
                st.error("Enter a valid email address.")

            else:

                db = connect_database()

                if db:

                    cursor = db.cursor()

                    try:

                        cursor.execute("""
                            INSERT INTO customer
                            (customer_name, address)
                            VALUES (%s, %s)
                        """, (name, address))

                        customer_id = cursor.lastrowid

                        cursor.execute("""
                            INSERT INTO customer_phone
                            (customer_id, phone_number)
                            VALUES (%s, %s)
                        """, (customer_id, phone))

                        cursor.execute("""
                            INSERT INTO customer_email
                            (customer_id, email)
                            VALUES (%s, %s)
                        """, (customer_id, email))

                        db.commit()

                        st.success("Customer added successfully!")
                        st.info(f"Customer ID: {customer_id}")

                    except Exception as e:

                        db.rollback()
                        st.error(f"Error adding customer: {e}")

                    finally:

                        cursor.close()
                        db.close()


# ==========================================
# VIEW CUSTOMERS
# ==========================================

def view_customers():

    st.subheader("👥 Customer Details")

    db = connect_database()

    if not db:
        st.error("Database connection failed.")
        return

    cursor = db.cursor()

    try:

        query = """
            SELECT
                c.customer_id,
                c.customer_name,
                c.address,

                GROUP_CONCAT(
                    DISTINCT cp.phone_number
                    SEPARATOR ', '
                ),

                GROUP_CONCAT(
                    DISTINCT ce.email
                    SEPARATOR ', '
                )

            FROM customer c

            LEFT JOIN customer_phone cp
                ON c.customer_id = cp.customer_id

            LEFT JOIN customer_email ce
                ON c.customer_id = ce.customer_id

            GROUP BY
                c.customer_id,
                c.customer_name,
                c.address

            ORDER BY c.customer_id
        """

        cursor.execute(query)
        records = cursor.fetchall()

        if records:

            import pandas as pd

            df = pd.DataFrame(records, columns=[
                "Customer ID",
                "Customer Name",
                "Address",
                "Phone Numbers",
                "Email Addresses"
            ])

            df = df.fillna("Not available")

            st.dataframe(df, use_container_width=True, hide_index=True)

            st.success(f"Total Customers: {len(records)}")

        else:

            st.info("No customer records found.")

    except Exception as e:

        st.error(f"Error viewing customers: {e}")

    finally:

        cursor.close()
        db.close()


# ==========================================
# UPDATE CUSTOMER
# ==========================================

def update_customer():

    st.subheader("✏️ Update Customer")

    db = connect_database()

    if not db:
        st.error("Database connection failed.")
        return

    cursor = db.cursor()

    try:

        cursor.execute("""
            SELECT customer_id, customer_name, address
            FROM customer
            ORDER BY customer_id
        """)

        customers = cursor.fetchall()

        if not customers:
            st.info("No customers available to update.")
            return

        customer_options = {
            f"{row[0]} - {row[1]}": row[0]
            for row in customers
        }

        selected = st.selectbox(
            "Select Customer",
            list(customer_options.keys()),
            key="update_customer_select"
        )

        customer_id = customer_options[selected]

        cursor.execute("""
            SELECT customer_name, address
            FROM customer
            WHERE customer_id = %s
        """, (customer_id,))

        record = cursor.fetchone()

        cursor.execute("""
            SELECT phone_number
            FROM customer_phone
            WHERE customer_id = %s
        """, (customer_id,))

        phones = cursor.fetchall()

        cursor.execute("""
            SELECT email
            FROM customer_email
            WHERE customer_id = %s
        """, (customer_id,))

        emails = cursor.fetchall()

        with st.form("update_customer_form"):

            new_name = st.text_input(
                "Customer Name",
                value=record[0]
            )

            new_address = st.text_area(
                "Address",
                value=record[1]
            )

            st.write("Existing phone numbers:")
            st.write(", ".join(row[0] for row in phones) if phones else "None")

            st.write("Existing email addresses:")
            st.write(", ".join(row[0] for row in emails) if emails else "None")

            submitted = st.form_submit_button("Update Customer")

            if submitted:

                new_name = new_name.strip()
                new_address = new_address.strip()

                if not validate_name(new_name):
                    st.error("Enter a valid customer name.")

                elif not new_address or not any(c.isalpha() for c in new_address):
                    st.error("Enter a valid address.")

                else:

                    cursor.execute("""
                        UPDATE customer
                        SET customer_name = %s,
                            address = %s
                        WHERE customer_id = %s
                    """, (new_name, new_address, customer_id))

                    db.commit()

                    st.success("Customer details updated successfully!")

    except Exception as e:

        db.rollback()
        st.error(f"Error updating customer: {e}")

    finally:

        cursor.close()
        db.close()


# ==========================================
# ADD ADDITIONAL PHONE OR EMAIL
# ==========================================

def manage_contacts():

    st.subheader("📞 Manage Phone Numbers and Emails")

    db = connect_database()

    if not db:
        st.error("Database connection failed.")
        return

    cursor = db.cursor()

    try:

        cursor.execute("""
            SELECT customer_id, customer_name
            FROM customer
            ORDER BY customer_id
        """)

        customers = cursor.fetchall()

        if not customers:
            st.info("No customers available.")
            return

        options = {
            f"{row[0]} - {row[1]}": row[0]
            for row in customers
        }

        selected = st.selectbox(
            "Select Customer",
            list(options.keys()),
            key="contact_customer_select"
        )

        customer_id = options[selected]

        contact_type = st.radio(
            "Choose Contact Type",
            ["Phone Number", "Email Address"]
        )

        with st.form("add_contact_form"):

            contact = st.text_input(
                f"Enter {contact_type}"
            )

            submitted = st.form_submit_button("Add Contact")

            if submitted:

                contact = contact.strip()

                if contact_type == "Phone Number":

                    if not validate_phone(contact):
                        st.error("Enter a valid phone number.")

                    else:

                        cursor.execute("""
                            INSERT INTO customer_phone
                            (customer_id, phone_number)
                            VALUES (%s, %s)
                        """, (customer_id, contact))

                        db.commit()
                        st.success("Phone number added successfully!")

                else:

                    if not validate_email(contact):
                        st.error("Enter a valid email address.")

                    else:

                        cursor.execute("""
                            INSERT INTO customer_email
                            (customer_id, email)
                            VALUES (%s, %s)
                        """, (customer_id, contact))

                        db.commit()
                        st.success("Email address added successfully!")

    except Exception as e:

        db.rollback()
        st.error(f"Error adding contact: {e}")

    finally:

        cursor.close()
        db.close()


# ==========================================
# DELETE CUSTOMER
# ==========================================

def delete_customer():

    st.subheader("🗑️ Delete Customer")

    db = connect_database()

    if not db:
        st.error("Database connection failed.")
        return

    cursor = db.cursor()

    try:

        cursor.execute("""
            SELECT customer_id, customer_name, address
            FROM customer
            ORDER BY customer_id
        """)

        customers = cursor.fetchall()

        if not customers:
            st.info("No customers available to delete.")
            return

        options = {
            f"{row[0]} - {row[1]}": row[0]
            for row in customers
        }

        selected = st.selectbox(
            "Select Customer to Delete",
            list(options.keys()),
            key="delete_customer_select"
        )

        customer_id = options[selected]

        cursor.execute("""
            SELECT customer_name, address
            FROM customer
            WHERE customer_id = %s
        """, (customer_id,))

        record = cursor.fetchone()

        st.warning("Customer details selected for deletion:")

        st.write("Customer ID:", customer_id)
        st.write("Name:", record[0])
        st.write("Address:", record[1])

        cursor.execute("""
            SELECT COUNT(*)
            FROM vehicle
            WHERE customer_id = %s
        """, (customer_id,))

        vehicle_count = cursor.fetchone()[0]

        if vehicle_count > 0:

            st.error(
                "This customer has registered vehicles. "
                "The customer cannot be deleted."
            )

        else:

            confirm = st.checkbox(
                "I confirm that I want to delete this customer."
            )

            if st.button("Delete Customer", type="primary"):

                if confirm:

                    cursor.execute("""
                        DELETE FROM customer
                        WHERE customer_id = %s
                    """, (customer_id,))

                    db.commit()

                    st.success("Customer deleted successfully!")
                    st.rerun()

                else:

                    st.warning("Please confirm before deleting.")

    except Exception as e:

        db.rollback()
        st.error(f"Error deleting customer: {e}")

    finally:

        cursor.close()
        db.close()
