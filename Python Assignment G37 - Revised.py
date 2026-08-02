from datetime import datetime
from pathlib import Path


BASE_DIR = Path(__file__).resolve().parent
USER_FILE = BASE_DIR / "users.txt"
CUSTOMER_FILE = BASE_DIR / "customer_details.txt"
USER_DETAILS_FILE = BASE_DIR / "user_details.txt"
SERVICE_FILE = BASE_DIR / "service.txt"
FEEDBACK_FILE = BASE_DIR / "feedback.txt"
COMPLETED_FILE = BASE_DIR / "completed_service.txt"

SERVICE_CATALOG = {
    1: {"description": "Remove Virus, Malware or Spyware", "urgent_price": "80", "normal_price": "50"},
    2: {"description": "Troubleshoot and Fix Computer Running Slow", "urgent_price": "90", "normal_price": "60"},
    3: {"description": "Laptop Screen Replacement", "urgent_price": "430", "normal_price": "380"},
    4: {"description": "Laptop Battery Replacement", "urgent_price": "210", "normal_price": "180"},
    5: {"description": "Operating System Format and Installation", "urgent_price": "150", "normal_price": "100"},
    6: {"description": "Data Backup and Recovery", "urgent_price": "130", "normal_price": "80"},
}

def load_users():
    users = {}
    try:
        with open(USER_FILE, "r") as file:
            for line in file:
                if len(line.strip().split(",")) == 3:
                    username, password, role = line.strip().split(",")
                    users[username] = {"password": password, "role": role}
                else:
                    print(f"Skipping invalid line in file: {line}")
    except FileNotFoundError:
        print("User file not found! Creating a new one with a default admin user...")
        users = {"admin": {"password": "admin123", "role": "admin"}}
        save_users(users)
    return users

def save_users(users):
    with open(USER_FILE, "w") as file:
        for username, data in users.items():
            file.write(f"{username},{data['password']},{data['role']}\n")

def login():
    max_attempts = 3

    while True:
        users = load_users()
        attempts = 0

        while attempts < max_attempts:
            print("\n\033[1m****** LOGIN PAGE ******\033[0m")
            print(f"\033[1m   *** ATTEMPT {attempts + 1} ***\033[0m")
            username = input("Enter Username :").strip().lower()
            password = input("Enter Password :").strip()

            if username in users and users[username]["password"] == password:
                role = users[username]["role"]
                print(f"\nLogin successful! Welcome, {username} ({role}).")
                redirect_to_menu(role, username, users)
                break

            attempts += 1
            remaining_attempts = max_attempts - attempts
            print(f"Incorrect Username or Password. Attempts left: {remaining_attempts}")

        if attempts == max_attempts:
            print("\nToo many failed attempts. Access denied.")
            return


def change_password(username, users):
    if username not in users:
        print("User not found.")
        return

    old_password = input("Enter your old password: ")
    if users[username]["password"] != old_password:
        print("Incorrect old password. Password change failed.")
        return

    new_password = input("Enter your new password (min 8 characters): ").strip()
    confirm_password = input("Confirm your new password: ").strip()
    if len(new_password) < 8:
        print("Password must be at least 8 characters.")
        return
    if new_password != confirm_password:
        print("New password and confirmation do not match. Password change failed.")
        return

    users[username]["password"] = new_password
    save_users(users)
    print("Password updated successfully.")

def change_username(username, users):
    print("\nChange Username")
    new_username = input("Enter new username: ").strip().lower()

    if not new_username or "," in new_username:
        print("Username cannot be empty or contain commas.")
        return username

    if new_username in users:
        print("Username already exists!")
        return username

    users[new_username] = users.pop(username)
    save_users(users)
    print(f"Username changed successfully! Your new username is '{new_username}'")
    return new_username

def validate_phone(phone_number):
    return phone_number.isdigit() and len(phone_number) == 10


def validate_email(email):
    local, separator, domain = email.partition("@")
    return bool(local and separator and "." in domain and not domain.startswith("."))

def redirect_to_menu(role, username, users):
    if role == "admin":
        admin_menu(username, users)
    elif role == "technician":
        technician_menu(username, users)
    elif role == "reception":
        reception_menu(username, users)
    elif role == "customer":
        customer_menu(username, users)
    else:
        print("Unknown role. Please contact support.")

def admin_menu(username, users):
    while True:
        print("\n\033[1m*** Admin Menu ***\033[0m")
        print("1. View Reports")
        print("2. Manage Users")
        print("3. Change Username")
        print("4. Change Password")
        print("5. Update Own Profile")
        print("6. Logout")
        choice = input("Enter your choice: ").strip()

        if choice == "1":
            view_reports()

        elif choice == "2":
            manage_users(users)

        elif choice == "3":
            username = change_username(username, users)

        elif choice == "4":
            change_password(username, users)

        elif choice == "5":
            role = "admin"
            update_profile(username, role)

        elif choice == "6":
            print("Logging out...\n")
            return

        else:
            print("Invalid choice. Try again.")

def view_reports():
    print("\nViewing Reports...")
    try:
        with open(COMPLETED_FILE, 'r') as file:
            reports = file.readlines()

            for report in reports:
                print(report.strip())

            report_month = input("Please Enter Month (MM) To See Income: ").strip()

            total_income = 0

            for report in reports:
                detail_parts = report.strip().split("/")

                try:
                    name, detail, urgency, price, ser_num, job_status, collection_date, payment_status, service_description = detail_parts
                except ValueError:
                    print("Skipping a malformed line in the report.")
                    continue

                parts = collection_date.strip().split(".")
                if len(parts) == 3:
                    day, month, year = parts

                    if report_month == month:
                        try:
                            total_income += float(price)
                        except ValueError:
                            print(f"Invalid price found in report: {price}. Skipping this entry.")

            print(f"\nTotal income for month {report_month}: {total_income:.2f}")
    except FileNotFoundError:
        print("Error: The file 'completed_service.txt' was not found.")
    except Exception as e:
        print(f"An unexpected error occurred: {e}")

def manage_users(users):
    while True:
        print("\n\033[1mManage Users\033[0m")
        print("1. Add User")
        print("2. Remove User")
        print("3. List Users")
        print("4. Back")
        choice = input("Enter your choice: ").strip()

        if choice == "1":
            add_user(users)
        elif choice == "2":
            delete_user(users)
        elif choice == "3":
            list_users(users)
        elif choice == "4":
            print("Logging out...")
            break
        else:
            print("Invalid choice. Try again.")

def add_user(users):
    print("\n\033[1mADD NEW USER\033[0m")
    username = input("Enter new username :").strip().lower()
    if not username or "," in username or username in users:
        print("Username already exists! Please choose a different username.")
        return

    password = input("Enter password (min 8 characters) :").strip()
    while len(password) < 8:
        print("Password must be at least 8 characters.")
        password = input("Enter password (min 8 characters) :").strip()

    role = input("Enter role (technician/reception) :").strip().lower()
    if role not in ["technician", "reception",]:
        print("Invalid role.")
        return

    name = input("Enter Name :").strip()

    email = input("Enter Email :").strip()
    while not validate_email(email):
        print("Invalid email. Please enter a valid email address.")
        email = input("Enter Email :").strip()

    while True:
        phone_number = input("Enter Phone Number :").strip()
        if validate_phone(phone_number):
            break
        else:
            print("Please Try Again")

    with open(USER_DETAILS_FILE,"a") as f:
        f.write(f"{name},{email},{phone_number}\n")

    users[username] = {"password": password, "role": role}
    save_users(users)
    print(f"User '{username}' successfully added.")

def delete_user(users):
    print("\n\033[1mDELETE USER\033[0m")
    username = input("Enter username to delete: ").strip()
    if username not in users:
        print("User not found.")
        return

    if username == "admin":
        print("The admin account cannot be deleted.")
        return

    confirm = input(f"Are you sure you want to delete '{username}'? (yes/no): ").strip().lower()
    if confirm == "yes":
        del users[username]
        save_users(users)
        print(f"User '{username}' successfully deleted.")
    else:
        print("Operation canceled.")

def list_users(users):
    print("\n\033[1mLIST OF USERS\033[0m")
    for username, data in users.items():
        print(f"Username: {username}, Role: {data['role']}")
        
def technician_menu(username, users):
    while True:
        print("\n\033[1m*** Technician Menu ***\033[0m")
        print("1. View Assigned Repairs")
        print("2. Update Repair Status")
        print("3. Change Password")
        print("4. Change Username")
        print("5. Update Own Profile")
        print("6. Logout")
        choice = input("Enter your choice: ").strip()

        if choice == "1":
            view_assigned_service()

        elif choice == "2":
            update_repair_status()

        elif choice == "3":
            change_password(username, users)

        elif choice == "4":
            username = change_username(username, users)
            save_users(users)

        elif choice == "5":
            role = "technician"
            update_profile(username, role)

        elif choice == "6":
            print("Logging out...\n")
            return

        else:
            print("Invalid choice. Try again.")

def view_assigned_service():
    print("\n\033[1mASSIGNED SERVICES\033[0m")
    services = load_services()
    found = False

    for service in services:
        if len(service) == 9 and service[5] == "In Progress":  # Check job status
            print(
                f"Customer Name: {service[0]}, Service: {service[1]}, Urgency: {service[2]}, Service Number: {service[4]}")
            found = True

    if not found:
        print("No services with 'In Progress' status found.")

def update_repair_status():
    services = load_services()
    service_number = input("Enter Service Number to update: ").strip()
    service_found = False

    for i, service in enumerate(services):
        if len(service) == 9 and service[4] == service_number:
            service_found = True
            print(f"\n\033[1mService Details\033[0m\nName :{service[0]}\nService:{service[1]}\nUrgency :{service[2]}\nService Number :{service[4]}")
            while True:
                collection_date = input("Enter collection date (DD.MM.YYYY): ").strip()

                if is_valid_date(collection_date):
                    break
                print("Invalid date format. Please use DD.MM.YYYY.")

            while True:
                description = input("Enter Completion Description: ").strip()
                if description:
                    break
                print("Description cannot be empty. Please try again.")

            service[5] = "Completed"
            service[6] = collection_date
            service[8] = description
            services[i] = service

            if service[7] != "Unpaid":
                with open(COMPLETED_FILE, "a") as file:
                    file.write(
                        f"{service[0]}/{service[1]}/{service[2]}/{service[3]}/{service[4]}/{service[5]}/{service[6]}/{service[7]}/{service[8]}\n")
            else:
                continue

            print("Service status updated successfully.")
            break

    if not service_found:
        print("Service number not found.")

    save_services(services)

def is_valid_date(collection_date):
    try:
        parsed_date = datetime.strptime(collection_date, "%d.%m.%Y")
        return 1900 <= parsed_date.year <= 2100
    except ValueError:
        return False

def load_services():
    try:
        with open(SERVICE_FILE, "r") as file:
            services = [line.strip().split("/") for line in file.readlines() if line.strip()]
        return services
    except FileNotFoundError:
        print("Service file not found. Starting with an empty list of services.")
        return []

def save_services(services):
    try:
        with open(SERVICE_FILE, "w") as file:
            for service in services:
                file.write("/".join(service) + "\n")
    except Exception as e:
        print(f"Error while saving services: {e}")

def reception_menu(username, users):
    while True:
        print("\n\033[1m*** Reception Menu ***\033[0m")
        print("1. Register New Customer")
        print("2. Assign Service")
        print("3. Accept Payment & Generate Receipt")
        print("4. View Feedback")
        print("5. Update Own Profile")
        print("6. Change Username")
        print("7. Change Password")
        print("8. Logout")
        choice = input("Enter your choice: ").strip()

        if choice == "1":
            register_new_customer()

        elif choice == "2":
            assign_service()

        elif choice == "3":
            payment_and_receipt()

        elif choice == "4":
            view_feedback()

        elif choice == "5":
            role = "reception"
            update_profile(username, role)

        elif choice == "6":
            username = change_username(username, users)

        elif choice == "7":
            change_password(username, users)

        elif choice == "8":
            print("Logging out...\n")
            return
        else:
            print("Invalid choice. Try again.")

def register_new_customer():
    print("\n\033[1mREGISTER NEW CUSTOMER\033[0m")

    name = input("Enter Customer's name: ").strip()
    while not name:
        print("Name cannot be empty.")
        name = input("Enter Customer's name :").strip()

    email = input("Enter Customer's email :").strip()
    while not validate_email(email):
        print("Invalid email. Please enter a valid email address.")
        email = input("Enter Customer's email :").strip()

    phone_number = input("Enter customer's phone number :").strip()
    while not validate_phone(phone_number):
        print("Invalid phone number. It must contain exactly 10 numeric digits.")
        phone_number = input("Enter customer's phone number :").strip()

    users = load_users()
    username = input("Enter Customer's Username :").strip().lower()
    while not username or "," in username or username in users:
        print("Username is invalid or already exists. Please choose another username.")
        username = input("Enter Customer's Username :").strip().lower()

    password = input("Enter Customer's Password (min 8 characters) :").strip()
    while len(password) < 8 or "," in password:
        print("Password must be at least 8 characters and cannot contain commas.")
        password = input("Enter Customer's Password (min 8 characters) :").strip()

    try:
        users[username] = {"password": password, "role": "customer"}
        save_users(users)
        with open(CUSTOMER_FILE, "a") as file:
            file.write(f"{name},{email},{phone_number}\n")
        print("Customer registered successfully.")
        return
    except Exception as e:
        print(f"=An error occurred while saving customer data: {e}")

def assign_service():
    print("\n\033[1mSERVICE LIST\033[0m")
    print("1. Remove Virus, Malware or Spyware")
    print("2. Troubleshoot and Fix Computer Running Slow")
    print("3. Laptop Screen Replacement")
    print("4. Laptop Battery Replacement")
    print("5. Operating System Format and Installation")
    print("6. Data Backup and Recovery")
    print("7. Back")

    while True:
        try:
            service_choice = int(input("Please enter the service needed (1-7) :").strip())
            if service_choice not in range(1, 8):
                print("Invalid choice. Please enter a number between 1 and 7.")
            else:
                break
        except ValueError:
            print("Invalid input. Please enter a valid number.")

    if service_choice == 7:
        print("Returning to the menu...")
        return

    job_name = input("\nPlease Enter Customer's Name :").strip()

    try:
        with open(CUSTOMER_FILE, "r") as file:
            customer_records = [line.strip().split(",") for line in file if line.strip()]
    except FileNotFoundError:
        customer_records = []

    if job_name.lower() not in [record[0].lower() for record in customer_records if len(record) == 3]:
        print("Customer not found. Please register the customer first, then assign the service again.")
        return

    selected_service = SERVICE_CATALOG[service_choice]

    while True:
        urgency = input("Is the job urgent? (yes/no) :").strip().lower()
        if urgency in ["yes", "no"]:
            break
        print("Invalid input. Please enter 'yes' or 'no'.")

    price = selected_service["urgent_price"] if urgency == "yes" else selected_service["normal_price"]
    urgency_status = "Urgent Job" if urgency == "yes" else "Normal Job"

    current_services = load_services()
    service_numbers = [int(service[4]) for service in current_services if len(service) == 9 and service[4].isdigit()]
    next_service_number = max(service_numbers, default=0) + 1

    new_service = [
        job_name, selected_service["description"], urgency_status, price,
        str(next_service_number), "In Progress", "Unset", "Unpaid", "None"
    ]
    current_services.append(new_service)

    save_services(current_services)
    print(f"Service for {job_name} has been successfully recorded!")
    print(f"Service Number: {next_service_number}, Price: RM{price}, Urgency: {urgency_status}")

def payment_and_receipt():
    print("\n\033[1mPayment and Receipt\033[0m")

    try:
        with open(SERVICE_FILE, "r") as f:
            try:
                service_number = input("Please Enter Service Number: ")
            except ValueError:
                print("Invalid service number. Please enter a valid number.")
                return

            details = f.readlines()
            updated_details = []

            service_found = False

            for ser_detail in details:
                details_parts = ser_detail.strip().split("/")
                if len(details_parts) == 9:
                    name, detail, urgency, price, ser_num, job_status, date, payment_status, service_description = details_parts

                    if service_number == ser_num:
                        service_found = True
                        print(
                            f"Name: {name}\nService Number: {ser_num}\nService: {detail}\nUrgency: {urgency}\nPrice: {price}\nPayment Details: {payment_status}")

                        if payment_status != "Unpaid":
                            print("Service Already Paid.")
                            return

                        while True:
                            print("\n\033[1mPayment Method\033[0m\n1. TNG\n2. Credit or Debit Card\n3. Cash")
                            p_m = input("Please choose a payment method: ").strip()

                            if p_m == "1":
                                print("Payment Successfully Made with TNG")
                                print(
                                    f"\n\033[4mReceipt\033[0m\nName: {name}\nService Number: {ser_num}\nService: {detail}\nUrgency: {urgency}\nPrice: {price}\nPayment Method: TNG\nThank You! Please Come Again")

                                updated_details.append(
                                    f"{name}/{detail}/{urgency}/{price}/{ser_num}/{job_status}/{date}/Paid with TNG/{service_description}\n"
                                )
                                if job_status == "Completed":
                                    with open(COMPLETED_FILE, "a") as file:
                                        file.write(
                                            f"{name}/{detail}/{urgency}/{price}/{ser_num}/{job_status}/{date}/Paid with TNG/{service_description}\n")
                                else:
                                    break
                                break

                            elif p_m == "2":
                                print("Payment Successfully Made with Credit or Debit Card")
                                print(
                                    f"\n\033[4mReceipt\033[0m\nName: {name}\nService Number: {ser_num}\nService: {detail}\nUrgency: {urgency}\nPrice: RM{price}\nPayment Method: Credit or Debit Card\nThank You! Please Come Again")

                                updated_details.append(
                                    f"{name}/{detail}/{urgency}/{price}/{ser_num}/{job_status}/{date}/Paid with Credit or Debit Card/{service_description}\n"
                                )
                                if job_status == "Completed":
                                    with open(COMPLETED_FILE, "a") as file:
                                        file.write(
                                            f"{name}/{detail}/{urgency}/{price}/{ser_num}/{job_status}/{date}/Paid with Credit or Debit Card/{service_description}\n")
                                else:
                                    break
                                break

                            elif p_m == "3":
                                try:
                                    amount_paid = float(input("Enter Amount Paid by Cash: "))
                                except ValueError:
                                    print("Invalid input. Please enter a valid amount.")
                                    continue

                                if amount_paid == float(price):
                                    print("Payment Successfully Made with Cash")
                                    print(
                                        f"\n\033[4mReceipt\033[0m\nName: {name}\nService Number: {ser_num}\nService: {detail}\nUrgency: {urgency}\nPrice: {price}\nPayment Method: Cash\nBalance Returned: RM0.00\nThank You! Please Come Again")
                                    updated_details.append(
                                        f"{name}/{detail}/{urgency}/{price}/{ser_num}/{job_status}/{date}/Paid with Cash/{service_description}\n"
                                    )
                                    if job_status == "Completed":
                                        with open(COMPLETED_FILE,"a") as file:
                                            file.write(f"{name}/{detail}/{urgency}/{price}/{ser_num}/{job_status}/{date}/Paid with Cash/{service_description}\n")
                                    else:
                                        break
                                    break
                                elif amount_paid < float(price):
                                    print("Insufficient amount paid. Please try again.")
                                    continue
                                else:
                                    balance = amount_paid - float(price)
                                    print(f"Balance Returned: RM{balance:.2f}")
                                    print("Payment Successfully Made with Cash")
                                    print(
                                        f"\n\033[4mReceipt\033[0m\nName: {name}\nService Number: {ser_num}\nService: {detail}\nUrgency: {urgency}\nPrice: {price}\nPayment Method: Cash\nBalance Returned: RM{balance:.2f}\nThank You! Please Come Again")
                                    updated_details.append(
                                        f"{name}/{detail}/{urgency}/{price}/{ser_num}/{job_status}/{date}/Paid with Cash/{service_description}\n"
                                    )
                                    if job_status == "Completed":
                                        with open(COMPLETED_FILE,"a") as file:
                                            file.write(f"{name}/{detail}/{urgency}/{price}/{ser_num}/{job_status}/{date}/Paid with Cash/{service_description}\n")
                                    else:
                                        break
                                    break
                            else:
                                print("Invalid payment method choice. Please try again.")
                    else:
                        updated_details.append(ser_detail)
                else:
                    updated_details.append(ser_detail)

            if not service_found:
                print("Service number not found.")
                return

        with open(SERVICE_FILE, "w") as f:
            f.writelines(updated_details)

    except FileNotFoundError:
        print("Error: Services file not found. Please ensure the file exists.")

def view_feedback():
    print("\n\033[1mVIEW FEEDBACK\033[0m")

    try:
        with open(FEEDBACK_FILE, "r") as file:
            feedbacks = file.readlines()

        if not feedbacks:
            print("No feedback available yet.")
            return

        for feedback in feedbacks:
            parts = feedback.strip().split(",")
            if len(parts) >= 3:
                username, service_number, rating, *comments = parts
                comments = " ".join(comments) if comments else "No comments provided."
                print(f"Customer: {username}, Service No: {service_number}, Rating: {rating}, Comments: {comments}")
            else:
                print(f"Invalid feedback format: {feedback}")

    except FileNotFoundError:
        print("Feedback file not found! No feedback available.")

def customer_menu(username, users):
    while True:
        print("\n\033[1m*** Customer Menu ***\033[0m")
        print("1. Change Requested Service")
        print("2. View Service Description, Laptop Collection Date and Total Amount To Be Paid")
        print("3. Send Feedback for Completed Service")
        print("4. Update Own Profile")
        print("5. Change Username")
        print("6. Change Password")
        print("7. Logout")
        choice = input("Enter your choice: ").strip()

        if choice == "1":
            change_service()

        elif choice == "2":
            view_details()

        elif choice == "3":
            collect_feedback()

        elif choice == "4":
            role = "customer"
            update_profile(username,role)

        elif choice == "5":
            username = change_username(username, users)

        elif choice == "6":
            change_password(username, users)

        elif choice == "7":
            print("Logging out...\n")
            return
        else:
            print("Invalid choice. Try again.")

def change_service():
    service_num = input("Please Enter Your Service Number :")
    try:
        with open(SERVICE_FILE, "r") as f:
            lines = f.readlines()
    except FileNotFoundError:
        print("Error: Service file not found.")
        return

    updated_lines = []
    service_found = False

    for line in lines:
        parts = line.strip().split('/')
        if len(parts) != 9:
            print(f"Skipping malformed service record without deleting it: {line.strip()}")
            updated_lines.append(line)
            continue
        name, service, job, price, ser_num, job_status, date, payment_details, service_description = parts
        if service_num == ser_num and job_status == "In Progress":
            service_found = True
            print(f"\nName: {name}\nService Number: {ser_num}\nService: {service}\nPrice: RM{price}\nJob Status: {job_status}")
            print("\n\033[1mSERVICE LIST\033[0m")
            print("1. Remove Virus, Malware or Spyware")
            print("2. Troubleshoot and Fix Computer Running Slow")
            print("3. Laptop Screen Replacement")
            print("4. Laptop Battery Replacement")
            print("5. Operating System Format and Installation")
            print("6. Data Backup and Recovery")

            new_service = input("Please Enter New Service Request: ").strip()
            try:
                new_service = int(new_service)
                if new_service not in range(1, 7):
                    print("Invalid service number. Please try again.")
                    updated_lines.append(line)
                    continue
            except ValueError:
                print("Invalid input. Please enter a number between 1 and 6.")
                updated_lines.append(line)
                continue

            details = SERVICE_CATALOG[new_service]

            while True:
                job = input("Is the Job Urgent? Enter yes or no: ").strip().lower()
                if job not in ["yes", "no"]:
                    print("Invalid input. Please try again.")
                    continue
                break

            urgency = "Urgent Job" if job == "yes" else "Normal Job"
            price = details["urgent_price"] if job == "yes" else details["normal_price"]

            print(f"\nCustomer Name: {name}")
            print(f"Service Number: {service_num}")
            print(f"Service Needed: {details['description']}")
            print(f"Job: {'Urgent' if job == 'yes' else 'Not Urgent'}")
            print(f"Price: RM{price}")
            print("\033[1mService Updated\033[0m")

            updated_lines.append(f"{name}/{details['description']}/{urgency}/{price}/{service_num}/In Progress/Unset/Unpaid/None\n")
        else:
            updated_lines.append(line)

    if not service_found:
        print("Service number not found or job is not in progress.")

    with open(SERVICE_FILE, "w") as f:
        f.writelines(updated_lines)

def view_details():
    service_number = input('Enter service number: ').strip()
    if not service_number.isalnum():
        print("Invalid service number. Please try again.")
        return

    try:
        with open(SERVICE_FILE, 'r') as file:
            match_found = False
            for line in file:
                data = line.strip().split('/')
                if len(data) >= 9  and data[4] == service_number:
                    match_found = True
                    print("\n\033[1mService Details\033[0m\nService Number :", data[4])
                    print("Name :", data[0])
                    print("Service Type :", data[1])
                    print("Urgency :", data[2])
                    print("Price :", data[3])
                    print("Job Status :", data[5])
                    print("Collection Date :",data[6])
                    print("Payment Status :", data[7])
                    print("Service Description :",data[8])
                    break
            if not match_found:
                print("No Service Record Found.")
    except FileNotFoundError:
        print("Error: The file 'service.txt' does not exist.")

def validate_service_for_feedback(username, service_number):
    try:
        with open(SERVICE_FILE, "r") as file:
            for line in file:
                parts = line.strip().split("/")
                if len(parts) == 9:
                    name, service, urgency, price, ser_num, job_status, date, payment_status, description = parts
                    if name.lower() == username.lower() and ser_num == service_number:
                        if job_status == "Completed" and payment_status.startswith("Paid"):
                            return True
                        elif job_status != "Completed":
                            print("The service has not been completed yet.")
                            return False
                        elif not payment_status.startswith("Paid"):
                            print("The payment has not been settled for this service.")
                            return False
            print("No service found matching the provided service number.")
    except FileNotFoundError:
        print("Service file not found! Please ensure it's correctly set up.")
        return False

    return False

def collect_feedback():
    print("\n\033[1mFEEDBACK PORTAL\033[0m")
    service_number = input("Enter the Service Number you wish to provide feedback for: ").strip()
    username = input("Enter Customer Name :").strip()

    if not validate_service_for_feedback(username, service_number):
        return

    try:
        with open(FEEDBACK_FILE, "r") as file:
            for line in file:
                parts = line.strip().split(",", 3)
                if len(parts) >= 2 and parts[0].lower() == username.lower() and parts[1] == service_number:
                    print("Feedback has already been submitted for this service.")
                    return
    except FileNotFoundError:
        pass

    comments = input("Please Enter Your Feedback :").strip()
    rating = ""
    while rating not in ["1", "2", "3", "4", "5"]:
        rating = input("Please provide a rating (1-5): ").strip()
        if rating not in ["1", "2", "3", "4", "5"]:
            print("Invalid input. Please enter a number between 1 and 5.")

    try:
        with open(FEEDBACK_FILE, "a") as file:
            file.write(f"{username},{service_number},{rating},{comments}\n")
        print("Thank you for your feedback!")
    except OSError as error:
        print(f"An error occurred while saving feedback: {error}")

def update_profile(username, role):
    try:
        role_files = {
            "customer": CUSTOMER_FILE,
            "technician": USER_DETAILS_FILE,
            "reception": USER_DETAILS_FILE,
            "admin": USER_DETAILS_FILE,
        }

        if role not in role_files:
            print("Invalid role specified.")
            return

        old_username = input("Enter Old Username: ").strip()
        if old_username != username:
            print("Wrong Username, Please try again.")
            return

        print("\n1. Name\n2. Email\n3. Phone Number")
        choice = input("Please enter your choice: ").strip()

        field_options = {"1": "Name", "2": "Email", "3": "Phone Number"}

        if choice not in field_options:
            print("Invalid selection. Please try again.")
            return

        field_to_update = field_options[choice]
        old_value = input(f"Enter Old {field_to_update}: ").strip()
        new_value = input(f"Enter New {field_to_update}: ").strip()

        if field_to_update == "Phone Number":
            if not validate_phone(new_value):
                print("Invalid phone number. Please enter exactly 10 digits.")
                return
        elif field_to_update == "Email" and not validate_email(new_value):
                print("Invalid email address.")
                return

        file_name = role_files[role]
        try:
            with open(file_name, "r") as f:
                data = [line.strip().split(",") for line in f.readlines()]
        except FileNotFoundError:
            print(f"The file '{file_name}' does not exist.")
            return

        updated = False

        for record in data:
            if len(record) != 3:
                print(f"Skipping record: {record}")
                continue

            name, email, phone_number = record

            if (
                    (field_to_update == "Name" and old_value == name) or
                    (field_to_update == "Email" and old_value == email) or
                    (field_to_update == "Phone Number" and old_value == phone_number)
            ):
                if field_to_update == "Name":
                    record[0] = new_value
                elif field_to_update == "Email":
                    record[1] = new_value
                elif field_to_update == "Phone Number":
                    record[2] = new_value
                updated = True
                break

        if not updated:
            print(f"Old {field_to_update} not found.")
            return

        with open(file_name, "w") as f:
            for record in data:
                f.write(",".join(record) + "\n")

        print(f"{field_to_update} updated successfully!")

    except Exception as e:
        print(f"An unexpected error occurred: {str(e)}")

def main():
    login()


if __name__ == "__main__":
    main()
