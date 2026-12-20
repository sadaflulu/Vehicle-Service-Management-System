import hashlib
import secrets
from database import connect_database


# ==========================================
# HASH PASSWORD
# ==========================================

def hash_password(password, salt):

    password_hash = hashlib.pbkdf2_hmac(
        'sha256',
        password.encode(),
        salt.encode(),
        100000
    )

    return password_hash.hex()


# ==========================================
# CREATE FIRST ADMIN ACCOUNT
# ==========================================

def create_admin():

    db = connect_database()

    if db:

        cursor = db.cursor()

        cursor.execute(
            "SELECT COUNT(*) FROM users WHERE role = 'Admin'"
        )

        admin_count = cursor.fetchone()[0]

        if admin_count == 0:

            print("\nCREATE FIRST ADMIN ACCOUNT")

            username = input("Enter admin username: ").strip()
            password = input("Enter admin password: ")

            if username == "" or password == "":
                print("Username and password cannot be empty!")
                cursor.close()
                db.close()
                return

            salt = secrets.token_hex(16)
            password_hash = hash_password(password, salt)

            query = """
                INSERT INTO users
                (username, password_hash, salt, role)
                VALUES (%s, %s, %s, 'Admin')
            """

            cursor.execute(
                query,
                (username, password_hash, salt)
            )

            db.commit()

            print("Admin account created successfully!")

        cursor.close()
        db.close()


# ==========================================
# USER LOGIN
# ==========================================

def login_user():

    db = connect_database()

    if db:

        cursor = db.cursor()

        username = input("\nEnter username: ").strip()
        password = input("Enter password: ")

        query = """
            SELECT user_id, username, password_hash, salt, role, customer_id
            FROM users
            WHERE username = %s
        """

        cursor.execute(query, (username,))

        user = cursor.fetchone()

        if user:

            user_id, username, stored_hash, salt, role, customer_id = user

            entered_hash = hash_password(password, salt)

            if entered_hash == stored_hash:

                print("\nLogin successful!")
                print("Welcome,", username)
                print("Role:", role)

                cursor.close()
                db.close()

                return user_id, username, role, customer_id

        print("\nInvalid username or password!")

        cursor.close()
        db.close()

    return None


# ==========================================
# CREATE STAFF ACCOUNT
# ==========================================

def create_staff():

    db = connect_database()

    if db:

        cursor = db.cursor()

        print("\nCREATE STAFF ACCOUNT")

        username = input("Enter staff username: ").strip()
        password = input("Enter staff password: ")

        if username == "" or password == "":
            print("Username and password cannot be empty!")
            cursor.close()
            db.close()
            return

        salt = secrets.token_hex(16)
        password_hash = hash_password(password, salt)

        query = """
            INSERT INTO users
            (username, password_hash, salt, role)
            VALUES (%s, %s, %s, 'Staff')
        """

        try:

            cursor.execute(
                query,
                (username, password_hash, salt)
            )

            db.commit()

            print("Staff account created successfully!")

        except Exception as e:

            print("Error creating staff account:", e)

        cursor.close()
        db.close()


# ==========================================
# CREATE CUSTOMER ACCOUNT
# ==========================================

def create_customer_account():

    db = connect_database()

    if db:

        cursor = db.cursor()

        print("\nCREATE CUSTOMER ACCOUNT")

        try:

            customer_id = int(input("Enter customer ID: "))

            cursor.execute(
                "SELECT customer_id FROM customer WHERE customer_id = %s",
                (customer_id,)
            )

            customer = cursor.fetchone()

            if customer is None:
                print("Customer ID not found!")
                return

            username = input("Enter customer username: ").strip()
            password = input("Enter customer password: ")

            if username == "" or password == "":
                print("Username and password cannot be empty!")
                return

            salt = secrets.token_hex(16)
            password_hash = hash_password(password, salt)

            query = """
                INSERT INTO users
                (username, password_hash, salt, role, customer_id)
                VALUES (%s, %s, %s, 'Customer', %s)
            """

            cursor.execute(
                query,
                (username, password_hash, salt, customer_id)
            )

            db.commit()

            print("Customer account created successfully!")

        except ValueError:
            print("Invalid Customer ID! Enter numbers only.")

        except Exception as e:
            print("Error creating customer account:", e)

        finally:
            cursor.close()
            db.close()
            