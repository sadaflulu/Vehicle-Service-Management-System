from database import connect_database
import re


# ==========================================
# VALIDATE PHONE NUMBER
# ==========================================

def validate_phone(phone):

    return phone.isdigit() and 10 <= len(phone) <= 15


# ==========================================
# VALIDATE EMAIL
# ==========================================

def validate_email(email):

    pattern = r'^[\w.-]+@[\w.-]+\.[a-zA-Z]{2,}$'

    return re.match(pattern, email) is not None


# ==========================================
# ADD CUSTOMER
# ==========================================

def add_customer():

    db = connect_database()

    if db:

        cursor = db.cursor()

        try:

            # Customer name
            customer_name = input("Enter customer name: ").strip()

            if not customer_name:
                print("Customer name cannot be empty!")
                return

            if not customer_name.replace(" ", "").isalpha():
                print("Invalid name! Please enter letters only.")
                return

            # Address
            address = input("Enter address: ").strip()

            if not address:
                print("Address cannot be empty!")
                return

            if not any(char.isalpha() for char in address):
                print("Invalid address!")
                return

            # Phone number
            phone = input("Enter phone number: ").strip()

            if not validate_phone(phone):
                print("Invalid phone number! Enter 10-15 digits.")
                return

            # Email
            email = input("Enter email address: ").strip()

            if not validate_email(email):
                print("Invalid email address!")
                return

            # Insert customer
            cursor.execute("""
                INSERT INTO customer (customer_name, address)
                VALUES (%s, %s)
            """, (customer_name, address))

            customer_id = cursor.lastrowid

            # Insert phone
            cursor.execute("""
                INSERT INTO customer_phone
                (customer_id, phone_number)
                VALUES (%s, %s)
            """, (customer_id, phone))

            # Insert email
            cursor.execute("""
                INSERT INTO customer_email
                (customer_id, email)
                VALUES (%s, %s)
            """, (customer_id, email))

            db.commit()

            print("\nCustomer added successfully!")
            print("Customer ID:", customer_id)

        except Exception as e:

            db.rollback()
            print("\nError adding customer:", e)

        finally:

            cursor.close()
            db.close()


# ==========================================
# VIEW CUSTOMERS
# ==========================================

def view_customers():

    db = connect_database()

    if db:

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
                    ) AS phone_numbers,

                    GROUP_CONCAT(
                        DISTINCT ce.email
                        SEPARATOR ', '
                    ) AS emails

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

            print("\n========== CUSTOMER DETAILS ==========")

            if records:

                for row in records:

                    print("\nCustomer ID:", row[0])
                    print("Customer Name:", row[1])
                    print("Address:", row[2])
                    print("Phone Number:", row[3] if row[3] else "Not available")
                    print("Email:", row[4] if row[4] else "Not available")

                    print("--------------------------------------")

            else:

                print("No customer records found!")

        except Exception as e:

            print("Error viewing customers:", e)

        finally:

            cursor.close()
            db.close()


# ==========================================
# UPDATE CUSTOMER
# ==========================================

def update_customer():

    db = connect_database()

    if db:

        cursor = db.cursor()

        try:

            # Customer ID
            try:

                customer_id = int(input("Enter customer ID to update: "))

                if customer_id <= 0:
                    print("Customer ID must be greater than zero!")
                    return

            except ValueError:

                print("Invalid customer ID!")
                return

            # Check customer
            cursor.execute("""
                SELECT customer_id, customer_name, address
                FROM customer
                WHERE customer_id = %s
            """, (customer_id,))

            record = cursor.fetchone()

            if record is None:

                print("\nCustomer ID not found!")
                return

            print("\n========== CURRENT CUSTOMER DETAILS ==========")

            print("Customer ID:", record[0])
            print("Name:", record[1])
            print("Address:", record[2])

            # Get current phone and email
            cursor.execute("""
                SELECT phone_number
                FROM customer_phone
                WHERE customer_id = %s
            """, (customer_id,))

            phone_record = cursor.fetchone()

            cursor.execute("""
                SELECT email
                FROM customer_email
                WHERE customer_id = %s
            """, (customer_id,))

            email_record = cursor.fetchone()

            print("Phone:", phone_record[0] if phone_record else "Not available")
            print("Email:", email_record[0] if email_record else "Not available")

            # New name
            new_name = input("\nEnter new customer name: ").strip()

            if not new_name:
                print("Customer name cannot be empty!")
                return

            if not new_name.replace(" ", "").isalpha():
                print("Invalid customer name!")
                return

            # New address
            new_address = input("Enter new address: ").strip()

            if not new_address:
                print("Address cannot be empty!")
                return

            if not any(char.isalpha() for char in new_address):
                print("Invalid address!")
                return

            # New phone
            new_phone = input(
                "Enter new phone number (press Enter to keep current): "
            ).strip()

            if new_phone and not validate_phone(new_phone):
                print("Invalid phone number!")
                return

            # New email
            new_email = input(
                "Enter new email (press Enter to keep current): "
            ).strip()

            if new_email and not validate_email(new_email):
                print("Invalid email address!")
                return

            # Update customer details
            cursor.execute("""
                UPDATE customer
                SET customer_name = %s,
                    address = %s
                WHERE customer_id = %s
            """, (new_name, new_address, customer_id))

            # Update phone if provided
            if new_phone:

                if phone_record:

                    cursor.execute("""
                        UPDATE customer_phone
                        SET phone_number = %s
                        WHERE customer_id = %s
                    """, (new_phone, customer_id))

                else:

                    cursor.execute("""
                        INSERT INTO customer_phone
                        (customer_id, phone_number)
                        VALUES (%s, %s)
                    """, (customer_id, new_phone))

            # Update email if provided
            if new_email:

                if email_record:

                    cursor.execute("""
                        UPDATE customer_email
                        SET email = %s
                        WHERE customer_id = %s
                    """, (new_email, customer_id))

                else:

                    cursor.execute("""
                        INSERT INTO customer_email
                        (customer_id, email)
                        VALUES (%s, %s)
                    """, (customer_id, new_email))

            db.commit()

            print("\nCustomer updated successfully!")

        except Exception as e:

            db.rollback()
            print("Error updating customer:", e)

        finally:

            cursor.close()
            db.close()


# ==========================================
# DELETE CUSTOMER
# ==========================================

def delete_customer():

    db = connect_database()

    if db:

        cursor = db.cursor()

        try:

            # Customer ID
            try:

                customer_id = int(input("Enter customer ID to delete: "))

                if customer_id <= 0:
                    print("Customer ID must be greater than zero!")
                    return

            except ValueError:

                print("Invalid customer ID!")
                return

            # Check customer
            cursor.execute("""
                SELECT customer_id, customer_name, address
                FROM customer
                WHERE customer_id = %s
            """, (customer_id,))

            record = cursor.fetchone()

            if record is None:

                print("\nCustomer ID not found!")
                return

            print("\n========== CUSTOMER DETAILS ==========")

            print("Customer ID:", record[0])
            print("Name:", record[1])
            print("Address:", record[2])

            # Check phone and email
            cursor.execute("""
                SELECT phone_number
                FROM customer_phone
                WHERE customer_id = %s
            """, (customer_id,))

            phone_records = cursor.fetchall()

            cursor.execute("""
                SELECT email
                FROM customer_email
                WHERE customer_id = %s
            """, (customer_id,))

            email_records = cursor.fetchall()

            print("Phone:", ", ".join(row[0] for row in phone_records)
                  if phone_records else "Not available")

            print("Email:", ", ".join(row[0] for row in email_records)
                  if email_records else "Not available")

            # Check registered vehicles
            cursor.execute("""
                SELECT COUNT(*)
                FROM vehicle
                WHERE customer_id = %s
            """, (customer_id,))

            vehicle_count = cursor.fetchone()[0]

            if vehicle_count > 0:

                print("\nCannot delete this customer!")
                print("This customer has registered vehicles.")
                return

            # Confirmation
            confirm = input(
                "\nAre you sure you want to delete this customer? (yes/no): "
            ).strip().lower()

            if confirm == "yes":

                cursor.execute("""
                    DELETE FROM customer
                    WHERE customer_id = %s
                """, (customer_id,))

                db.commit()

                print("\nCustomer deleted successfully!")

            else:

                print("\nDeletion cancelled!")

        except Exception as e:

            db.rollback()
            print("Error deleting customer:", e)

        finally:

            cursor.close()
            db.close()