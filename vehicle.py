
from database import connect_database


# ==========================================
# ADD VEHICLE
# ==========================================

def add_vehicle():

    db = connect_database()

    if db:

        cursor = db.cursor()

        try:

            # Customer ID validation
            try:
                customer_id = int(input("Enter customer ID: "))

                if customer_id <= 0:
                    print("Customer ID must be greater than zero!")
                    return

            except ValueError:
                print("Invalid customer ID! Please enter numbers only.")
                return

            # Check customer exists
            cursor.execute(
                "SELECT customer_id FROM customer WHERE customer_id = %s",
                (customer_id,)
            )

            if cursor.fetchone() is None:
                print("Customer ID not found!")
                return

            # Registration number validation
            registration_number = input(
                "Enter registration number: "
            ).strip().upper()

            if not registration_number:
                print("Registration number cannot be empty!")
                return

            if len(registration_number) < 6 or len(registration_number) > 20:
                print("Invalid registration number!")
                return

            # Check duplicate registration number
            cursor.execute(
                "SELECT vehicle_id FROM vehicle WHERE registration_number = %s",
                (registration_number,)
            )

            if cursor.fetchone():
                print("This registration number already exists!")
                return

            # Brand validation
            brand = input("Enter brand: ").strip()

            if not brand:
                print("Brand cannot be empty!")
                return

            if not all(char.isalpha() or char.isspace() for char in brand):
                print("Invalid brand! Please enter letters only.")
                return

            # Model validation
            model = input("Enter model: ").strip()

            if not model:
                print("Model cannot be empty!")
                return

            if not any(char.isalpha() for char in model):
                print("Invalid model! Please enter a valid model name.")
                return

            # Fuel type selection
            print("\n========== FUEL TYPES ==========")
            print("1. Petrol")
            print("2. Diesel")
            print("3. CNG")
            print("4. Electric")
            print("5. Hybrid")

            fuel_types = {
                1: "Petrol",
                2: "Diesel",
                3: "CNG",
                4: "Electric",
                5: "Hybrid"
            }

            try:
                fuel_choice = int(input("Enter fuel type choice: "))

            except ValueError:
                print("Please enter numbers only!")
                return

            if fuel_choice not in fuel_types:
                print("Invalid fuel type choice!")
                return

            fuel_type = fuel_types[fuel_choice]

            # Insert vehicle
            query = """
                INSERT INTO vehicle
                (customer_id, registration_number, brand, model, fuel_type)
                VALUES (%s, %s, %s, %s, %s)
            """

            values = (
                customer_id,
                registration_number,
                brand,
                model,
                fuel_type
            )

            cursor.execute(query, values)
            db.commit()

            print("\nVehicle added successfully!")

        except Exception as e:
            db.rollback()
            print("Error adding vehicle:", e)

        finally:
            cursor.close()
            db.close()


# ==========================================
# VIEW ALL VEHICLES
# ==========================================

def view_vehicles():

    db = connect_database()

    if db:

        cursor = db.cursor()

        try:

            query = """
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

            cursor.execute(query)

            records = cursor.fetchall()

            print("\n========== ALL VEHICLES ==========")

            if records:

                for row in records:

                    print("\nVehicle ID:", row[0])
                    print("Customer ID:", row[1])
                    print("Registration Number:", row[2])
                    print("Brand:", row[3])
                    print("Model:", row[4])
                    print("Fuel Type:", row[5])

                    print("----------------------------------")

            else:
                print("No vehicle records found!")

        except Exception as e:
            print("Error viewing vehicles:", e)

        finally:
            cursor.close()
            db.close()


# ==========================================
# UPDATE VEHICLE
# ==========================================

def update_vehicle():

    db = connect_database()

    if db:

        cursor = db.cursor()

        try:

            # Vehicle ID validation
            try:
                vehicle_id = int(input("Enter vehicle ID to update: "))

                if vehicle_id <= 0:
                    print("Vehicle ID must be greater than zero!")
                    return

            except ValueError:
                print("Invalid vehicle ID! Please enter numbers only.")
                return

            # Check vehicle exists
            cursor.execute(
                "SELECT * FROM vehicle WHERE vehicle_id = %s",
                (vehicle_id,)
            )

            record = cursor.fetchone()

            if record is None:
                print("Vehicle ID not found!")
                return

            print("\n========== CURRENT VEHICLE DETAILS ==========")
            print("Registration Number:", record[2])
            print("Brand:", record[3])
            print("Model:", record[4])
            print("Fuel Type:", record[5])

            # New registration number
            new_registration = input(
                "Enter new registration number: "
            ).strip().upper()

            if not new_registration:
                print("Registration number cannot be empty!")
                return

            if len(new_registration) < 6 or len(new_registration) > 20:
                print("Invalid registration number!")
                return

            # Check duplicate registration number
            cursor.execute(
                """
                SELECT vehicle_id FROM vehicle
                WHERE registration_number = %s
                AND vehicle_id != %s
                """,
                (new_registration, vehicle_id)
            )

            if cursor.fetchone():
                print("This registration number already exists!")
                return

            # Brand validation
            new_brand = input("Enter new brand: ").strip()

            if not new_brand:
                print("Brand cannot be empty!")
                return

            if not all(char.isalpha() or char.isspace() for char in new_brand):
                print("Invalid brand! Please enter letters only.")
                return

            # Model validation
            new_model = input("Enter new model: ").strip()

            if not new_model:
                print("Model cannot be empty!")
                return

            if not any(char.isalpha() for char in new_model):
                print("Invalid model! Please enter a valid model name.")
                return

            # Fuel type
            print("\n========== FUEL TYPES ==========")
            print("1. Petrol")
            print("2. Diesel")
            print("3. CNG")
            print("4. Electric")
            print("5. Hybrid")

            fuel_types = {
                1: "Petrol",
                2: "Diesel",
                3: "CNG",
                4: "Electric",
                5: "Hybrid"
            }

            try:
                fuel_choice = int(input("Enter new fuel type choice: "))

            except ValueError:
                print("Please enter numbers only!")
                return

            if fuel_choice not in fuel_types:
                print("Invalid fuel type choice!")
                return

            new_fuel = fuel_types[fuel_choice]

            # Update query
            update_query = """
                UPDATE vehicle
                SET registration_number = %s,
                    brand = %s,
                    model = %s,
                    fuel_type = %s
                WHERE vehicle_id = %s
            """

            values = (
                new_registration,
                new_brand,
                new_model,
                new_fuel,
                vehicle_id
            )

            cursor.execute(update_query, values)
            db.commit()

            print("\nVehicle updated successfully!")

        except Exception as e:
            db.rollback()
            print("Error updating vehicle:", e)

        finally:
            cursor.close()
            db.close()


# ==========================================
# DELETE VEHICLE
# ==========================================

def delete_vehicle():

    db = connect_database()

    if db:

        cursor = db.cursor()

        try:

            # Vehicle ID validation
            try:
                vehicle_id = int(input("Enter vehicle ID to delete: "))

                if vehicle_id <= 0:
                    print("Vehicle ID must be greater than zero!")
                    return

            except ValueError:
                print("Invalid vehicle ID! Please enter numbers only.")
                return

            # Check vehicle exists
            cursor.execute(
                """
                SELECT vehicle_id, registration_number, brand, model
                FROM vehicle
                WHERE vehicle_id = %s
                """,
                (vehicle_id,)
            )

            record = cursor.fetchone()

            if record is None:
                print("Vehicle ID not found!")
                return

            print("\n========== VEHICLE DETAILS ==========")
            print("Vehicle ID:", record[0])
            print("Registration Number:", record[1])
            print("Brand:", record[2])
            print("Model:", record[3])

            # Check linked service records
            cursor.execute(
                "SELECT service_id FROM service WHERE vehicle_id = %s LIMIT 1",
                (vehicle_id,)
            )

            if cursor.fetchone():
                print("\nCannot delete this vehicle!")
                print("Service records are linked to this vehicle.")
                print("Delete or handle the linked records first.")
                return

            # Confirmation
            confirm = input(
                "\nAre you sure you want to delete this vehicle? (yes/no): "
            ).strip().lower()

            if confirm == "yes":

                cursor.execute(
                    "DELETE FROM vehicle WHERE vehicle_id = %s",
                    (vehicle_id,)
                )

                db.commit()

                print("\nVehicle deleted successfully!")

            else:
                print("\nDeletion cancelled!")

        except Exception as e:
            db.rollback()
            print("Error deleting vehicle:", e)

        finally:
            cursor.close()
            db.close()


# ==========================================
# CUSTOMER: VIEW OWN VEHICLES
# ==========================================

def view_my_vehicles(customer_id):

    db = connect_database()

    if db:

        cursor = db.cursor()

        try:

            query = """
                SELECT
                    vehicle_id,
                    registration_number,
                    brand,
                    model,
                    fuel_type
                FROM vehicle
                WHERE customer_id = %s
                ORDER BY vehicle_id
            """

            cursor.execute(query, (customer_id,))

            vehicles = cursor.fetchall()

            print("\n========== MY VEHICLES ==========")

            if vehicles:

                for vehicle in vehicles:

                    print("\nVehicle ID:", vehicle[0])
                    print("Registration Number:", vehicle[1])
                    print("Brand:", vehicle[2])
                    print("Model:", vehicle[3])
                    print("Fuel Type:", vehicle[4])

                    print("----------------------------------")

            else:
                print("No vehicles found for your account!")

        except Exception as e:
            print("Error viewing your vehicles:", e)

        finally:
            cursor.close()
            db.close()