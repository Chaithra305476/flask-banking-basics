


from flask import Flask, render_template, request, redirect, session
import sqlite3
from datetime import datetime

app = Flask(__name__)
app.secret_key = "chaithra_secret_key"
import sqlite3

def get_conn():
    return sqlite3.connect('bank.db')

# Database setup
def init_db():
    conn = sqlite3.connect("bank.db")
    cursor = conn.cursor()
    cursor.execute('''
        CREATE TABLE IF NOT EXISTS users (
            id INTEGER PRIMARY KEY AUTOINCREMENT,
            username TEXT UNIQUE,
            password TEXT,
            balance REAL DEFAULT 0
        )
    ''')
    cursor.execute('''
        CREATE TABLE IF NOT EXISTS transactions (
            id INTEGER PRIMARY KEY AUTOINCREMENT,
            user_id INTEGER,
            type TEXT,
            amount REAL,
            date TEXT,
            FOREIGN KEY(user_id) REFERENCES users(id)
        )
    ''')
    conn.commit()
    conn.close()

init_db()

def get_conn():
    return sqlite3.connect("bank.db")

@app.route('/')
def index():
    return render_template('index.html')

@app.route('/register', methods=['GET','POST'])
def register():
    if request.method == 'POST':
        username = request.form['username']
        password = request.form['password']
        conn = get_conn()
        try:
            conn.execute("INSERT INTO users (username, password) VALUES (?, ?)", (username, password))
            conn.commit()
            return redirect('/login')
        except:
            return "Username already exists!"
        finally:
            conn.close()
    return render_template('register.html')

@app.route('/login', methods=['GET','POST'])
def login():
    if request.method == 'POST':
        username = request.form['username']
        password = request.form['password']
        conn = get_conn()
        user = conn.execute("SELECT * FROM users WHERE username=? AND password=?", (username, password)).fetchone()
        conn.close()
        if user:
            session['user_id'] = user[0]
            session['username'] = user[1]
            return redirect('/dashboard')
        else:
            return "Invalid credentials!"
    return render_template('login.html')

@app.route('/dashboard')
def dashboard():
    if 'user_id' not in session:
        return redirect('/login')
    conn = get_conn()
    user_id = session['user_id']
    balance = conn.execute("SELECT balance FROM users WHERE id=?", (user_id,)).fetchone()[0]
    conn.close()
    return render_template('dashboard.html', username=session['username'], balance=balance)

@app.route('/transactions', methods=['GET','POST'])
def transactions():
    if 'user_id' not in session:
        return redirect('/login')
    conn = get_conn()
    user_id = session['user_id']
    if request.method == 'POST':
        txn_type = request.form['type']
        amount = float(request.form['amount'])
        balance = conn.execute("SELECT balance FROM users WHERE id=?", (user_id,)).fetchone()[0]
        if txn_type == 'Withdraw' and amount > balance:
            return "Insufficient balance!"
        if txn_type == 'Deposit':
            balance += amount
        else:
            balance -= amount
        conn.execute("UPDATE users SET balance=? WHERE id=?", (balance, user_id))
        conn.execute("INSERT INTO transactions (user_id, type, amount, date) VALUES (?, ?, ?, ?)",
                     (user_id, txn_type, amount, datetime.now().strftime("%Y-%m-%d %H:%M:%S")))
        conn.commit()
    txns = conn.execute("SELECT * FROM transactions WHERE user_id=?", (user_id,)).fetchall()
    balance = conn.execute("SELECT balance FROM users WHERE id=?", (user_id,)).fetchone()[0]
    conn.close()
    return render_template('transactions.html', txns=txns, balance=balance)

@app.route('/logout')
def logout():
    session.clear()
    return redirect('/')

if __name__ == '__main__':
    app.run(debug=True)
