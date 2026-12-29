import mysql.connector
import matplotlib.pyplot as plt
import numpy as np
import pandas as pd
from datetime import date
import matplotlib
matplotlib.use("Agg")
import matplotlib.pyplot as plt

from flask import Flask, render_template, request 


app = Flask(__name__, template_folder='Frontend/templates', static_folder='Frontend/templates', static_url_path='')
@app.after_request
def add_popup(response):
    if request.method == "POST" and response.status_code == 200:
        message = response.get_data(as_text=True)
        if not message.startswith("<"):
            response.set_data("<script>alert('" + message + "'); window.location.href='" + request.path + "';</script>")
    return response

@app.route("/")
def home():
    return  render_template("index.html")


@app.route("/rules")
def rules():
    return render_template("rules.html")

@app.route("/dashboard")
def dashboard():
    return render_template("index.html")


@app.route("/application", methods=["GET", "POST"])
def application():
    if request.method == "POST":
        name = request.form["name"]
        age = request.form["age"]
        email = request.form["email"]
        phone = request.form["phone"]
        city = request.form["city"]

        query = """
        INSERT INTO Students
        (Student_Name, Age, Email, phone_Number, City)
        VALUES (%s, %s, %s, %s, %s)
        """
        values = (name, age, email, phone, city)

        cursor.execute("SELECT * FROM Students WHERE Email = %s", (email,))

        if cursor.fetchall():
            message = "Already registered"
        else:
            cursor.execute(query, values)
            db.commit()
            message = "Successfully registered"

        return "<script>alert('" + message + "'); window.location.href='/application';</script>"

    return render_template("application.html")

   


db = mysql.connector.connect(
    host="localhost",
    user="root",
    password="V1995@tae",
    database="Hostel_ManagementDB",
    autocommit=True
)

cursor = db.cursor()
@app.route("/applications", methods=["GET", "POST"])
def applications():
    if request.method == "POST":
        student_id = request.form["student_id"]
        status = request.form["status"]

        query = """
        UPDATE Students
        SET Application_Status = %s
        WHERE StudentID = %s
        """

        cursor.execute(query, (status, student_id))
        db.commit()

        if cursor.rowcount > 0:
            return "Application status updated successfully!"

        return "Student not found!"

    return render_template("index.html", show_status=True)

@app.route("/allocate", methods=["GET", "POST"])
def allocate_page():
    if request.method == "POST":
        student_id = int(request.form["student_id"])
        room_id = int(request.form["room_id"])

        cursor.execute(
            "SELECT Application_Status FROM Students WHERE StudentID = %s",
            (student_id,)
        )
        student = cursor.fetchone()

        if student is None:
            return "Student not found!"

        if student[0] != "Approved":
            return "Application is not approved!"

        cursor.execute(
            "SELECT Capacity FROM Rooms WHERE RoomID = %s",
            (room_id,)
        )
        room = cursor.fetchone()

        if room is None:
            return "Room not found!"

        cursor.execute(
            """SELECT COUNT(*) FROM Allocations
            WHERE RoomID = %s AND Status = 'Active'""",
            (room_id,)
        )
        occupied = cursor.fetchone()[0]

        if occupied >= room[0]:
            return "Room is full!"

        cursor.execute(
            """SELECT AllocationID FROM Allocations
            WHERE StudentID = %s AND Status = 'Active'""",
            (student_id,)
        )

        if cursor.fetchone() is not None:
            return "Student already has a room!"

        cursor.execute(
            "INSERT INTO Allocations (StudentID, RoomID) VALUES (%s, %s)",
            (student_id, room_id)
        )
        db.commit()

        return "Room allocated successfully!"

    return render_template("index.html", show_allocate=True)

@app.route("/record-payment", methods=["GET", "POST"])
def payment_page():
    if request.method == "POST":
        student_id = request.form["student_id"]

        cursor.execute(
            """SELECT AllocationID FROM Allocations
            WHERE StudentID = %s AND Status = 'Active'""",
            (student_id,)
        )
        allocation = cursor.fetchone()

        if allocation is None:
            return "No active room found for this student!"

        amount = float(request.form["amount"])
        month = request.form["month"]
        due_date = request.form["due_date"]
        status = request.form["status"]

        if amount <= 0:
            return "Amount must be greater than zero!"

        payment_date = date.today() if status == "Paid" else None

        query = """
        INSERT INTO Payments
        (StudentID, AllocationID, Amount, Payment_Date,
        Due_Date, Payment_Month, Payment_Status)
        VALUES (%s, %s, %s, %s, %s, %s, %s)
        """

        values = (
            student_id, allocation[0], amount,
            payment_date, due_date, month, status
        )

        cursor.execute(query, values)
        db.commit()

        return "Payment recorded successfully!"

    return render_template("index.html", show_payment=True)

@app.route("/rooms")
def rooms_page():
    cursor.execute("SELECT * FROM Rooms")
    rooms = cursor.fetchall()
    print("Room records:", rooms)

    return render_template("index.html", rooms=rooms, show_rooms= True)


@app.route("/payments")
def payments_page():
    cursor.execute("""
        SELECT Students.Student_Name, Payments.Amount,
               Payments.Payment_Month, Payments.Due_Date,
               Payments.Payment_Date, Payments.Payment_Status
        FROM Payments
        INNER JOIN Students
        ON Payments.StudentID = Students.StudentID
        ORDER BY Payments.Due_Date
    """)

    payments = cursor.fetchall()

    return render_template(
        "index.html",
        payments=payments,
        show_payments=True
    )

@app.route("/release-room", methods=["GET", "POST"])
def release_room_page():
    if request.method == "POST":
        allocation_id = request.form["allocation_id"]

        cursor.execute(
            """SELECT AllocationID FROM Allocations
            WHERE AllocationID = %s AND Status = 'Active'""",
            (allocation_id,)
        )

        allocation = cursor.fetchone()

        if allocation is None:
            return "Active allocation not found!"

        cursor.execute(
            """UPDATE Allocations
            SET Status = 'Released',
            Leaving_Date = CURRENT_DATE
            WHERE AllocationID = %s""",
            (allocation_id,)
        )

        db.commit()

        return "Room released successfully!"

    return render_template("index.html", show_release=True)

def register_student():
    name = input("Enter student name: ")
    age = int(input("Enter age: "))
    email = input("Enter email: ")
    phone = input("Enter phone number: ")
    city = input("Enter city: ")

    cursor.execute(
        "SELECT * FROM Students WHERE Email = %s",
        (email,)
    )

    if cursor.fetchone():
        print("Student is already registered!")
        return

    query = """
    INSERT INTO Students
    (Student_Name, Age, Email, phone_Number, City)
    VALUES (%s, %s, %s, %s, %s)
    """

    values = (name, age, email, phone, city)

    cursor.execute(query, values)
    db.commit()

    print("Student registered successfully!")

def show_rooms():
    query = """
    SELECT Rooms.RoomID, Rooms.Room_Number,
    Rooms.Room_Category, Rooms.Capacity,
    Rooms.Monthly_Fee, COUNT(Allocations.AllocationID)
    FROM Rooms
    LEFT JOIN Allocations
    ON Rooms.RoomID = Allocations.RoomID
    AND Allocations.Status = 'Active'
    GROUP BY Rooms.RoomID, Rooms.Room_Number,
    Rooms.Room_Category, Rooms.Capacity,
    Rooms.Monthly_Fee
    """

    cursor.execute(query)
    rooms = cursor.fetchall()

    if len(rooms) == 0:
        print("No rooms found")
    else:
        for room in rooms:
            print("\nRoom ID:", room[0])
            print("Room Number:", room[1])
            print("Category:", room[2])
            print("Capacity:", room[3])
            print("Monthly Fee:", room[4])
            print("Occupied Beds:", room[5])
            print("Available Beds:", room[3] - room[5])


def allocate_room():
    student_id = int(input("Enter student ID: "))

    query = """
    SELECT StudentID, Application_Status
    FROM Students
    WHERE StudentID = %s
    """
    cursor.execute(query, (student_id,))
    student = cursor.fetchone()
    if student is None:
        print("Student not found")
        return
    print("Student status:", repr(student[1]))

    if student[1] != "Approved":
        print("Application is not approved yet")
        return

    query = """
    SELECT AllocationID
    FROM Allocations
    WHERE StudentID = %s AND Status = 'Active'
    """
    cursor.execute(query, (student_id,))
    old_room = cursor.fetchone()

    if old_room is not None:
        print("Student already has a room")
    else:
        room_id = int(input("Enter room ID: "))

        query = """
        SELECT Rooms.Capacity,
        COUNT(Allocations.AllocationID)
        FROM Rooms
        LEFT JOIN Allocations
        ON Rooms.RoomID = Allocations.RoomID
        AND Allocations.Status = 'Active'
        WHERE Rooms.RoomID = %s
        GROUP BY Rooms.RoomID, Rooms.Capacity
        """

        cursor.execute(query, (room_id,))
        room = cursor.fetchone()

        if room is None:
            print("Room not found")
        elif room[1] >= room[0]:
            print("Room is full")
        else:
            query = """
            INSERT INTO Allocations (StudentID, RoomID)
            VALUES (%s, %s)
            """
            cursor.execute(query, (student_id, room_id))
            db.commit()

            print("Room allocated successfully")


def record_payment():
    student_id = int(input("Enter student ID: "))

    query = "SELECT AllocationID FROM Allocations WHERE StudentID = %s AND Status = 'Active'"
    cursor.execute(query, (student_id,))
    allocation = cursor.fetchone()

    if allocation is None:
        print("No active room found")
    else:
        amount = float(input("Enter amount: "))
        month = input("Enter payment month: ")
        due_date = input("Enter due date (YYYY-MM-DD): ")

        print("1. Paid")
        print("2. Pending")
        print("3. Overdue")

        choice = input("Enter choice: ")

        if choice == "1":
            status = "Paid"
            payment_date = date.today()
        elif choice == "2":
            status = "Pending"
            payment_date = None
        elif choice == "3":
            status = "Overdue"
            payment_date = None
        else:
            status = ""
            payment_date = None
            print("Invalid choice")

        if status != "":
            if amount > 0:
                query = """
                INSERT INTO Payments
                (StudentID, AllocationID, Amount,
                Payment_Date, Due_Date, Payment_Month,
                Payment_Status)
                VALUES (%s, %s, %s, %s, %s, %s, %s)
                """

                values = (student_id, allocation[0], amount,
                          payment_date, due_date, month, status)

                cursor.execute(query, values)
                db.commit()

                print("Payment recorded successfully")
            else:
                print("Amount must be greater than zero")


def show_payments():
    query = """
    SELECT Students.Student_Name, Payments.Amount,
    Payments.Payment_Month, Payments.Due_Date,
    Payments.Payment_Date, Payments.Payment_Status
    FROM Payments
    INNER JOIN Students
    ON Payments.StudentID = Students.StudentID
    ORDER BY Payments.Due_Date
    """

    cursor.execute(query)
    payments = cursor.fetchall()

    if len(payments) == 0:
        print("No payment records found")
    else:
        for payment in payments:
            print("\nStudent:", payment[0])
            print("Amount:", payment[1])
            print("Month:", payment[2])
            print("Due Date:", payment[3])
            print("Payment Date:", payment[4])
            print("Status:", payment[5])


def release_room():
    allocation_id = int(input("Enter allocation ID: "))

    query = "SELECT AllocationID FROM Allocations WHERE AllocationID = %s AND Status = 'Active'"
    cursor.execute(query, (allocation_id,))
    allocation = cursor.fetchone()

    if allocation is None:
        print("Allocation not found")
    else:
        query = """
        UPDATE Allocations
        SET Status = 'Released',
        Leaving_Date = CURRENT_DATE
        WHERE AllocationID = %s
        """

        cursor.execute(query, (allocation_id,))
        db.commit()

        print("Room released successfully")

def update_application_status():
    student_id = int(input("Enter student ID: "))
    status = input("Enter status (Approved/Rejected): ").strip().title()

    if status not in ("Approved", "Rejected"):
        print("Invalid status")
        return

    query = """
    UPDATE Students
    SET Application_Status = %s
    WHERE StudentID = %s
    """

    cursor.execute(query, (status, student_id))
    db.commit()

    if cursor.rowcount > 0:
        print("Application status updated successfully")
    else:
        print("Student not found")

@app.route("/occupancy")
def occupancy_chart():
    query = """
    SELECT Room_Category, SUM(Capacity), SUM(Occupied)
    FROM (
        SELECT Rooms.RoomID, Rooms.Room_Category,
        Rooms.Capacity,
        COUNT(Allocations.AllocationID) AS Occupied
        FROM Rooms
        LEFT JOIN Allocations
        ON Rooms.RoomID = Allocations.RoomID
        AND Allocations.Status = 'Active'
        GROUP BY Rooms.RoomID, Rooms.Room_Category,
        Rooms.Capacity
    ) AS RoomData
    GROUP BY Room_Category
    """

    cursor.execute(query)
    rooms = cursor.fetchall()

    if len(rooms) == 0:
        return "No room data found"
    else:
        data = pd.DataFrame(
            rooms,
            columns=["Category", "Capacity", "Occupied"]
        )

        categories = data["Category"].tolist()
        occupied = np.array(data["Occupied"]).astype(int)
        capacity = np.array(data["Capacity"]).astype(int)

        available = capacity - occupied

        total_occupied = np.sum(occupied)
        total_available = np.sum(available)
        average_occupied = np.mean(occupied)

        print("Total Occupied Beds:", total_occupied)
        print("Total Available Beds:", total_available)
        print("Average Occupied Beds:", average_occupied)

        plt.bar(categories, occupied, label="Occupied Beds")
        plt.bar(categories, available, bottom=occupied,
                label="Available Beds")

        plt.xlabel("Room Category")
        plt.ylabel("Number of Beds")
        plt.title("Hostel Room Occupancy")
        plt.legend()
        plt.savefig("Frontend/templates/occupancy.png")
        plt.close()

        return app.send_static_file("occupancy.png")

def terminal_menu():
    while True:
        print("\n===== HOSTEL MANAGEMENT SYSTEM =====")
        print("1. Register Student")
        print("2. Update Application Status")
        print("3. Show Rooms")
        print("4. Allocate Room")
        print("5. Record Payment")
        print("6. Show Payments")
        print("7. Release Room")
        print("8. Exit")

        choice = input("Enter your choice: ")

        if choice == "1":
            register_student()

        elif choice == "2":
            update_application_status()

        elif choice == "3":
            show_rooms()

        elif choice == "4":
            allocate_room()

        elif choice == "5":
            record_payment()

        elif choice == "6":
            show_payments()

        elif choice == "7":
            release_room()

        elif choice == "8":
            print("Thank you for using Hostel Management System!")
            break

        else:
            print("Invalid choice! Try again.")

if __name__ == "__main__":
    import threading

    website_thread = threading.Thread(
        target=lambda: app.run(debug=False, use_reloader=False)
    )

    website_thread.daemon = True
    website_thread.start()

    terminal_menu()


