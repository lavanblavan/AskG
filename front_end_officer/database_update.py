import sqlite3

conn = sqlite3.connect("officers.db")
cursor = conn.cursor()

# Drop table if it's wrong
cursor.execute("DROP TABLE IF EXISTS officers")

# Create correct table
cursor.execute("""
    CREATE TABLE officers (
        id INTEGER PRIMARY KEY AUTOINCREMENT,
        email TEXT NOT NULL UNIQUE,
        password TEXT NOT NULL
    )
""")

# Add a sample officer (email + password)
cursor.execute("INSERT INTO officers (email, password) VALUES (?, ?)", 
               ("lavanalvin127@gmail.com", "Shieldars123@"))

conn.commit()
conn.close()

print("✅ officers.db reset with sample officer.")
