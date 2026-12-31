import cv2

saved_face = cv2.imread("faces/001.jpg", cv2.IMREAD_GRAYSCALE)

if saved_face is None:
    print("Saved face not found")
    exit()

saved_face = cv2.resize(saved_face, (100, 100))

camera = cv2.VideoCapture(0)

face_cascade = cv2.CascadeClassifier(
    cv2.data.haarcascades + "haarcascade_frontalface_default.xml"
)

print("Face recognition started")
print("Press Q to close")

while True:

    success, frame = camera.read()

    if not success:
        print("Camera not available")
        break

    gray = cv2.cvtColor(frame, cv2.COLOR_BGR2GRAY)

    faces = face_cascade.detectMultiScale(
        gray,
        scaleFactor=1.1,
        minNeighbors=5
    )

    for (x, y, w, h) in faces:

        current_face = gray[y:y+h, x:x+w]
        current_face = cv2.resize(current_face, (100, 100))

        difference = cv2.absdiff(saved_face, current_face)
        score = difference.mean()

        if score < 60:
            text = "Student 001"
        else:
            text = "Unknown"

        cv2.rectangle(
            frame,
            (x, y),
            (x + w, y + h),
            (0, 255, 0),
            2
        )

        cv2.putText(
            frame,
            text,
            (x, y - 10),
            cv2.FONT_HERSHEY_SIMPLEX,
            0.8,
            (0, 255, 0),
            2
        )

    cv2.imshow("Face Recognition", frame)

    if cv2.waitKey(1) & 0xFF == ord("q"):
        break

camera.release()
cv2.destroyAllWindows()
