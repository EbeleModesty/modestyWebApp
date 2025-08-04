from flask import Flask, render_template, request, redirect, url_for, session
import psycopg2.extras
from psycopg2 import connect
from werkzeug.security import generate_password_hash, check_password_hash
import psycopg2

def connect_db():
    return psycopg2.connect(
        dbname="postgres",
        user="postgres",
        password="ebele",
        host="localhost",
        port="5432"
    )
app = Flask(__name__)
app.secret_key = 'secret-key-for-session'

# Home route redirects to login
@app.route('/')
def home():
    return redirect(url_for('login'))

# SIGN UP
@app.route('/signup', methods=['GET', 'POST'])
def signup():
    if request.method == 'POST':
        username = request.form['username']
        email = request.form['email']
        password = generate_password_hash(request.form['password'])

        conn = connect_db()
        cur = conn.cursor()
        try:
            cur.execute("INSERT INTO users (username, email, password) VALUES (%s, %s, %s)",
                        (username, email, password))
            conn.commit()
            return redirect(url_for('login'))
        except Exception as e:
            conn.rollback()
            return "Signup failed: " + str(e)
        finally:
            cur.close()
            conn.close()

    return render_template('signup.html')

# LOGIN
@app.route('/login', methods=['GET', 'POST'])
def login():
    if request.method == 'POST':
        username = request.form['username']
        password_input = request.form['password']

        conn = connect_db()
        cur = conn.cursor(cursor_factory=psycopg2.extras.DictCursor)
        cur.execute("SELECT * FROM users WHERE username = %s", (username,))
        user = cur.fetchone()
        cur.close()
        conn.close()

        if user and check_password_hash(user['password'], password_input):
            session['user_id'] = user['id']
            session['username'] = user['username']
            return redirect(url_for('dashboard'))
        else:
            return "Invalid credentials"

    return render_template('login.html')

# DASHBOARD
@app.route('/dashboard')
def dashboard():
    if 'user_id' in session:
        return render_template('dashboard.html', username=session['username'])
    return redirect(url_for('login'))

# LOGOUT
@app.route('/logout')
def logout():
    session.clear()
    return redirect(url_for('login'))

if __name__ == '__main__':
    app.run(debug=True)


