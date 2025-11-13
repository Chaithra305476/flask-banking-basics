import sqlite3

conn = sqlite3.connect('bank.db')
for row in conn.execute("SELECT * FROM users"):
    print(row)
conn.close()
