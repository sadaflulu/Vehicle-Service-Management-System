from database import connect_database
from datetime import datetime, date
from decimal import Decimal, InvalidOperation


# ==========================================
# VALIDATE EXISTING ID
# ==========================================

def validate_existing_id(cursor, table, column, value, label):

    query = f"SELECT {column} FROM {table} WHERE {column} = %s"

    cursor.execute(query, (value,))

    if cursor.fetchone() is None:
        print(label, "not found!")
        return False

    return True


# ==========================================
# VALIDATE SERVICE DATE
# ==========================================

def validate_service_date():

    service_date = input(
        "Enter service date (YYYY-MM-DD): "
    ).strip()

    try:
        service_date = datetime.strptime(
            service_date, "%Y-%m-%d"
        ).date()

        if service_date > date.today():
            print("Service date cannot be in the future!")
            return None

        return service_date

    except ValueError:
        print("Invalid date! Please use YYYY-MM-DD format.")
        return None


# ==========================================
# VALIDATE NEXT SERVICE DATE
# ==========================================

def validate_next_service_date(service_date):

    next_service_date = input(
        "Enter next service date (YYYY-MM-DD or press Enter to skip): "
    ).strip()

    if next_service_date == "":
        return None

    try:
        next_service_date = datetime.strptime(
            next_service_date, "%Y-%m-%d"
        ).date()

        if next_service_date <= service_date:
            print("Next service date must be after the service date!")
            return False

        return next_service_date

    except ValueError:
        print("Invalid next service date! Please use YYYY-MM-DD format.")
        return False


# ==========================================
# VALIDATE SERVICE COST
# ==========================================

def validate_service_cost():

    try:
        service_cost = Decimal(
            input("Enter service cost: ").strip()
        )

        if not service_cost.is_finite() or service_cost < 0:
            print("Service cost must be a valid non-negative number!")
            return None

        return service_cost

    except InvalidOperation:
        print("Invalid service cost! Please enter numbers only.")
        return None


# ==========================================
# ADD SERVICE
# ==========================================

def add_service():

    db = connect_database()

    if db:

        cursor = db.cursor()

        try:

            print("\n========== AVAILABLE VEHICLES ==========")

            cursor.execute("""
                SELECT vehicle_id, registration_number, brand, model
                FROM vehicle
            """)

            vehicles = cursor.fetchall()

            if not vehicles:
                print("No vehicles available!")
                return

            for row in vehicles:
                print(row)

            print("\n========== AVAILABLE MECHANICS ==========")

            cursor.execute("""
                SELECT mechanic_id, mechanic_name, specialization
                FROM mechanic
            """)

            mechanics = cursor.fetchall()

            if not mechanics:
                print("No mechanics available!")
                return

            for row in mechanics:
                print(row)

            print("\n========== SERVICE TYPES ==========")

            cursor.execute("""
                SELECT service_type_id, service_name, estimated_cost
                FROM service_type
            """)

            service_types = cursor.fetchall()

            if not service_types:
                print("No service types available!")
                return

            for row in service_types:
                print(row)

            # VEHICLE ID

            try:
                vehicle_id = int(input("\nEnter vehicle ID: "))
            except ValueError:
                print("Invalid vehicle ID! Enter numbers only.")
                return

            if not validate_existing_id(
                cursor, "vehicle", "vehicle_id",
                vehicle_id, "Vehicle ID"
            ):
                return

            # SERVICE DATE

            service_date = validate_service_date()

            if service_date is None:
                return

            # SERVICE COST

            service_cost = validate_service_cost()

            if service_cost is None:
                return

            # NEXT SERVICE DATE

            next_service_date = validate_next_service_date(
                service_date
            )

            if next_service_date is False:
                return

            # MECHANIC ID

            try:
                mechanic_id = int(input("Enter mechanic ID: "))
            except ValueError:
                print("Invalid mechanic ID! Enter numbers only.")
                return

            if not validate_existing_id(
                cursor, "mechanic", "mechanic_id",
                mechanic_id, "Mechanic ID"
            ):
                return

            # SERVICE TYPE ID

            try:
                service_type_id = int(
                    input("Enter service type ID: ")
                )
            except ValueError:
                print("Invalid service type ID! Enter numbers only.")
                return

            if not validate_existing_id(
                cursor, "service_type", "service_type_id",
                service_type_id, "Service Type ID"
            ):
                return

            # INSERT SERVICE

            query = """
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
            """

            values = (
                vehicle_id,
                service_date,
                service_cost,
                next_service_date,
                mechanic_id,
                service_type_id
            )

            cursor.execute(query, values)

            db.commit()

            print("\nService added successfully!")

        except Exception as e:

            db.rollback()
            print("\nError adding service:", e)

        finally:

            cursor.close()
            db.close()


# ==========================================
# VIEW SERVICES
# ==========================================

def view_services():

    db = connect_database()

    if db:

        cursor = db.cursor()

        try:

            query = """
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
            """

            cursor.execute(query)

            records = cursor.fetchall()

            print("\n========== SERVICE DETAILS ==========")

            if records:

                for row in records:

                    print("\nService ID:", row[0])
                    print("Registration Number:", row[1])
                    print("Service Date:", row[2])
                    print("Service Cost:", row[3])
                    print("Next Service Date:", row[4])
                    print("Mechanic:", row[5])
                    print("Service Type:", row[6])

                    print("--------------------------------------")

            else:

                print("No service records found!")

        except Exception as e:

            print("\nError viewing services:", e)

        finally:

            cursor.close()
            db.close()


# ==========================================
# UPDATE SERVICE
# ==========================================

def update_service():

    db = connect_database()

    if db:

        cursor = db.cursor()

        try:

            cursor.execute("""
                SELECT service_id, vehicle_id, service_date, service_cost
                FROM service
            """)

            records = cursor.fetchall()

            print("\n========== AVAILABLE SERVICES ==========")

            if not records:
                print("No service records found!")
                return

            for row in records:
                print(row)

            # SERVICE ID

            try:
                service_id = int(
                    input("\nEnter Service ID to update: ")
                )
            except ValueError:
                print("Invalid Service ID! Enter numbers only.")
                return

            cursor.execute(
                "SELECT * FROM service WHERE service_id = %s",
                (service_id,)
            )

            record = cursor.fetchone()

            if record is None:
                print("Service ID not found!")
                return

            print("\n========== UPDATE SERVICE ==========")

            # SERVICE DATE

            service_date = validate_service_date()

            if service_date is None:
                return

            # SERVICE COST

            service_cost = validate_service_cost()

            if service_cost is None:
                return

            # NEXT SERVICE DATE

            next_service_date = validate_next_service_date(
                service_date
            )

            if next_service_date is False:
                return

            # MECHANIC ID

            try:
                mechanic_id = int(
                    input("Enter new mechanic ID: ")
                )
            except ValueError:
                print("Invalid mechanic ID! Enter numbers only.")
                return

            if not validate_existing_id(
                cursor, "mechanic", "mechanic_id",
                mechanic_id, "Mechanic ID"
            ):
                return

            # SERVICE TYPE ID

            try:
                service_type_id = int(
                    input("Enter new service type ID: ")
                )
            except ValueError:
                print("Invalid service type ID! Enter numbers only.")
                return

            if not validate_existing_id(
                cursor, "service_type", "service_type_id",
                service_type_id, "Service Type ID"
            ):
                return

            # UPDATE QUERY

            query = """
                UPDATE service
                SET
                    service_date = %s,
                    service_cost = %s,
                    next_service_date = %s,
                    mechanic_id = %s,
                    service_type_id = %s
                WHERE service_id = %s
            """

            values = (
                service_date,
                service_cost,
                next_service_date,
                mechanic_id,
                service_type_id,
                service_id
            )

            cursor.execute(query, values)

            db.commit()

            print("\nService updated successfully!")

        except Exception as e:

            db.rollback()
            print("\nError updating service:", e)

        finally:

            cursor.close()
            db.close()


# ==========================================
# DELETE SERVICE
# ==========================================

def delete_service():

    db = connect_database()

    if db:

        cursor = db.cursor()

        try:

            cursor.execute("""
                SELECT service_id, vehicle_id, service_date, service_cost
                FROM service
            """)

            records = cursor.fetchall()

            print("\n========== AVAILABLE SERVICES ==========")

            if not records:
                print("No service records found!")
                return

            for row in records:
                print(row)

            # SERVICE ID

            try:
                service_id = int(
                    input("\nEnter Service ID to delete: ")
                )
            except ValueError:
                print("Invalid Service ID! Enter numbers only.")
                return

            cursor.execute(
                "SELECT * FROM service WHERE service_id = %s",
                (service_id,)
            )

            record = cursor.fetchone()

            if record is None:
                print("Service ID not found!")
                return

            # CHECK PAYMENT

            cursor.execute(
                "SELECT payment_id FROM payment WHERE service_id = %s",
                (service_id,)
            )

            payment = cursor.fetchone()

            if payment:

                print("\nCannot delete this service!")
                print("A payment record is linked to this service.")
                return

            # DISPLAY DETAILS

            print("\n========== SERVICE DETAILS ==========")

            print("Service ID:", record[0])
            print("Vehicle ID:", record[1])
            print("Service Date:", record[2])
            print("Service Cost:", record[3])

            # CONFIRMATION

            confirm = input(
                "\nAre you sure you want to delete? (yes/no): "
            ).strip().lower()

            if confirm == "yes":

                cursor.execute(
                    "DELETE FROM service WHERE service_id = %s",
                    (service_id,)
                )

                db.commit()

                print("\nService deleted successfully!")

            elif confirm == "no":

                print("\nDeletion cancelled!")

            else:

                print("\nInvalid confirmation! Deletion cancelled.")

        except Exception as e:

            db.rollback()
            print("\nError deleting service:", e)

        finally:

            cursor.close()
            db.close()
            