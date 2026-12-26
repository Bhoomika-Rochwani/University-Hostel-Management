import mysql.connector
import matplotlib.pyplot as plt
import numpy as np
import pandas as pd
from datetime import date

from flask import Flask, render_template
import mysql.connector

app = Flask(__name__, template_folder='Frontend/templates', static_folder='Frontend/templates', static_url_path='')
@app.route("/")
def home():
    return  render_template("index.html")


@app.route("/rules")
def rules():
    return render_template("rules.html")


@app.route("/application")
def application():
    return render_template("application.html")


if __name__ == "__main__":
    app.run(debug=True)

db = mysql.connector.connect(
    host="localhost",
    user="root",
    password="",
    database="Hostel_ManagementDB"
)

cursor = db.cursor()


def register_student():
    name = input("Enter student name: ")
    age = int(input("Enter age: "))
    email = input("Enter email: ")
    phone = input("Enter phone number: ")
    city = input("Enter city: ")

    query = "INSERT INTO Students (Student_Name, Age, Email, phone_Number, City) VALUES (%s, %s, %s, %s, %s)"
    values = (name, age, email, phone, city)

    cursor.execute(query, values)
    db.commit()

    print("Student registered successfully")
    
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
        print("No room data found")
    else:
        data = pd.DataFrame(
            rooms,
            columns=["Category", "Capacity", "Occupied"]
        )

        categories = data["Category"].tolist()
        occupied = np.array(data["Occupied"])
        capacity = np.array(data["Capacity"])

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
        plt.show()

        
while True:
    print("\n===== UNIVERSITY HOSTEL MANAGEMENT =====")
    print("1. Register Student")
    print("2. Show Rooms")
    print("3. Allocate Room")
    print("4. Record Payment")
    print("5. Show Payments")
    print("6. Release Room")
    print("7. Occupancy Chart")
    print("8. Update Application Status")
    print("9. Exit")

    choice = input("Enter your choice: ")

    if choice == "1":
        register_student()
    elif choice == "2":
        show_rooms()
    elif choice == "3":
        allocate_room()
    elif choice == "4":
        record_payment()
    elif choice == "5":
        show_payments()
    elif choice == "6":
        release_room()
    elif choice == "7":
        occupancy_chart()
    elif choice == "8":
        update_application_status()
    elif choice == "9":
        print("Thank you for using Hostel Management System")
        cursor.close()
        db.close()
        break
    else:
        print("Invalid choice")


