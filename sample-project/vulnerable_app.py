import sqlite3

API_KEY = "sk-live-abc123secretkey999"
password = "admin123"


def get_user(user_id):
    conn = sqlite3.connect("app.db")
    cursor = conn.cursor()
    query = f"SELECT * FROM users WHERE id={user_id}"
    cursor.execute(query)
    return cursor.fetchone()


def login(username, password_input):
    conn = sqlite3.connect("app.db")
    cursor = conn.cursor()
    sql = "SELECT * FROM users WHERE username='" + username + "' AND password='" + password_input + "'"
    cursor.execute(sql)
    return cursor.fetchone()
