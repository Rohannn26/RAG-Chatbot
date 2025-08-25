import sqlite3

# Create a new SQLite database (or connect to it if it already exists)
conn = sqlite3.connect("employee_data2.db")
cursor = conn.cursor()

# Create the employees table with additional columns
cursor.execute("""
CREATE TABLE IF NOT EXISTS employee (
    employee_id TEXT PRIMARY KEY,
    password TEXT NOT NULL,
    name TEXT,             -- Added column
    department TEXT,       -- Added column
    role TEXT DEFAULT 'employee' -- Added column with default role
)
""")

# Insert sample employee data (replace with actual credentials)
cursor.executemany("""
INSERT OR IGNORE INTO employee (employee_id, password, name, department, role)
VALUES (?, ?, ?, ?, ?)
""", [
    ("E001", "pass123", "Rohan Macwan", "HR", "admin"),
    ("E002", "mypassword", "Mobin Vahora", "Engineering", "employee"),
    ("E003", "welcome@123", "Kushal Sonara", "Marketing", "employee")
])

# Commit changes and close the connection
conn.commit()
conn.close()

print("Database updated successfully: employee_data2.db")
