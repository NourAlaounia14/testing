import sqlite3

conn = sqlite3.connect("resumes.db")
c = conn.cursor()
c.execute("SELECT * FROM resumes")
rows = c.fetchall()

for row in rows:
    print(row)

conn.close()
