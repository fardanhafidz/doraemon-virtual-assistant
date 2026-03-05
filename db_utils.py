import os
import json
import psycopg2
from dotenv import load_dotenv

load_dotenv()

DATABASE_URL = os.getenv("DATABASE_URL")

def get_connection():
    if not DATABASE_URL:
        raise Exception("DATABASE_URL is not set!")
    return psycopg2.connect(DATABASE_URL, sslmode='require')

def init_db():
    if not DATABASE_URL:
        print("Warning: DATABASE_URL is not set. Database not initialized.")
        return

    try:
        conn = get_connection()
        cursor = conn.cursor()
        cursor.execute('''
            CREATE TABLE IF NOT EXISTS conversations (
                phone_number TEXT PRIMARY KEY,
                history TEXT
            )
        ''')
        conn.commit()
        cursor.close()
        conn.close()
        print("Database initialized successfully.")
    except Exception as e:
        print(f"Failed to initialize database: {e}")

def get_history(phone_number: str):
    if not DATABASE_URL:
        return []

    try:
        conn = get_connection()
        cursor = conn.cursor()
        cursor.execute("SELECT history FROM conversations WHERE phone_number=%s", (phone_number,))
        row = cursor.fetchone()
        cursor.close()
        conn.close()
        if row:
            return json.loads(row[0])
    except Exception as e:
        print(f"Error getting history: {e}")
        
    return []

def save_history(phone_number: str, history: list):
    if not DATABASE_URL:
        return

    try:
        conn = get_connection()
        cursor = conn.cursor()
        history_json = json.dumps(history)
        cursor.execute('''
            INSERT INTO conversations (phone_number, history)
            VALUES (%s, %s)
            ON CONFLICT (phone_number) 
            DO UPDATE SET history = EXCLUDED.history
        ''', (phone_number, history_json))
        conn.commit()
        cursor.close()
        conn.close()
    except Exception as e:
        print(f"Error saving history: {e}")

# Call init_db immediately to ensure the table is created
init_db()
