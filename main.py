from customer import add_customer, view_customers, update_customer, delete_customer
from vehicle import add_vehicle, view_vehicles, update_vehicle, delete_vehicle, view_my_vehicles
from service import add_service, view_services, update_service, delete_service
from mechanic import add_mechanic, view_mechanics, update_mechanic, delete_mechanic
from payment import add_payment, view_payments, update_payment, delete_payment
from dashboard import view_dashboard

from login import create_admin, login_user, create_staff, create_customer_account


# ==========================================
# CREATE FIRST ADMIN
# ==========================================

create_admin()


# ==========================================
# LOGIN
# ==========================================

print("\n===================================")
print(" VEHICLE SERVICE MANAGEMENT SYSTEM")
print("===================================")

logged_in_user = login_user()

if logged_in_user is None:
    print("Access denied! Please try again.")
    exit()

user_id, username, role, customer_id = logged_in_user

print("\nWelcome to Vehicle Service Management System!")
print("Logged in as:", role)


# ==========================================
# MAIN MENU
# ==========================================

while True:

    print("\n===================================")
    print(" VEHICLE SERVICE MANAGEMENT SYSTEM")
    print("===================================")


    # ======================================
    # STAFF MENU
    # ======================================

    if role == "Staff":

        print("\nSTAFF MENU")
        print("1. View Dashboard")
        print("2. Add Customer")
        print("3. View Customers")
        print("4. Update Customer")
        print("5. Add Vehicle")
        print("6. View Vehicles")
        print("7. Update Vehicle")
        print("8. Add Service")
        print("9. View Services")
        print("10. Update Service")
        print("11. View Mechanics")
        print("12. Add Payment")
        print("13. View Payments")
        print("14. Update Payment")
        print("15. Logout")

        choice = input("\nEnter your choice: ")

        if choice == "1":
            view_dashboard()

        elif choice == "2":
            add_customer()

        elif choice == "3":
            view_customers()

        elif choice == "4":
            update_customer()

        elif choice == "5":
            add_vehicle()

        elif choice == "6":
            view_vehicles()

        elif choice == "7":
            update_vehicle()

        elif choice == "8":
            add_service()

        elif choice == "9":
            view_services()

        elif choice == "10":
            update_service()

        elif choice == "11":
            view_mechanics()

        elif choice == "12":
            add_payment()

        elif choice == "13":
            view_payments()

        elif choice == "14":
            update_payment()

        elif choice == "15":
            print("Logged out successfully!")
            break

        else:
            print("Invalid choice! Please try again.")


    # ======================================
    # ADMIN MENU
    # ======================================

    elif role == "Admin":

        print("\nADMIN MENU")
        print("1. View Dashboard")

        print("\nCUSTOMER MANAGEMENT")
        print("2. Add Customer")
        print("3. View Customers")
        print("4. Update Customer")
        print("5. Delete Customer")

        print("\nVEHICLE MANAGEMENT")
        print("6. Add Vehicle")
        print("7. View Vehicles")
        print("8. Update Vehicle")
        print("9. Delete Vehicle")

        print("\nSERVICE MANAGEMENT")
        print("10. Add Service")
        print("11. View Services")
        print("12. Update Service")
        print("13. Delete Service")

        print("\nMECHANIC MANAGEMENT")
        print("14. Add Mechanic")
        print("15. View Mechanics")
        print("16. Update Mechanic")
        print("17. Delete Mechanic")

        print("\nPAYMENT MANAGEMENT")
        print("18. Add Payment")
        print("19. View Payments")
        print("20. Update Payment")
        print("21. Delete Payment")

        print("\nUSER MANAGEMENT")
        print("22. Create Staff Account")
        print("23. Create Customer Account")
        print("24. Logout")

        choice = input("\nEnter your choice: ")

        if choice == "1":
            view_dashboard()

        elif choice == "2":
            add_customer()

        elif choice == "3":
            view_customers()

        elif choice == "4":
            update_customer()

        elif choice == "5":
            delete_customer()

        elif choice == "6":
            add_vehicle()

        elif choice == "7":
            view_vehicles()

        elif choice == "8":
            update_vehicle()

        elif choice == "9":
            delete_vehicle()

        elif choice == "10":
            add_service()

        elif choice == "11":
            view_services()

        elif choice == "12":
            update_service()

        elif choice == "13":
            delete_service()

        elif choice == "14":
            add_mechanic()

        elif choice == "15":
            view_mechanics()

        elif choice == "16":
            update_mechanic()

        elif choice == "17":
            delete_mechanic()

        elif choice == "18":
            add_payment()

        elif choice == "19":
            view_payments()

        elif choice == "20":
            update_payment()

        elif choice == "21":
            delete_payment()

        elif choice == "22":
            create_staff()

        elif choice == "23":
            create_customer_account()

        elif choice == "24":
            print("Logged out successfully!")
            break

        else:
            print("Invalid choice! Please try again.")


    # ======================================
    # CUSTOMER MENU
    # ======================================

    elif role == "Customer":

        print("\nCUSTOMER MENU")
        print("1. View My Vehicles")
        print("2. View My Service History")
        print("3. View Upcoming Services")
        print("4. View My Payment Status")
        print("5. Logout")

        choice = input("\nEnter your choice: ")

        if choice == "1":
            view_my_vehicles(customer_id)

        elif choice == "2":
            print("My Service History selected")

        elif choice == "3":
            print("Upcoming Services selected")

        elif choice == "4":
            print("My Payment Status selected")

        elif choice == "5":
            print("Logged out successfully!")
            break

        else:
            print("Invalid choice! Please try again.")


    else:
        print("Access denied! Invalid role.")
        break