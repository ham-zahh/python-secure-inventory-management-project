import hashlib
import hmac
import os
import sqlite3
from datetime import datetime

#Hash function
def hash_password(password, salt=None):
    """Return a salted PBKDF2 hash; no plain-text password is stored."""
    salt = salt or os.urandom(16)
    digest = hashlib.pbkdf2_hmac("sha256", password.encode(), salt, 200_000)
    return digest.hex(), salt.hex()

#Login Validation and Lockout
def validate_login(db):
    print("Too many failed login attempts. Please try again later.")
    return None

    

#Sign up function
def sign_up(db):
    username = input("Enter a username: ").strip()
    password = input("Enter a password: ")
    company = input("Enter your company name: ").strip()
    if not username or not password or not company:
        print("All fields are required.")
        return False

    password_hash, salt = hash_password(password)
    try:
        db.execute(
            "INSERT INTO users (username, password_hash, salt, company) VALUES (?, ?, ?, ?)",
            (username, password_hash, salt, company),
        )
        db.commit()
    except sqlite3.IntegrityError:
        print("That username is already taken.")
        return False

    print("Account created successfully!")
    return True

#Login
def login(db):
    """Log in, sign up, or exit. Returns the username after successful login."""
    login_attempts = 0
    while True:
        username = input("Username: ").strip()
        password = input("Password: ")
        account = db.execute(
            "SELECT username, password_hash, salt, company FROM users WHERE username = ?",
            (username,),
        ).fetchone()
        if account:
            username, stored_hash, salt, company = account
            entered_hash, _ = hash_password(password, bytes.fromhex(salt))
            if hmac.compare_digest(entered_hash, stored_hash):
                print(f"Welcome to Wildberries Farms {username} from {company}!")
                db.execute(
                            "UPDATE users SET lastAccessed = CURRENT_TIMESTAMP WHERE username = ?",
                            (username,)
                        )
                db.commit()
                return username

        login_attempts += 1
        if login_attempts >= 3:
            return validate_login(db)
        choice = input(
            "Incorrect username or password. "
            "(1) Sign up, (2) Exit: "
        ).strip()
        if choice == "1":
            sign_up(db)
        elif choice == "2":
            print("Goodbye!")
            return None
        else:
            print("Please enter 1 or 2.")

#Get user input for menu choice after run_shop is called.
def get_menu_choice():
    while True:
        choice = input("Hello! (1) Check stock, (2) Buy apples, (3) View Past orders, or (4) Exit: ").strip()
        if choice in {"1", "2", "3", "4"}:
            return int(choice)
        print("Please enter 1, 2, 3, or 4.")

#Input validation for menu prompts.
def get_positive_number(prompt):
    """Keep asking until the customer enters a whole number greater than zero."""
    while True:
        try:
            number = int(input(prompt).strip())
            if number > 0:
                return number
            print("Please enter a number greater than 0.")
        except ValueError:
            print("Please enter a whole number.")

#Resupply logging called inside resupply function.
def log_resupply(db):
    db.execute(
        "INSERT INTO orders (username, quantity, created_at) VALUES (?, ?, CURRENT_TIMESTAMP)",
        ("System Resupply", 40),
    )  

#Resupply function automaticcally upon low stock or large orders.
def resupply(db):
    # Implementation for resupplying stock
    print("Resupplying stock...")
    db.execute(
        "UPDATE inventory SET stock = stock + 40"
    )
    log_resupply(db)
    db.commit()

#Order logging function called within process_order
def log_order(db, username, quantity):
    """Store a completed order in the temporary orders table."""
    db.execute(
        "INSERT INTO orders (username, quantity, created_at) VALUES (?, ?, ?)",
        (username, quantity, datetime.now()),
    )

#Print past orders function
def print_orders(db):
    """Print all orders in the temporary orders table."""
    orders = db.execute(
        "SELECT o.id, u.username, o.quantity, o.created_at "
        "FROM orders o JOIN users u ON o.username = u.username "
        "ORDER BY o.created_at"
    ).fetchall()
    if not orders:
        print("No orders have been placed yet.")
        return
    print("\nOrder History:")
    for order_id, username, quantity, created_at in orders:
        print(f"Order ID: {order_id}, User: {username}, Quantity: {quantity}, Time: {created_at}")
    print()

#Run_shop function called after login to provide menu access to inventory.
def run_shop(db, username):
    while True:
        service = get_menu_choice()
        if service == 1:
            stock = db.execute("SELECT stock FROM inventory WHERE sku = 1").fetchone()[0]
            print(f"We have {stock} apples.")
        elif service == 2:
            process_order(db, username, get_positive_number("How many apples would you like to buy? "))
        elif service == 3:
            print_orders(db)
        else:
            print("Thanks for visiting!")
            return

#Order function called when user selects buy stock.
def process_order(db, username, quantity):
    """Process an order by checking stock, logging the order, and updating inventory."""
    stock = db.execute("SELECT stock FROM inventory WHERE sku = 1").fetchone()[0]
    #Resupply check
    if quantity > stock:
        print("Not enough apples in stock; requesting a delivery.")
        resupply(db)
        stock = db.execute("SELECT stock FROM inventory WHERE sku = 1").fetchone()[0]
        if quantity > stock:
            print("Still not enough apples after resupply. Please try again later.")
            return False
    #Order Logging and end of sale
    try:
        log_order(db, username, quantity)
        db.execute(
            "UPDATE inventory SET stock = stock - ? WHERE sku = 1",
            (quantity,)
        )
        db.commit()
        print(f"Order complete. We have {stock - quantity} apples left.")
        return True
    except sqlite3.Error:
        db.rollback()
        print("The order could not be saved, so no apples were removed.")
        return False

# DB and Table creation
def create_database():
    db = sqlite3.connect(":memory:")
    db.execute("PRAGMA foreign_keys = ON")
    db.executescript(
        """CREATE TABLE IF NOT EXISTS users (username TEXT PRIMARY KEY, password_hash TEXT NOT NULL, salt TEXT NOT NULL, company TEXT NOT NULL, lastAccessed TIMESTAMP DEFAULT CURRENT_TIMESTAMP);
        CREATE TABLE IF NOT EXISTS orders (id INTEGER PRIMARY KEY, username TEXT NOT NULL, quantity INTEGER NOT NULL, created_at TIMESTAMP DEFAULT CURRENT_TIMESTAMP, FOREIGN KEY (username) REFERENCES users(username));
        CREATE TABLE IF NOT EXISTS inventory (sku INTEGER PRIMARY KEY, name TEXT NOT NULL, price REAL NOT NULL, stock INTEGER NOT NULL);
        """
    )
    db.execute(
        "INSERT INTO users (username, password_hash, salt, company) VALUES (?, ?, ?, ?)",
        ("System Resupply", "system", "system", "Wildberries Farms"),
    )
    db.execute(
        "INSERT INTO inventory (sku, name, price, stock) VALUES (1, 'apples', 0.25, 50)"
    )
    return db

#Main function
def main():
    db = create_database()
    try:
        username = login(db)
        if username is not None:
            run_shop(db, username)
    except (EOFError, KeyboardInterrupt):
        print("Goodbye!")
    finally:
        db.close()

#App Access Point
if __name__ == "__main__":
    main()
