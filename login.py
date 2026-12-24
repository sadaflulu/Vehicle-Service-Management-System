import hashlib
import secrets
import mysql.connector
import re

from database import connect_database


# ==========================================
# PASSWORD VALIDATION
# ==========================================

def validate_password(password):

    if not password:
        return False, "Password cannot be empty."

    if len(password) < 8:
        return False, "Password must contain at least 8 characters."

    return True, "Valid password."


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

        cursor.execute("""
            SELECT COUNT(*)
            FROM users
            WHERE role = 'Admin'
        """)

        return cursor.fetchone()[0] > 0

    except mysql.connector.Error:

        return False

    finally:

        cursor.close()
        db.close()


# ==========================================
# CREATE INITIAL ADMIN
# ==========================================

def create_admin(username, password):

    username = username.strip()

    if not username:
        return False, "Username cannot be empty."

    valid, message = validate_password(password)

    if not valid:
        return False, message

    db = connect_database()

    if not db:
        return False, "Database connection failed."

    cursor = db.cursor()

    try:

        # Check existing Admin

        cursor.execute("""
            SELECT COUNT(*)
            FROM users
            WHERE role = 'Admin'
        """)

        if cursor.fetchone()[0] > 0:

            return False, "An Admin account already exists."

        # Check duplicate username

        cursor.execute("""
            SELECT COUNT(*)
            FROM users
            WHERE username = %s
        """, (username,))

        if cursor.fetchone()[0] > 0:

            return False, "Username already exists."

        # Generate salt and hash

        salt = secrets.token_hex(16)

        password_hash = hash_password(
            password,
            salt
        )

        cursor.execute("""
            INSERT INTO users
            (username, password_hash, salt, role)
            VALUES (%s, %s, %s, 'Admin')
        """, (
            username,
            password_hash,
            salt
        ))

        db.commit()

        return True, "Admin account created successfully!"

    except mysql.connector.Error as e:

        db.rollback()

        return False, f"Error creating Admin account: {e}"

    finally:

        cursor.close()
        db.close()


# ==========================================
# LOGIN USER
# ==========================================

def login_user(username, password):

    username = username.strip()

    if not username or not password:
        return None

    db = connect_database()

    if not db:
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

        if not user:
            return None

        (
            user_id,
            db_username,
            stored_hash,
            salt,
            role,
            customer_id
        ) = user

        if isinstance(stored_hash, bytes):
            stored_hash = stored_hash.decode("utf-8")

        if isinstance(salt, bytes):
            salt = salt.decode("utf-8")

        stored_hash = str(stored_hash).strip()
        salt = str(salt).strip()

        entered_hash = hash_password(
            password,
            salt
        )

        password_matches = secrets.compare_digest(
            entered_hash,
            stored_hash
        )

        if not password_matches:
            return None

        return {
            "user_id": user_id,
            "username": db_username,
            "role": role,
            "customer_id": customer_id
        }

    except mysql.connector.Error as e:

        print("Login database error:", e)

        return None

    finally:

        cursor.close()
        db.close()


# ==========================================
# CHECK USERNAME
# ==========================================

def username_exists(cursor, username):

    cursor.execute("""
        SELECT COUNT(*)
        FROM users
        WHERE username = %s
    """, (username,))

    return cursor.fetchone()[0] > 0


# ==========================================
# CREATE STAFF ACCOUNT
# ADMIN ONLY - CALLED FROM APP.PY
# ==========================================

def create_staff(username, password):

    username = username.strip()

    if not username:
        return False, "Username cannot be empty."

    valid, message = validate_password(password)

    if not valid:
        return False, message

    db = connect_database()

    if not db:
        return False, "Database connection failed."

    cursor = db.cursor()

    try:

        # Check duplicate username

        if username_exists(cursor, username):

            return False, "This username is already taken."

        # Generate password hash

        salt = secrets.token_hex(16)

        password_hash = hash_password(
            password,
            salt
        )

        # Insert Staff account

        cursor.execute("""
            INSERT INTO users
            (username, password_hash, salt, role)
            VALUES (%s, %s, %s, 'Staff')
        """, (
            username,
            password_hash,
            salt
        ))

        db.commit()

        return True, "Staff account created successfully!"

    except mysql.connector.Error as e:

        db.rollback()

        return False, f"Error creating Staff account: {e}"

    finally:

        cursor.close()
        db.close()


# ==========================================
# CREATE CUSTOMER ACCOUNT
# ADMIN OR CUSTOMER SELF-REGISTRATION
# ==========================================

def create_customer_account(
    customer_id,
    username,
    password,
    email
):

    username = username.strip()
    email = email.strip()

    if not username or not password or not email:

        return False, "All fields are required."

    valid, message = validate_password(password)

    if not valid:
        return False, message

    if not re.fullmatch(
        r"[^@\s]+@[^@\s]+\.[^@\s]+",
        email
    ):

        return False, "Please enter a valid email address."

    db = connect_database()

    if not db:
        return False, "Database connection failed."

    cursor = db.cursor()

    try:

        # ======================================
        # VERIFY CUSTOMER ID
        # ======================================

        cursor.execute("""
            SELECT customer_id
            FROM customer
            WHERE customer_id = %s
        """, (customer_id,))

        customer = cursor.fetchone()

        if customer is None:

            return False, (
                "Customer ID not found. "
                "Please contact the service centre."
            )

        # ======================================
        # VERIFY REGISTERED EMAIL
        # ======================================

        cursor.execute("""
            SELECT customer_id
            FROM customer_email
            WHERE customer_id = %s
            AND LOWER(email) = LOWER(%s)
        """, (
            customer_id,
            email
        ))

        registered_email = cursor.fetchone()

        if registered_email is None:

            return False, (
                "This email does not match "
                "the registered Customer ID."
            )

        # ======================================
        # CHECK DUPLICATE USERNAME
        # ======================================

        if username_exists(cursor, username):

            return False, "This username is already taken."

        # ======================================
        # CHECK EXISTING CUSTOMER ACCOUNT
        # ======================================

        cursor.execute("""
            SELECT COUNT(*)
            FROM users
            WHERE customer_id = %s
        """, (customer_id,))

        if cursor.fetchone()[0] > 0:

            return False, (
                "An account already exists for this customer. "
                "Please log in."
            )

        # ======================================
        # CREATE CUSTOMER ACCOUNT
        # ======================================

        salt = secrets.token_hex(16)

        password_hash = hash_password(
            password,
            salt
        )

        cursor.execute("""
            INSERT INTO users
            (
                username,
                password_hash,
                salt,
                role,
                customer_id
            )
            VALUES (%s, %s, %s, 'Customer', %s)
        """, (
            username,
            password_hash,
            salt,
            customer_id
        ))

        db.commit()

        return True, "Customer account created successfully!"

    except mysql.connector.Error as e:

        db.rollback()

        return False, f"Error creating Customer account: {e}"

    finally:

        cursor.close()
        db.close()