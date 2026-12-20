from database import connect_database


def view_dashboard():

    db = connect_database()

    if db:

        cursor = db.cursor()

        try:

            print("\n===================================")
            print("       VEHICLE SERVICE DASHBOARD")
            print("===================================")

            # Total Customers
            cursor.execute("SELECT COUNT(*) FROM customer")
            customers = cursor.fetchone()[0]

            # Total Vehicles
            cursor.execute("SELECT COUNT(*) FROM vehicle")
            vehicles = cursor.fetchone()[0]

            # Total Services
            cursor.execute("SELECT COUNT(*) FROM service")
            services = cursor.fetchone()[0]

            # Total Mechanics
            cursor.execute("SELECT COUNT(*) FROM mechanic")
            mechanics = cursor.fetchone()[0]

            # Total Payments
            cursor.execute("SELECT COUNT(*) FROM payment")
            payments = cursor.fetchone()[0]

            # Paid Amount
            cursor.execute("""
                SELECT COALESCE(SUM(payment_amount), 0)
                FROM payment
                WHERE payment_status = 'Paid'
            """)

            paid_amount = cursor.fetchone()[0]

            # Pending Amount
            cursor.execute("""
                SELECT COALESCE(SUM(payment_amount), 0)
                FROM payment
                WHERE payment_status = 'Pending'
            """)

            pending_amount = cursor.fetchone()[0]

            print("\n========== SYSTEM SUMMARY ==========")

            print("Total Customers:", customers)

            print("Total Vehicles:", vehicles)

            print("Total Services:", services)

            print("Total Mechanics:", mechanics)

            print("Total Payments:", payments)

            print("\n========== PAYMENT SUMMARY ==========")

            print("Total Paid Amount: Rs.", paid_amount)

            print("Total Pending Amount: Rs.", pending_amount)

            print("\n===================================")

        except Exception as e:

            print("Dashboard Error:", e)

        finally:

            cursor.close()
            db.close()
