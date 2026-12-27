CREATE DATABASE Hostel_ManagementDB;

USE Hostel_ManagementDB;
CREATE TABLE Students(
    StudentID INT AUTO_INCREMENT PRIMARY KEY,
    Student_Name VARCHAR(100) NOT NULL,
    Age INT NOT NULL,
    Email VARCHAR(100) Unique NOT NULL,
    phone_Number VARCHAR(20),
    City VARCHAR(100),
    Registration_date DATE DEFAULT (CURRENT_DATE)
);


USE Hostel_ManagementDB;
ALTER TABLE Students
ADD Application_Status VARCHAR(20) DEFAULT 'Pending';


USE Hostel_ManagementDB;
CREATE TABLE Rooms (
    RoomID INT AUTO_INCREMENT PRIMARY KEY,
    Room_Number VARCHAR(20) UNIQUE NOT NULL,
    Room_Category VARCHAR(50) NOT NULL,
    Capacity INT NOT NULL,
    Monthly_Fee DECIMAL(10,2) NOT NULL
);
use hostel_managementdb;
INSERT INTO Rooms (Room_Number, Room_Category, Capacity, Monthly_Fee) VALUES
('101', 'Single', 1, 15000),
('102', 'Double', 2, 10000),
('103', 'Triple', 3, 8000);
USE Hostel_ManagementDB;
ALTER TABLE Rooms
ADD CONSTRAINT chk_room_capacity
CHECK (Capacity > 0);

ALTER TABLE Rooms
ADD CONSTRAINT chk_monthly_fee
CHECK (Monthly_Fee > 0);

USE Hostel_ManagementDB;

CREATE TABLE Allocations (
    AllocationID INT AUTO_INCREMENT PRIMARY KEY,
    StudentID INT NOT NULL,
    RoomID INT NOT NULL,
    Allocation_Date DATE DEFAULT (CURRENT_DATE),
    Leaving_Date DATE NULL,
    Status VARCHAR(20) DEFAULT 'Active',

    FOREIGN KEY (StudentID)
        REFERENCES Students(StudentID),

    FOREIGN KEY (RoomID)
        REFERENCES Rooms(RoomID)
);

USE Hostel_ManagementDB;

CREATE TABLE Payments (
    PaymentID INT AUTO_INCREMENT PRIMARY KEY,
    StudentID INT NOT NULL,
    AllocationID INT NOT NULL,
    Amount DECIMAL(10,2) NOT NULL,
    Payment_Date DATE NULL,
    Due_Date DATE NOT NULL,
    Payment_Month VARCHAR(30),
    Payment_Status VARCHAR(20) DEFAULT 'Pending',

    FOREIGN KEY (StudentID)
        REFERENCES Students(StudentID),

    FOREIGN KEY (AllocationID)
        REFERENCES Allocations(AllocationID)
);
USE Hostel_ManagementDB;

SELECT
    Rooms.RoomID,
    Rooms.Room_Number,
    Rooms.Room_Category,
    Rooms.Capacity,
    COUNT(Allocations.AllocationID) AS Occupied,
    Rooms.Capacity - COUNT(Allocations.AllocationID)
        AS Available
FROM Rooms
LEFT JOIN Allocations
    ON Rooms.RoomID = Allocations.RoomID
    AND Allocations.Status = 'Active'
GROUP BY
    Rooms.RoomID,
    Rooms.Room_Number,
    Rooms.Room_Category,
    Rooms.Capacity;

USE Hostel_ManagementDB; 
SELECT
    Students.StudentID,
    Students.Student_Name,
    Students.Email,
    Rooms.Room_Number,
    Rooms.Room_Category,
    Allocations.Allocation_Date,
    Allocations.Status
FROM Allocations
INNER JOIN Students
    ON Allocations.StudentID = Students.StudentID
INNER JOIN Rooms
    ON Allocations.RoomID = Rooms.RoomID;

USE Hostel_ManagementDB; 
SELECT
    Students.Student_Name,
    Payments.Amount,
    Payments.Payment_Month,
    Payments.Due_Date,
    Payments.Payment_Date,
    Payments.Payment_Status
FROM Payments
INNER JOIN Students
    ON Payments.StudentID = Students.StudentID
ORDER BY Payments.Due_Date;

USE Hostel_ManagementDB; 
SELECT
    Payment_Status,
    COUNT(*) AS Total_Payments,
    SUM(Amount) AS Total_Amount
FROM Payments
GROUP BY Payment_Status;

USE Hostel_ManagementDB; 
SELECT
    Students.Student_Name,
    Payments.Amount,
    Payments.Due_Date,
    Payments.Payment_Status
FROM Payments
INNER JOIN Students
    ON Payments.StudentID = Students.StudentID
WHERE Payments.Payment_Status IN ('Pending', 'Overdue');




