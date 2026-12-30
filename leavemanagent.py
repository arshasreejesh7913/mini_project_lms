
import sqlite3
from datetime import datetime

# ---------------- DATABASE CONNECTION ----------------

connection = sqlite3.connect(r"D:\python\miniproject\miniprojectlms.db")
cursor = connection.cursor()


# ---------------- EMPLOYEE TABLE ----------------

cursor.execute("""
CREATE TABLE IF NOT EXISTS Employee(
    Empid TEXT PRIMARY KEY,
    Name TEXT,
    Designation TEXT,
    shift TEXT,
    passport_no TEXT,
    Workpermit_No TEXT,
    Team_lead_id TEXT
)
""")

cursor.execute("SELECT COUNT(*) FROM Employee")
if cursor.fetchone()[0] == 0:
    cursor.execute("""
    INSERT INTO Employee
    (Empid, Name, Designation, shift, passport_no, Workpermit_No, Team_lead_id)
    VALUES ('TL001', 'Ahmed Ali', 'Team Leader', 'Day', 'P1000001', 'WP1000001', '')
    """)
    cursor.execute("""
    INSERT INTO Employee
    (Empid, Name, Designation, shift, passport_no, Workpermit_No, Team_lead_id)
    VALUES ('EMP001', 'Rahul Kumar', 'Technician', 'Day', 'P2000001', 'WP2000001', 'TL001')
    """)
connection.commit()


# ---------------- USERS TABLE ----------------

cursor.execute("""
CREATE TABLE IF NOT EXISTS users(
    Username TEXT PRIMARY KEY,
    Password TEXT,
    Empid TEXT,
    Role TEXT
)
""")

cursor.execute("SELECT COUNT(*) FROM users WHERE Username = 'admin'")
if cursor.fetchone()[0] == 0:
    cursor.execute("""
    INSERT INTO users (Username, Password, Empid, Role)
    VALUES ('admin', '1234', 'A001', 'Admin')
    """)

cursor.execute("SELECT COUNT(*) FROM users")
if cursor.fetchone()[0] == 1:          # only the admin exists -> fresh database
    cursor.execute("""
    INSERT INTO users (Username, Password, Empid, Role)
    VALUES ('tl1', '1234', 'TL001', 'Team Leader')
    """)
    cursor.execute("""
    INSERT INTO users (Username, Password, Empid, Role)
    VALUES ('emp1', '1234', 'EMP001', 'Employee')
    """)
connection.commit()


# ---------------- LEAVE REQUEST TABLE ----------------

cursor.execute("""
CREATE TABLE IF NOT EXISTS leave_rqst(
    Req_id INTEGER PRIMARY KEY AUTOINCREMENT,
    Emp_id TEXT,
    Leave_type TEXT,
    Start_date TEXT,
    End_date TEXT,
    Leave_days INTEGER,
    Reason TEXT,
    t_lead_status TEXT DEFAULT 'Pending',
    t_lead_comment TEXT DEFAULT '',
    admin_status TEXT DEFAULT 'Pending',
    admin_comment TEXT DEFAULT ''
)
""")

cursor.execute("SELECT COUNT(*) FROM leave_rqst")
if cursor.fetchone()[0] == 0:
    cursor.execute("""
    INSERT INTO leave_rqst
    (Emp_id, Leave_type, Start_date, End_date, Leave_days, Reason)
    VALUES ('EMP001', 'Annual Leave', '2026-12-20', '2026-12-22', 3, 'Family trip')
    """)
connection.commit()


# ---------------- HELPERS ----------------

def valid_dates(start, end, days):
    try:
        s = datetime.strptime(start, "%Y-%m-%d")
        e = datetime.strptime(end, "%Y-%m-%d")
    except ValueError:
        print("Invalid date! Use YYYY-MM-DD format.")
        return False

    if e < s:
        print("End date cannot be before start date!")
        return False

    if days <= 0:
        print("Leave days must be greater than zero!")
        return False

    return True


def employee_exists(empid):
    cursor.execute("SELECT 1 FROM Employee WHERE Empid = ? COLLATE NOCASE", (empid,))
    return cursor.fetchone() is not None


def get_team_leaders():
    cursor.execute("""
    SELECT Employee.Empid, Employee.Name
    FROM Employee
    JOIN users ON users.Empid = Employee.Empid
    WHERE users.Role = 'Team Leader'
    """)
    return cursor.fetchall()


def show_request(row_labels, row):
    print()
    for label, value in zip(row_labels, row):
        print(f"{label}: {value}")


# ---------------- LOGIN ----------------

def login():
    print("\n----- LOGIN -----")
    username = input("Username: ").strip()
    password = input("Password: ").strip()

    cursor.execute("""
    SELECT Empid, Role FROM users
    WHERE Username = ? AND Password = ?
    """, (username, password))

    result = cursor.fetchone()

    if result:
        print("\nLogin successful!")
    else:
        print("\nInvalid username or password!")

    return result


# ---------------- ADMIN FUNCTIONS ----------------

def add_employee():
    print("\n----- ADD EMPLOYEE -----")

    empid = input("Employee ID: ").strip()
    name = input("Name: ").strip()
    designation = input("Designation: ").strip()
    shift = input("Shift: ").strip()
    passport = input("Passport Number: ").strip()
    workpermit = input("Work Permit Number: ").strip()

    print("\n1. Employee")
    print("2. Team Leader")
    choice = input("Select Role: ").strip()

    if choice == "1":
        role = "Employee"
    elif choice == "2":
        role = "Team Leader"
    else:
        print("Invalid role!")
        return

    teamlead = ""

    if role == "Employee":
        leaders = get_team_leaders()

        if not leaders:
            print("No Team Leaders exist yet! Add a Team Leader first.")
            return

        print("\nAvailable Team Leaders:")
        for leader in leaders:
            print(f"  {leader[0]} - {leader[1]}")

        entered = input("\nTeam Leader ID: ").strip()
        match = [l[0] for l in leaders if l[0].lower() == entered.lower()]

        if not match:
            print("That ID is not a Team Leader!")
            return

        teamlead = match[0]

    username = input("Username: ").strip()
    password = input("Password: ").strip()

    if not all([empid, name, designation, shift,
                passport, workpermit, username, password]):
        print("Please fill in all required details!")
        return

    if employee_exists(empid) or empid.lower() == "a001":
        print("Employee ID already exists!")
        return

    cursor.execute("SELECT 1 FROM users WHERE Username = ?", (username,))
    if cursor.fetchone():
        print("Username already exists!")
        return

    try:
        cursor.execute("""
        INSERT INTO Employee
        (Empid, Name, Designation, shift, passport_no, Workpermit_No, Team_lead_id)
        VALUES (?, ?, ?, ?, ?, ?, ?)
        """, (empid, name, designation, shift, passport, workpermit, teamlead))

        cursor.execute("""
        INSERT INTO users (Username, Password, Empid, Role)
        VALUES (?, ?, ?, ?)
        """, (username, password, empid, role))

        connection.commit()
        print(f"\n{role} added successfully!")

    except sqlite3.Error as error:
        connection.rollback()
        print("Database error:", error)


def view_employees():
    cursor.execute("""
    SELECT Empid, Name, Designation, shift,
           passport_no, Workpermit_No, Team_lead_id
    FROM Employee
    """)
    records = cursor.fetchall()

    print("\n----- EMPLOYEE DETAILS -----")

    if not records:
        print("No employees found!")
        return

    labels = ["Employee ID", "Name", "Designation", "Shift",
              "Passport Number", "Work Permit", "Team Leader ID"]

    for row in records:
        show_request(labels, row)


def admin_approval():
    cursor.execute("""
    SELECT leave_rqst.Req_id, Employee.Name, leave_rqst.Emp_id,
           leave_rqst.Leave_type, leave_rqst.Start_date,
           leave_rqst.End_date, leave_rqst.Leave_days
    FROM leave_rqst
    JOIN Employee ON leave_rqst.Emp_id = Employee.Empid
    WHERE leave_rqst.t_lead_status = 'Approved'
    AND leave_rqst.admin_status = 'Pending'
    """)
    records = cursor.fetchall()

    print("\n----- PENDING ADMIN APPROVALS -----")

    if not records:
        print("No pending approvals!")
        return

    labels = ["Request ID", "Employee Name", "Employee ID",
              "Leave Type", "Start Date", "End Date", "Leave Days"]

    for row in records:
        show_request(labels, row)

    reqid = input("\nEnter Request ID: ").strip()

    cursor.execute("""
    SELECT 1 FROM leave_rqst
    WHERE Req_id = ? AND t_lead_status = 'Approved' AND admin_status = 'Pending'
    """, (reqid,))

    if not cursor.fetchone():
        print("Invalid request!")
        return

    print("\n1. Approve")
    print("2. Reject")
    choice = input("Enter choice: ").strip()

    if choice == "1":
        status = "Approved"
    elif choice == "2":
        status = "Rejected"
    else:
        print("Invalid choice!")
        return

    comment = input("Admin Comment: ").strip()

    cursor.execute("""
    UPDATE leave_rqst
    SET admin_status = ?, admin_comment = ?
    WHERE Req_id = ? AND t_lead_status = 'Approved' AND admin_status = 'Pending'
    """, (status, comment, reqid))

    connection.commit()
    print("Final decision saved!")


# ---------------- EMPLOYEE FUNCTIONS ----------------

def apply_leave(empid):
    print("\n----- APPLY FOR LEAVE -----")

    leave_type = input("Leave Type: ").strip()
    start = input("Start Date (YYYY-MM-DD): ").strip()
    end = input("End Date (YYYY-MM-DD): ").strip()

    try:
        days = int(input("Number of Leave Days: "))
    except ValueError:
        print("Please enter a valid number of days!")
        return

    reason = input("Reason: ").strip()

    if not leave_type or not reason:
        print("Leave type and reason are required!")
        return

    if not valid_dates(start, end, days):
        return

    cursor.execute("""
    INSERT INTO leave_rqst
    (Emp_id, Leave_type, Start_date, End_date, Leave_days, Reason)
    VALUES (?, ?, ?, ?, ?, ?)
    """, (empid, leave_type, start, end, days, reason))

    connection.commit()
    print("\nLeave application submitted successfully!")


def view_leave(empid):
    cursor.execute("""
    SELECT Req_id, Leave_type, Start_date, End_date, Leave_days, Reason,
           t_lead_status, t_lead_comment, admin_status, admin_comment
    FROM leave_rqst
    WHERE Emp_id = ?
    ORDER BY Req_id
    """, (empid,))
    records = cursor.fetchall()

    print("\n----- MY LEAVE APPLICATIONS -----")

    if not records:
        print("No leave applications found!")
        return

    labels = ["Request ID", "Leave Type", "Start Date", "End Date",
              "Leave Days", "Reason", "Team Leader Status",
              "Team Leader Comment", "Admin Status", "Admin Comment"]

    for row in records:
        show_request(labels, row)


def update_leave(empid):
    print("\n----- UPDATE LEAVE -----")

    reqid = input("Enter Request ID: ").strip()

    cursor.execute("""
    SELECT 1 FROM leave_rqst
    WHERE Req_id = ? AND Emp_id = ? AND t_lead_status = 'Pending'
    """, (reqid, empid))

    if not cursor.fetchone():
        print("Request not found or already processed!")
        return

    leave_type = input("New Leave Type: ").strip()
    start = input("New Start Date (YYYY-MM-DD): ").strip()
    end = input("New End Date (YYYY-MM-DD): ").strip()

    try:
        days = int(input("New Leave Days: "))
    except ValueError:
        print("Enter a valid number of days!")
        return

    reason = input("New Reason: ").strip()

    if not leave_type or not reason:
        print("Leave type and reason are required!")
        return

    if not valid_dates(start, end, days):
        return

    cursor.execute("""
    UPDATE leave_rqst
    SET Leave_type = ?, Start_date = ?, End_date = ?,
        Leave_days = ?, Reason = ?
    WHERE Req_id = ? AND Emp_id = ? AND t_lead_status = 'Pending'
    """, (leave_type, start, end, days, reason, reqid, empid))

    connection.commit()
    print("Leave application updated successfully!")


def delete_leave(empid):
    print("\n----- DELETE LEAVE -----")

    reqid = input("Enter Request ID: ").strip()

    cursor.execute("""
    DELETE FROM leave_rqst
    WHERE Req_id = ? AND Emp_id = ? AND t_lead_status = 'Pending'
    """, (reqid, empid))

    connection.commit()

    if cursor.rowcount > 0:
        print("Leave application deleted successfully!")
    else:
        print("Request not found or already processed!")


# ---------------- TEAM LEADER FUNCTION ----------------

def team_approval(empid):
    cursor.execute("""
    SELECT leave_rqst.Req_id, Employee.Name, leave_rqst.Leave_type,
           leave_rqst.Start_date, leave_rqst.End_date,
           leave_rqst.Leave_days, leave_rqst.Reason
    FROM leave_rqst
    JOIN Employee ON leave_rqst.Emp_id = Employee.Empid
    WHERE Employee.Team_lead_id = ? AND leave_rqst.t_lead_status = 'Pending'
    """, (empid,))
    records = cursor.fetchall()

    print("\n----- TEAM LEAVE REQUESTS -----")

    if not records:
        print("No pending requests!")
        return

    labels = ["Request ID", "Employee Name", "Leave Type",
              "Start Date", "End Date", "Leave Days", "Reason"]

    for row in records:
        show_request(labels, row)

    reqid = input("\nEnter Request ID to process: ").strip()

    cursor.execute("""
    SELECT 1 FROM leave_rqst
    JOIN Employee ON leave_rqst.Emp_id = Employee.Empid
    WHERE leave_rqst.Req_id = ? AND Employee.Team_lead_id = ?
    AND leave_rqst.t_lead_status = 'Pending'
    """, (reqid, empid))

    if not cursor.fetchone():
        print("Invalid request!")
        return

    print("\n1. Approve")
    print("2. Reject")
    choice = input("Enter choice: ").strip()

    if choice == "1":
        status = "Approved"
    elif choice == "2":
        status = "Rejected"
    else:
        print("Invalid choice!")
        return

    comment = input("Enter Comment: ").strip()

    cursor.execute("""
    UPDATE leave_rqst
    SET t_lead_status = ?, t_lead_comment = ?
    WHERE Req_id = ? AND t_lead_status = 'Pending'
    """, (status, comment, reqid))

    connection.commit()
    print("Team Leader decision saved!")

def admin_menu():
    while True:
        print("\n------ ADMIN MENU ------")
        print("1. Add Employee")
        print("2. View Employees")
        print("3. Admin Leave Approval")
        print("4. Logout")

        choice = input("Enter choice: ").strip()

        if choice == "1":
            add_employee()
        elif choice == "2":
            view_employees()
        elif choice == "3":
            admin_approval()
        elif choice == "4":
            print("Admin logged out!")
            break
        else:
            print("Invalid choice!")


def employee_menu(empid):
    while True:
        print("\n-------EMPLOYEE MENU-------")
        print("1. Apply for Leave")
        print("2. View Leave Status")
        print("3. Update Leave")
        print("4. Delete Leave")
        print("5. Logout")

        choice = input("Enter choice: ").strip()

        if choice == "1":
            apply_leave(empid)
        elif choice == "2":
            view_leave(empid)
        elif choice == "3":
            update_leave(empid)
        elif choice == "4":
            delete_leave(empid)
        elif choice == "5":
            print("Employee logged out!")
            break
        else:
            print("Invalid choice!")


def team_leader_menu(empid):
    while True:
        print("\n===== TEAM LEADER MENU =====")
        print("1. View and Approve Requests")
        print("2. Logout")

        choice = input("Enter choice: ").strip()

        if choice == "1":
            team_approval(empid)
        elif choice == "2":
            print("Team Leader logged out!")
            break
        else:
            print("Invalid choice!")


# MAIN PROGRAM 

def main():
    print("\nLeave Management System  is Ready!")

    while True:
        print("\nLEAVE MANAGEMENT SYSTEM")
        print("1. Login")
        print("2. Exit")

        choice = input("Enter choice: ").strip()

        if choice == "1":
            result = login()

            if result:
                empid, role = result

                if role == "Admin":
                    admin_menu()
                elif role == "Employee":
                    employee_menu(empid)
                elif role == "Team Leader":
                    team_leader_menu(empid)
                else:
                    print("Invalid user role!")

        elif choice == "2":
            print("Thank you for using Leave Management System!")
            break

        else:
            print("Invalid choice!")


try:
    main()
finally:
    connection.close()