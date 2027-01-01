from flask import Flask, render_template, request, session
import sqlite3
import cv2
import os
from datetime import datetime
import database

app = Flask(__name__)
app.secret_key = "smart-campus-secret-key"


# ---------------- STUDENT LOGIN ----------------

@app.route("/student-login", methods=["GET", "POST"])
def student_login():

    if request.method == "POST":

        username = request.form["username"]
        password = request.form["password"]

        conn = sqlite3.connect("campus.db")
        cursor = conn.cursor()

        cursor.execute(
            "SELECT * FROM students WHERE username = ? AND password = ?",
            (username, password)
        )

        student = cursor.fetchone()

        conn.close()

        if student:
            session["student_id"] = student[0]
            return "Student Login Successful!"

        return "Invalid Register Number or Password."

    return render_template("student_login.html")


# ---------------- HOME ----------------

@app.route("/")
def home():
    return render_template("index.html")


# ---------------- ABOUT ----------------

@app.route("/about")
def about():
    return render_template("about.html")


# ---------------- STUDENT REGISTRATION ----------------

@app.route("/register", methods=["GET", "POST"])
def register():

    if request.method == "POST":

        name = request.form["name"]
        roll = request.form["roll"]
        department = request.form["department"]

        conn = sqlite3.connect("campus.db")
        cursor = conn.cursor()

        cursor.execute(
            """
            INSERT INTO students
            (name, roll_number, department)
            VALUES (?, ?, ?)
            """,
            (name, roll, department)
        )

        conn.commit()
        conn.close()

        return "Student registered successfully!"

    return render_template("register.html")


# ---------------- ATTENDANCE ----------------

@app.route("/attendance", methods=["GET", "POST"])
def attendance():

    if request.method == "POST":

        roll_number = request.form["roll_number"]

        conn = sqlite3.connect("campus.db")
        cursor = conn.cursor()

        now = datetime.now()

        cursor.execute(
            """
            INSERT INTO attendance
            (roll_number, date, time, status)
            VALUES (?, ?, ?, ?)
            """,
            (
                roll_number,
                now.strftime("%Y-%m-%d"),
                now.strftime("%H:%M:%S"),
                "Present"
            )
        )

        conn.commit()
        conn.close()

        return "Attendance marked successfully!"

    return render_template("attendance.html")


# ---------------- ATTENDANCE LIST ----------------

@app.route("/attendance-list")
def attendance_list():

    conn = sqlite3.connect("campus.db")
    cursor = conn.cursor()

    cursor.execute(
        """
        SELECT roll_number, date, time, status
        FROM attendance
        ORDER BY date DESC, time DESC
        """
    )

    records = cursor.fetchall()

    conn.close()

    return render_template(
        "attendance_list.html",
        records=records
    )


# ---------------- CAMPUS CHATBOT ----------------

@app.route("/ask", methods=["POST"])
def ask():

    data = request.get_json()
    question = data.get("question", "").strip().lower()

    answers = {

        "library timing":
        "Library timing is 9 AM to 5 PM.",

        "லைப்ரரி டைம்":
        "Library timing is 9 AM to 5 PM.",

        "college timing":
        "College timing is 9 AM to 4 PM.",

        "காலேஜ் டைம்":
        "College timing is 9 AM to 4 PM.",

        "exam date":
        "Please check the college exam timetable.",

        "எக்ஸாம் டேட்":
        "Please check the college exam timetable.",

        "fees":
        "Please contact the college office for fee details.",

        "ஃபீஸ்":
        "Please contact the college office for fee details.",

        "hostel":
        "Please contact the college hostel office for hostel details.",

        "ஹாஸ்டல்":
        "Please contact the college hostel office for hostel details.",

        "bus":
        "Please contact the transport office for bus route and timing details.",

        "பஸ்":
        "Please contact the transport office for bus route and timing details.",

        "principal":
        "Please contact the college office for principal office details.",

        "பிரின்சிபல்":
        "Please contact the college office for principal office details.",

        "department":
        "Please contact the college office for department location details.",

        "டிபார்ட்மெண்ட்":
        "Please contact the college office for department location details.",

        "டிபார்ட்மென்ட்":
        "Please contact the college office for department location details.",

        "library":
        "The college library is available during college working hours.",

        "canteen":
        "Please contact the college canteen for food and timing details.",

        "transport":
        "Please contact the transport office for bus details."
    }

    answer = answers.get(
        question,
        "Sorry, I don't have information about that."
    )

    return {"answer": answer}


# ---------------- FACE CAPTURE ----------------

@app.route("/capture-face", methods=["POST"])
def capture_face():

    roll = request.form.get("roll")

    if not roll:
        return "Roll number missing."

    os.makedirs("faces", exist_ok=True)

    camera = cv2.VideoCapture(0)

    face_cascade = cv2.CascadeClassifier(
        cv2.data.haarcascades +
        "haarcascade_frontalface_default.xml"
    )

    saved = False

    while True:

        success, frame = camera.read()

        if not success:
            break

        gray = cv2.cvtColor(
            frame,
            cv2.COLOR_BGR2GRAY
        )

        faces = face_cascade.detectMultiScale(
            gray,
            scaleFactor=1.1,
            minNeighbors=5
        )

        for (x, y, w, h) in faces:

            face = gray[y:y+h, x:x+w]

            face = cv2.resize(
                face,
                (100, 100)
            )

            cv2.imwrite(
                f"faces/{roll}.jpg",
                face
            )

            saved = True
            break

        cv2.imshow(
            "Face Capture - Press Q to close",
            frame
        )

        if saved:
            break

        if cv2.waitKey(1) & 0xFF == ord("q"):
            break

    camera.release()
    cv2.destroyAllWindows()

    if saved:
        return f"Face saved successfully for Roll Number {roll}"

    return "Face capture cancelled."


# ---------------- FACE ATTENDANCE ----------------

@app.route("/face-attendance", methods=["POST"])
def face_attendance():

    if not os.path.exists("faces"):
        return "No registered faces found."

    camera = cv2.VideoCapture(0)

    face_cascade = cv2.CascadeClassifier(
        cv2.data.haarcascades +
        "haarcascade_frontalface_default.xml"
    )

    registered_faces = {}

    for filename in os.listdir("faces"):

        if filename.endswith(".jpg"):

            roll = filename.replace(
                ".jpg",
                ""
            )

            saved_face = cv2.imread(
                os.path.join(
                    "faces",
                    filename
                ),
                cv2.IMREAD_GRAYSCALE
            )

            if saved_face is not None:

                saved_face = cv2.resize(
                    saved_face,
                    (100, 100)
                )

                registered_faces[roll] = saved_face

    recognized_roll = None

    for _ in range(100):

        success, frame = camera.read()

        if not success:
            break

        gray = cv2.cvtColor(
            frame,
            cv2.COLOR_BGR2GRAY
        )

        faces = face_cascade.detectMultiScale(
            gray,
            scaleFactor=1.1,
            minNeighbors=5
        )

        for (x, y, w, h) in faces:

            current_face = gray[y:y+h, x:x+w]

            current_face = cv2.resize(
                current_face,
                (100, 100)
            )

            best_score = 999999
            best_roll = None

            for roll, saved_face in registered_faces.items():

                difference = cv2.absdiff(
                    saved_face,
                    current_face
                )

                score = difference.mean()

                if score < best_score:
                    best_score = score
                    best_roll = roll

            if best_score < 60:
                recognized_roll = best_roll
                break

        if recognized_roll:
            break

        cv2.imshow(
            "Face Attendance - Press Q to close",
            frame
        )

        if cv2.waitKey(1) & 0xFF == ord("q"):
            break

    camera.release()
    cv2.destroyAllWindows()

    if recognized_roll:

        conn = sqlite3.connect("campus.db")
        cursor = conn.cursor()

        now = datetime.now()

        cursor.execute(
            """
            INSERT INTO attendance
            (roll_number, date, time, status)
            VALUES (?, ?, ?, ?)
            """,
            (
                recognized_roll,
                now.strftime("%Y-%m-%d"),
                now.strftime("%H:%M:%S"),
                "Present"
            )
        )

        conn.commit()
        conn.close()

        return (
            f"Student {recognized_roll} recognized. "
            "Attendance marked successfully!"
        )

    return "Face not recognized."
