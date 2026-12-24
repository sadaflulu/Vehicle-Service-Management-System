import mysql.connector
import streamlit as st


def connect_database():

    try:

        db_config = st.secrets["mysql"]

        db = mysql.connector.connect(
            host=db_config["host"],
            user=db_config["user"],
            password=db_config["password"],
            database=db_config["database"]
        )

        return db

    except Exception as e:

        print("Database connection error:", e)
        return None