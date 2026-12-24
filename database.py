import mysql.connector


def connect_database():
    try:
        db = mysql.connector.connect(
            host="gateway01.ap-northeast-1.prod.aws.tidbcloud.com",
            port=4000,
            user="4MkZfgLadMfaL53.root",
            password="1Gn3CyD85cq2EwzB",
            database="vehicle_service_db",
            connection_timeout=15
        )

        print("Database connected successfully!")
        return db

    except mysql.connector.Error as e:
        print("Database connection failed:", e)
        return None
