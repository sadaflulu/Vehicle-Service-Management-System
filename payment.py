from database import connect_database
from datetime import datetime, date
from decimal import Decimal, InvalidOperation


# ==========================================
# VALIDATE PAYMENT DATE
# ==========================================

def validate_payment_date():

    payment_date = input("Enter payment date (YYYY-MM-DD): ").strip()

    try:
        payment_date = datetime.strptime(payment_date, "%Y-%m-%d").date()

        if payment_date > date.today():
            print("Payment date cannot be in the future!")
            return None

        return payment_date

    except ValueError:
        print("Invalid date! Please enter in YYYY-MM-DD format.")
        return None


# ==========================================
# VALIDATE PAYMENT AMOUNT
# ==========================================

def validate_payment_amount():

    try:
        payment_amount = Decimal(input("Enter payment amount: ").strip())

        if not payment_amount.is_finite() or payment_amount <= 0:
            print("Payment amount must be greater than zero!")
            return None

        return payment_amount

    except InvalidOperation:
        print("Invalid payment amount! Please enter a valid number.")
        return None


# ==========================================
# SELECT PAYMENT STATUS
# ==========================================

def select_payment_status():

    print("\nPayment Status:")
    print("1. Pending")
    print("2. Paid")
    print("3. Failed")

    choice = input("Choose payment status: ").strip()

    status_dict = {
        "1": "Pending",
        "2": "Paid",
        "3": "Failed"
    }

    if choice not in status_dict:
        print("Invalid payment status!")
        return None

    return status_dict[choice]


# ==========================================
# SELECT PAYMENT METHOD
# ==========================================

def select_payment_method():

    print("\nPayment Method:")
    print("1. Cash")
    print("2. Card")
    print("3. UPI")
    print("4. Net Banking")

    choice = input("Choose payment method: ").strip()

    method_dict = {
        "1": "Cash",
        "2": "Card",
        "3": "UPI",
        "4": "Net Banking"
    }

    if choice not in method_dict:
        print("Invalid payment method!")
        return None

    return method_dict[choice]


# ==========================================
# ADD PAYMENT
# ==========================================

def add_payment():

    db = connect_database()

    if db:

        cursor = db.cursor()

        try:

            cursor.execute("""
                SELECT service_id, service_cost
                FROM service
            """)

            services = cursor.fetchall()

            if not services:
                print("No services available!")
                return

            print("\nAvailable Services:")

            for service in services:
                print("Service ID:", service[0],
                      "| Service Cost:", service[1])

            try:
                service_id = int(input("\nEnter service ID: "))

                if service_id <= 0:
                    print("Service ID must be greater than zero!")
                    return

            except ValueError:
                print("Invalid service ID!")
                return

            cursor.execute("""
                SELECT service_cost
                FROM service
                WHERE service_id = %s
            """, (service_id,))

            result = cursor.fetchone()

            if not result:
                print("Service ID not found!")
                return

            service_cost = Decimal(str(result[0]))

            # Check duplicate payment

            cursor.execute("""
                SELECT payment_id
                FROM payment
                WHERE service_id = %s
            """, (service_id,))

            if cursor.fetchone():
                print("Payment already exists for this service!")
                return

            # Payment date

            payment_date = validate_payment_date()

            if payment_date is None:
                return

            # Payment amount

            payment_amount = validate_payment_amount()

            if payment_amount is None:
                return

            if payment_amount > service_cost:
                print("Payment amount cannot exceed service cost!")
                return

            # Payment status

            payment_status = select_payment_status()

            if payment_status is None:
                return

            if payment_status == "Paid" and payment_amount < service_cost:
                print("Paid amount must be equal to the service cost!")
                return

            # Payment method

            payment_method = select_payment_method()

            if payment_method is None:
                return

            # Insert payment

            cursor.execute("""
                INSERT INTO payment
                (service_id, payment_date, payment_amount,
                 payment_status, payment_method)
                VALUES (%s, %s, %s, %s, %s)
            """, (
                service_id,
                payment_date,
                payment_amount,
                payment_status,
                payment_method
            ))

            db.commit()

            print("\nPayment added successfully!")

        except Exception as e:

            db.rollback()
            print("Error adding payment:", e)

        finally:

            cursor.close()
            db.close()


# ==========================================
# VIEW PAYMENTS
# ==========================================

def view_payments():

    db = connect_database()

    if db:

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

            if not payments:
                print("No payment records found!")
                return

            print("\n========== PAYMENT DETAILS ==========")

            for payment in payments:

                print("\nPayment ID:", payment[0])
                print("Service ID:", payment[1])
                print("Vehicle Number:", payment[2])
                print("Payment Date:", payment[3])
                print("Payment Amount:", payment[4])
                print("Payment Status:", payment[5])
                print("Payment Method:", payment[6])

        except Exception as e:

            print("Error viewing payments:", e)

        finally:

            cursor.close()
            db.close()


# ==========================================
# UPDATE PAYMENT
# ==========================================

def update_payment():

    db = connect_database()

    if db:

        cursor = db.cursor()

        try:

            cursor.execute("""
                SELECT payment_id, service_id, payment_amount,
                       payment_status
                FROM payment
            """)

            payments = cursor.fetchall()

            if not payments:
                print("No payment records available!")
                return

            print("\nAvailable Payments:")

            for payment in payments:
                print(
                    "Payment ID:", payment[0],
                    "| Service ID:", payment[1],
                    "| Amount:", payment[2],
                    "| Status:", payment[3]
                )

            try:
                payment_id = int(input("\nEnter payment ID to update: "))

                if payment_id <= 0:
                    print("Payment ID must be greater than zero!")
                    return

            except ValueError:
                print("Invalid payment ID!")
                return

            cursor.execute("""
                SELECT p.service_id, s.service_cost
                FROM payment p
                JOIN service s
                    ON p.service_id = s.service_id
                WHERE p.payment_id = %s
            """, (payment_id,))

            result = cursor.fetchone()

            if not result:
                print("Payment ID not found!")
                return

            service_id = result[0]
            service_cost = Decimal(str(result[1]))

            # Payment date

            payment_date = validate_payment_date()

            if payment_date is None:
                return

            # Payment amount

            payment_amount = validate_payment_amount()

            if payment_amount is None:
                return

            if payment_amount > service_cost:
                print("Payment amount cannot exceed service cost!")
                return

            # Payment status

            payment_status = select_payment_status()

            if payment_status is None:
                return

            if payment_status == "Paid" and payment_amount < service_cost:
                print("Paid amount must be equal to the service cost!")
                return

            # Payment method

            payment_method = select_payment_method()

            if payment_method is None:
                return

            # Update payment

            cursor.execute("""
                UPDATE payment
                SET payment_date = %s,
                    payment_amount = %s,
                    payment_status = %s,
                    payment_method = %s
                WHERE payment_id = %s
            """, (
                payment_date,
                payment_amount,
                payment_status,
                payment_method,
                payment_id
            ))

            db.commit()

            print("\nPayment updated successfully!")

        except Exception as e:

            db.rollback()
            print("Error updating payment:", e)

        finally:

            cursor.close()
            db.close()


# ==========================================
# DELETE PAYMENT
# ==========================================

def delete_payment():

    db = connect_database()

    if db:

        cursor = db.cursor()

        try:

            cursor.execute("""
                SELECT payment_id, service_id,
                       payment_amount, payment_status
                FROM payment
            """)

            payments = cursor.fetchall()

            if not payments:
                print("No payment records available!")
                return

            print("\nAvailable Payments:")

            for payment in payments:
                print(
                    "Payment ID:", payment[0],
                    "| Service ID:", payment[1],
                    "| Amount:", payment[2],
                    "| Status:", payment[3]
                )

            try:
                payment_id = int(input("\nEnter payment ID to delete: "))

                if payment_id <= 0:
                    print("Payment ID must be greater than zero!")
                    return

            except ValueError:
                print("Invalid payment ID!")
                return

            cursor.execute("""
                SELECT payment_id, service_id,
                       payment_amount, payment_status
                FROM payment
                WHERE payment_id = %s
            """, (payment_id,))

            payment = cursor.fetchone()

            if not payment:
                print("Payment ID not found!")
                return

            print("\nPayment Details:")
            print("Payment ID:", payment[0])
            print("Service ID:", payment[1])
            print("Payment Amount:", payment[2])
            print("Payment Status:", payment[3])

            confirm = input(
                "\nAre you sure you want to delete this payment? (yes/no): "
            ).strip().lower()

            if confirm != "yes":
                print("Payment deletion cancelled!")
                return

            cursor.execute("""
                DELETE FROM payment
                WHERE payment_id = %s
            """, (payment_id,))

            db.commit()

            print("\nPayment deleted successfully!")

        except Exception as e:

            db.rollback()
            print("Error deleting payment:", e)

        finally:

            cursor.close()
            db.close()