
import hashlib
import secrets
import mysql.connector
from database import connect_database


# ==========================================
# HASH PASSWORD
# ==========================================

def hash_password(password, salt):

    password_hash = hashlib.pbkdf2_hmac(
        "sha256",
        password.encode("utf-8"),
        salt.encode("utf-8"),
        100000
    )

    return password_hash.hex()


# ==========================================
# CHECK ADMIN EXISTS
# ==========================================

def admin_exists():

    db = connect_database()

    if not db:
        return False

    cursor = db.cursor()

    try:
        cursor.execute(
            "SELECT COUNT(*) FROM users WHERE role = 'Admin'"
        )

        return cursor.fetchone()[0] > 0

    finally:
        cursor.close()
        db.close()


# ==========================================
# CREATE ADMIN
# ==========================================

def create_admin(username, password):

    username = username.strip()

    if not username or not password:
        return False, "Username and password cannot be empty."

    db = connect_database()

    if not db:
        return False, "Database connection failed."

    cursor = db.cursor()

    try:

        cursor.execute(
            "SELECT COUNT(*) FROM users WHERE role = 'Admin'"
        )

        if cursor.fetchone()[0] > 0:
            return False, "An admin account already exists."

        salt = secrets.token_hex(16)
        password_hash = hash_password(password, salt)

        cursor.execute("""
            INSERT INTO users
            (username, password_hash, salt, role)
            VALUES (%s, %s, %s, 'Admin')
        """, (username, password_hash, salt))

        db.commit()

        return True, "Admin account created successfully!"

    except mysql.connector.Error as e:

        db.rollback()
        return False, f"Error creating admin account: {e}"

    finally:
        cursor.close()
        db.close()


# ==========================================
# LOGIN USER WITH DIAGNOSTICS
# ==========================================

def login_user(username, password):

    username = username.strip()

    if not username or not password:
        print("DEBUG: Empty username or password")
        return None

    db = connect_database()

    if not db:
        print("DEBUG: Database connection failed")
        return None

    cursor = db.cursor()

    try:

        cursor.execute("""
            SELECT
                user_id,
                username,
                password_hash,
                salt,
                role,
                customer_id
            FROM users
            WHERE username = %s
        """, (username,))

        user = cursor.fetchone()

        # Diagnostic 1: Check username lookup
        if not user:
            print("DEBUG: User found: False")
            return None

        print("DEBUG: User found: True")
        print("DEBUG: Role:", user[4])

        user_id, db_username, stored_hash, salt, role, customer_id = user

        # Convert database values if necessary
        if isinstance(stored_hash, bytes):
            stored_hash = stored_hash.decode("utf-8")

        if isinstance(salt, bytes):
            salt = salt.decode("utf-8")

        stored_hash = str(stored_hash).strip()
        salt = str(salt).strip()

        # Diagnostic 2: Check lengths only
        print("DEBUG: Hash length:", len(stored_hash))
        print("DEBUG: Salt length:", len(salt))

        # Generate entered password hash
        entered_hash = hash_password(password, salt)

        # Diagnostic 3: Check password verification
        password_matches = secrets.compare_digest(
            entered_hash,
            stored_hash
        )

        print("DEBUG: Password matches:", password_matches)

        if password_matches:

            print("DEBUG: Login successful")

            return {
                "user_id": user_id,
                "username": db_username,
                "role": role,
                "customer_id": customer_id
            }

        print("DEBUG: Password verification failed")
        return None

    except mysql.connector.Error as e:

        print("DEBUG: Database error:", e)
        return None

    finally:
        cursor.close()
        db.close()


# ==========================================
# CREATE STAFF ACCOUNT
# ==========================================

def create_staff(username, password):

    username = username.strip()

    if not username or not password:
        return False, "Username and password cannot be empty."

    db = connect_database()

    if not db:
        return False, "Database connection failed."

    cursor = db.cursor()

    try:

        cursor.execute("""
            SELECT COUNT(*)
            FROM users
            WHERE username = %s
        """, (username,))

        if cursor.fetchone()[0] > 0:
            return False, "This username is already taken."

        salt = secrets.token_hex(16)
        password_hash = hash_password(password, salt)

        cursor.execute("""
            INSERT INTO users
            (username, password_hash, salt, role)
            VALUES (%s, %s, %s, 'Staff')
        """, (username, password_hash, salt))

        db.commit()

        return True, "Staff account created successfully!"

    except mysql.connector.Error as e:

        db.rollback()
        return False, f"Error creating staff account: {e}"

    finally:
        cursor.close()
        db.close()


# ==========================================
# CREATE CUSTOMER ACCOUNT
# ==========================================

def create_customer_account(customer_id, username, password, email):

    username = username.strip()
    email = email.strip()

    if not username or not password or not email:
        return False, "All fields are required."

    if len(password) < 8:
        return False, "Password must contain at least 8 characters."

    db = connect_database()

    if not db:
        return False, "Database connection failed."

    cursor = db.cursor()

    try:

        # Check customer ID
        cursor.execute("""
            SELECT customer_id
            FROM customer
            WHERE customer_id = %s
        """, (customer_id,))

        if cursor.fetchone() is None:
            return False, "Customer ID not found. Please contact the service centre."

        # Check registered email
        cursor.execute("""
            SELECT customer_id
            FROM customer_email
            WHERE customer_id = %s
            AND LOWER(email) = LOWER(%s)
        """, (customer_id, email))

        if cursor.fetchone() is None:
            return False, "This email does not match the registered Customer ID."

        # Check username
        cursor.execute("""
            SELECT COUNT(*)
            FROM users
            WHERE username = %s
        """, (username,))

        if cursor.fetchone()[0] > 0:
            return False, "This username is already taken."

        # Check existing customer account
        cursor.execute("""
            SELECT COUNT(*)
            FROM users
            WHERE customer_id = %s
        """, (customer_id,))

        if cursor.fetchone()[0] > 0:
            return False, "An account already exists for this customer. Please log in."

        salt = secrets.token_hex(16)
        password_hash = hash_password(password, salt)

        cursor.execute("""
            INSERT INTO users
            (username, password_hash, salt, role, customer_id)
            VALUES (%s, %s, %s, 'Customer', %s)
        """, (username, password_hash, salt, customer_id))

        db.commit()

        return True, "Customer account created successfully!"

    except mysql.connector.Error as e:

        db.rollback()
        return False, f"Error creating customer account: {e}"

    finally:
        cursor.close()
        db.close()
