import sqlite3

conn = sqlite3.connect("campus.db")
cursor = conn.cursor()

# Campus Information
cursor.execute("""
CREATE TABLE IF NOT EXISTS campus_info (
    id INTEGER PRIMARY KEY AUTOINCREMENT,
    question TEXT,
    answer TEXT
)
""")

cursor.execute("DELETE FROM campus_info")

data = [
    ("library timing", "Library timing is 9 AM to 5 PM."),
    ("college timing", "College timing is 9 AM to 4 PM."),
    ("exam date", "Please check the college exam timetable."),
    ("fees", "Please contact the college office for fee details."),
    ("department", "Please contact the college office for department location details."),
    ("hostel", "Please contact the college hostel office for hostel details."),
    ("bus", "Please contact the transport office for bus route and timing details."),
    ("principal", "Please contact the college office for principal office details."),
    ("library", "The college library is available for students during college working hours."),
    ("office", "Please contact the college office for administrative information."),
    ("canteen", "Please contact the college canteen for food and timing details."),
    ("transport", "Please contact the transport office for bus details.")
]

cursor.executemany(
    "INSERT INTO campus_info (question, answer) VALUES (?, ?)",
    data
)


# Students
cursor.execute("""
CREATE TABLE IF NOT EXISTS students (
    id INTEGER PRIMARY KEY AUTOINCREMENT,
    name TEXT NOT NULL,
    roll_number TEXT NOT NULL,
    department TEXT NOT NULL,
    username TEXT,
    password TEXT
)
""")


# Attendance
cursor.execute("""
CREATE TABLE IF NOT EXISTS attendance (
    id INTEGER PRIMARY KEY AUTOINCREMENT,
    roll_number TEXT NOT NULL,
    date TEXT NOT NULL,
    time TEXT NOT NULL,
    status TEXT NOT NULL
)
""")

conn.commit()
conn.close()

print("Database setup completed successfully!")
