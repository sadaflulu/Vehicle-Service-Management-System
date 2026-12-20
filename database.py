import mysql.connector

def connect_database():

    try:

        db = mysql.connector.connect(
            host="localhost",
            user="root",
            password="root@123",
            database="vehicle_service_db"
        )

        print("Database connected successfully!")

        return db

    except mysql.connector.Error as e:

        print("Database connection failed:", e)

        return None