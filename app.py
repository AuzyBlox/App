from flask import Flask, render_template_string, request, redirect, url_for
import sqlite3

app = Flask(__name__)
DB_FILE = "online_database.db"

def init_db():
    conn = sqlite3.connect(DB_FILE)
    cursor = conn.cursor()
    cursor.execute('''
        CREATE TABLE IF NOT EXISTS users (
            id INTEGER PRIMARY KEY AUTOINCREMENT,
            name TEXT NOT NULL UNIQUE,
            favorite_color TEXT NOT NULL
        )
    ''')
    conn.commit()
    conn.close()

# HTML Template integrated directly into the Python code for easy setup
HTML_TEMPLATE = '''
<!DOCTYPE html>
<html>
<head>
    <title>Favorite Color Database</title>
    <style>
        body { font-family: Arial, sans-serif; margin: 40px; background-color: #f4f4f9; }
        .container { max-width: 600px; background: white; padding: 20px; border-radius: 8px; box-shadow: 0px 0px 10px rgba(0,0,0,0.1); }
        input[type="text"] { width: 90%; padding: 10px; margin: 10px 0; border: 1px solid #ccc; border-radius: 4px; }
        input[type="submit"] { background: #4CAF50; color: white; padding: 10px 15px; border: none; border-radius: 4px; cursor: pointer; }
        .user-card { background: #eef; padding: 10px; margin: 5px 0; border-radius: 4px; display: flex; justify-content: space-between; }
    </style>
</head>
<body>
<div class="container">
    <h2>🎨 Public Favorite Color Database</h2>
    
    <h3>Add or Update Your Color</h3>
    <form method="POST" action="/add">
        <input type="text" name="username" placeholder="Your Name" required><br>
        <input type="text" name="color" placeholder="Favorite Color" required><br>
        <input type="submit" value="Save to Database">
    </form>
    
    <hr>

    <h3>Search Users</h3>
    <form method="GET" action="/">
        <input type="text" name="search" placeholder="Search by name..." value="{{ search_query }}">
        <input type="submit" value="Search">
    </form>

    <h3>👥 Registered Users</h3>
    {% for user in users %}
        <div class="user-card">
            <strong>{{ user[0] }}</strong> 
            <span>Likes: <span style="color: {{ user[1] }}; font-weight: bold;">{{ user[1] }}</span></span>
        </div>
    {% else %}
        <p>No users found.</p>
    {% endfor %}
</div>
</body>
</html>
'''

@app.route('/')
def index():
    search_query = request.args.get('search', '')
    conn = sqlite3.connect(DB_FILE)
    cursor = conn.cursor()
    
    if search_query:
        cursor.execute("SELECT name, favorite_color FROM users WHERE name LIKE ?", (f"%{search_query}%",))
    else:
        cursor.execute("SELECT name, favorite_color FROM users")
        
    users = cursor.fetchall()
    conn.close()
    return render_template_string(HTML_TEMPLATE, users=users, search_query=search_query)

@app.route('/add', methods=['POST'])
def add():
    name = request.form.get('username')
    color = request.form.get('color')
    
    if name and color:
        conn = sqlite3.connect(DB_FILE)
        cursor = conn.cursor()
        cursor.execute("INSERT OR REPLACE INTO users (name, favorite_color) VALUES (?, ?)", (name.strip(), color.strip().lower()))
        conn.commit()
        conn.close()
        
    return redirect(url_for('index'))

if __name__ == '__main__':
    init_db()
    # Runs the app locally or on a server hosting environment
    app.run(host='0.0.0.0', port=5000)