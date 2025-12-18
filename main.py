import flask
import sqlite3
from flask_limiter import Limiter
from flask_limiter.util import get_remote_address

import os
from dotenv import load_dotenv, dotenv_values 

load_dotenv()
adminkey = os.getenv("ADMIN_KEY")
validToken = os.getenv("API_TOKEN")


app = flask.Flask(
    __name__,
    static_folder="static",
    static_url_path="/"
)

limiter = Limiter(
    get_remote_address,
    app=app,
    default_limits=["200 per day"],
    storage_uri="memory://",
)


conn = sqlite3.connect('gifts.db') 
cursor = conn.cursor()  
cursor.execute('''
    CREATE TABLE IF NOT EXISTS gifts (
        id INTEGER PRIMARY KEY AUTOINCREMENT,
        name TEXT NOT NULL,
        location TEXT NOT NULL,
        gift TEXT NOT NULL,
        fulfilled BOOLEAN NOT NULL DEFAULT 0
    )
''')
conn.commit()  
conn.close()

conn = sqlite3.connect('users.db')
cursor = conn.cursor()
cursor.execute('''
    CREATE TABLE IF NOT EXISTS users (
        id INTEGER PRIMARY KEY AUTOINCREMENT,
        username TEXT NOT NULL UNIQUE,
        pwdhash TEXT NOT NULL
        
    )
''')
conn.commit()
conn.close()


@app.get("/")
@limiter.exempt
def index():
    return flask.send_from_directory("static", "index.html")

@app.get("/register")
def register_page():
    return flask.send_from_directory("static", "register.html")

@app.post("/api/register")
@limiter.limit("5 per hour")
def register():
    data = flask.request.get_json()
    username = data.get('username')
    pwdhash = data.get('pwdhash')
    adminkey = data.get('adminkey')
    
    if adminkey != adminkey:
        return flask.jsonify({"success": False, "message": "Invalid admin key"}), 403
    else:    
        conn = sqlite3.connect('users.db')
        cursor = conn.cursor()
        
        try:
            cursor.execute('INSERT INTO users (username, pwdhash) VALUES (?, ?)', (username, pwdhash))
            conn.commit()
        except sqlite3.IntegrityError:
            conn.close()
            return flask.jsonify({"success": False, "message": "Username already exists"}), 400
        
        conn.close()
        return flask.jsonify({"success": True}), 201


@app.get("/login")
def login_page():
    return flask.send_from_directory("static", "login.html")

@app.post("/api/login")
@limiter.limit("10 per hour")
def login():
    data = flask.request.get_json()
    username = data.get('username')
    pwdhash = data.get('pwdhash')

    conn = sqlite3.connect('users.db')
    cursor = conn.cursor()
    cursor.execute('SELECT * FROM users WHERE username = ? AND pwdhash = ?', (username, pwdhash))
    user = cursor.fetchone()
    conn.close()

    if user:
        return flask.jsonify({"success": True, "session_token": validToken}), 200
    return flask.jsonify({"success": False, "message": "Invalid credentials"}), 401

@app.get("/fulfill")
def fulfill_page():
    apitoken = flask.request.args.get('token')
    if apitoken != validToken:
        return flask.redirect('/login')
    return flask.send_from_directory("static", "fulfill.html")

@app.post("/api/gifts")
def create_gift():
    data = flask.request.get_json()
    name = data.get('name')
    gift = data.get('gift')
    location = data.get('location')
    
    
    conn = sqlite3.connect('gifts.db')
    cursor = conn.cursor()
    cursor.execute('INSERT INTO gifts (name, gift, location) VALUES (?, ?, ?)', (name, gift, location))
    conn.commit()
    conn.close()

    return '', 201
    
@app.get("/api/gifts")
def get_gifts():
    conn = sqlite3.connect('gifts.db')
    cursor = conn.cursor()
    cursor.execute('SELECT id, name, gift, fulfilled FROM gifts')
    rows = cursor.fetchall()
    conn.close()
    
    gifts = [{'id': row[0], 'name': row[1], 'gift': row[2], 'fulfilled': row[3]} for row in rows]
    return flask.jsonify(gifts)

@app.post("/api/fulfill")
def fulfill_gift():
    data = flask.request.get_json()
    apitoken = data.get('token')
    if apitoken != validToken:
       return flask.jsonify({"success": False, "message": "Invalid API token"}), 403 
    gift_id = data.get('id')
    fulfilled = data.get('fulfilled')
    if fulfilled:
        conn = sqlite3.connect('gifts.db')
        cursor = conn.cursor()
        cursor.execute('UPDATE gifts SET fulfilled = 1 WHERE id = ?', (gift_id,))
        conn.commit()
        conn.close()
    
    return '', 200



if __name__ == "__main__":
    app.run()