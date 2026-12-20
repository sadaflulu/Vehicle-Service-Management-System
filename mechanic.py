
from database import connect_database
import re


# ==========================================
# VALIDATION FUNCTIONS
# ==========================================

def validate_mechanic_name(name):

    name = name.strip()

    if not name:
        print("Mechanic name cannot be empty!")
        return False

    if not re.fullmatch(r"[A-Za-z ]+", name):
        print("Name must contain letters only!")
        return False

    if len(name) < 3:
        print("Name must contain at least 3 characters!")
        return False

    return True


def validate_phone_number(phone):

    phone = phone.strip()

    if not re.fullmatch(r"[0-9]{10}", phone):
        print("Phone number must contain exactly 10 digits!")
        return False

    return True


def validate_specialization(specialization):

    specialization = specialization.strip()

    if not specialization:
        print("Specialization cannot be empty!")
        return False

    if not re.fullmatch(r"[A-Za-z ]+", specialization):
        print("Specialization must contain letters only!")
        return False

    if len(specialization) < 3:
        print("Specialization must contain at least 3 characters!")
        return False

    return True


def validate_duplicate_phone(cursor, phone, mechanic_id=None):

    if mechanic_id is None:

        cursor.execute(
            "SELECT mechanic_id FROM mechanic WHERE phone_number = %s",
            (phone,)
        )

    else:

        cursor.execute(
            """
            SELECT mechanic_id FROM mechanic
            WHERE phone_number = %s AND mechanic_id != %s
            """,
            (phone, mechanic_id)
        )

    if cursor.fetchone():
        print("This phone number already exists!")
        return False

    return True


# ==========================================
# ADD MECHANIC
# ==========================================

def add_mechanic():

    db = connect_database()

    if db:

        cursor = db.cursor()

        try:

            print("\n========== ADD NEW MECHANIC ==========")

            mechanic_name = input("Enter mechanic name: ").strip()

            if not validate_mechanic_name(mechanic_name):
                return

            phone_number = input("Enter phone number: ").strip()

            if not validate_phone_number(phone_number):
                return

            if not validate_duplicate_phone(cursor, phone_number):
                return

            specialization = input("Enter specialization: ").strip()

            if not validate_specialization(specialization):
                return

            query = """
                INSERT INTO mechanic
                (mechanic_name, phone_number, specialization)
                VALUES (%s, %s, %s)
            """

            values = (
                mechanic_name,
                phone_number,
                specialization
            )

            cursor.execute(query, values)

            db.commit()

            print("\nMechanic added successfully!")
            print("Mechanic ID:", cursor.lastrowid)

        except Exception as e:

            db.rollback()
            print("\nError:", e)

        finally:

            cursor.close()
            db.close()


# ==========================================
# VIEW MECHANICS
# ==========================================

def view_mechanics():

    db = connect_database()

    if db:

        cursor = db.cursor()

        try:

            query = """
                SELECT mechanic_id, mechanic_name,
                       phone_number, specialization
                FROM mechanic
                ORDER BY mechanic_id
            """

            cursor.execute(query)

            records = cursor.fetchall()

            print("\n========== MECHANIC DETAILS ==========")

            if records:

                for row in records:

                    print("\nMechanic ID:", row[0])
                    print("Mechanic Name:", row[1])
                    print("Phone Number:", row[2])
                    print("Specialization:", row[3])

                    print("--------------------------------------")

            else:

                print("No mechanics found!")

        except Exception as e:

            print("Error:", e)

        finally:

            cursor.close()
            db.close()


# ==========================================
# UPDATE MECHANIC
# ==========================================

def update_mechanic():

    db = connect_database()

    if db:

        cursor = db.cursor()

        try:

            cursor.execute("""
                SELECT mechanic_id, mechanic_name,
                       phone_number, specialization
                FROM mechanic
                ORDER BY mechanic_id
            """)

            records = cursor.fetchall()

            print("\n========== AVAILABLE MECHANICS ==========")

            if not records:
                print("No mechanics available!")
                return

            for row in records:
                print(row)

            mechanic_id_input = input(
                "\nEnter Mechanic ID to update: "
            ).strip()

            if not mechanic_id_input.isdigit() or int(mechanic_id_input) <= 0:
                print("Please enter a valid positive Mechanic ID!")
                return

            mechanic_id = int(mechanic_id_input)

            cursor.execute(
                """
                SELECT mechanic_id FROM mechanic
                WHERE mechanic_id = %s
                """,
                (mechanic_id,)
            )

            if cursor.fetchone() is None:
                print("Mechanic ID not found!")
                return

            print("\nEnter Updated Details")

            mechanic_name = input("Enter new mechanic name: ").strip()

            if not validate_mechanic_name(mechanic_name):
                return

            phone_number = input("Enter new phone number: ").strip()

            if not validate_phone_number(phone_number):
                return

            if not validate_duplicate_phone(
                cursor, phone_number, mechanic_id
            ):
                return

            specialization = input(
                "Enter new specialization: "
            ).strip()

            if not validate_specialization(specialization):
                return

            query = """
                UPDATE mechanic
                SET mechanic_name = %s,
                    phone_number = %s,
                    specialization = %s
                WHERE mechanic_id = %s
            """

            values = (
                mechanic_name,
                phone_number,
                specialization,
                mechanic_id
            )

            cursor.execute(query, values)

            db.commit()

            print("\nMechanic updated successfully!")

        except Exception as e:

            db.rollback()
            print("\nError:", e)

        finally:

            cursor.close()
            db.close()


# ==========================================
# DELETE MECHANIC
# ==========================================

def delete_mechanic():

    db = connect_database()

    if db:

        cursor = db.cursor()

        try:

            cursor.execute("""
                SELECT mechanic_id, mechanic_name,
                       phone_number, specialization
                FROM mechanic
                ORDER BY mechanic_id
            """)

            records = cursor.fetchall()

            print("\n========== AVAILABLE MECHANICS ==========")

            if not records:
                print("No mechanics available!")
                return

            for row in records:
                print(row)

            mechanic_id_input = input(
                "\nEnter Mechanic ID to delete: "
            ).strip()

            if not mechanic_id_input.isdigit() or int(mechanic_id_input) <= 0:
                print("Please enter a valid positive Mechanic ID!")
                return

            mechanic_id = int(mechanic_id_input)

            cursor.execute(
                """
                SELECT mechanic_id, mechanic_name,
                       phone_number, specialization
                FROM mechanic
                WHERE mechanic_id = %s
                """,
                (mechanic_id,)
            )

            record = cursor.fetchone()

            if record is None:
                print("Mechanic ID not found!")
                return

            # Check existing service records

            cursor.execute(
                """
                SELECT COUNT(*)
                FROM service
                WHERE mechanic_id = %s
                """,
                (mechanic_id,)
            )

            count = cursor.fetchone()[0]

            if count > 0:

                print("\nCannot delete this mechanic!")
                print("This mechanic is assigned to existing services.")
                return

            print("\nMechanic Details:")
            print("Name:", record[1])
            print("Phone:", record[2])
            print("Specialization:", record[3])

            confirm = input(
                "\nAre you sure you want to delete? (yes/no): "
            ).strip().lower()

            if confirm == "yes":

                cursor.execute(
                    "DELETE FROM mechanic WHERE mechanic_id = %s",
                    (mechanic_id,)
                )

                db.commit()

                print("\nMechanic deleted successfully!")

            else:

                print("\nDeletion cancelled!")

        except Exception as e:

            db.rollback()
            print("\nError:", e)

        finally:

            cursor.close()
            db.close()