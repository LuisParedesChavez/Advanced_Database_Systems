import sqlite3

# Define database path
db_path = "tourist_boat.db"

# Connect to SQLite database
conn = sqlite3.connect(db_path)
cursor = conn.cursor()

print(f"✅ Connected to database at: {db_path}")

# Define all necessary tables
tables = {
    "Customers": '''
        CREATE TABLE IF NOT EXISTS Customers (
            customer_id INTEGER PRIMARY KEY AUTOINCREMENT,
            name TEXT NOT NULL,
            email TEXT UNIQUE NOT NULL,
            phone TEXT NOT NULL
        )
    ''',
    "Staff": '''
        CREATE TABLE IF NOT EXISTS Staff (
            staff_id INTEGER PRIMARY KEY AUTOINCREMENT,
            name TEXT NOT NULL,
            role TEXT NOT NULL,
            phone TEXT NOT NULL
        )
    ''',
    "Tours": '''
        CREATE TABLE IF NOT EXISTS Tours (
            tour_id INTEGER PRIMARY KEY AUTOINCREMENT,
            route_name TEXT NOT NULL,
            departure_time TEXT NOT NULL,
            duration INTEGER NOT NULL,
            price REAL NOT NULL
        )
    ''',
    "Bookings": '''
        CREATE TABLE IF NOT EXISTS Bookings (
            booking_id INTEGER PRIMARY KEY AUTOINCREMENT,
            customer_id INTEGER NOT NULL,
            tour_id INTEGER NOT NULL,
            booking_date TEXT NOT NULL,
            status TEXT DEFAULT 'Confirmed',
            FOREIGN KEY (customer_id) REFERENCES Customers(customer_id),
            FOREIGN KEY (tour_id) REFERENCES Tours(tour_id)
        )
    ''',
    "Restaurant_Reservations": '''
        CREATE TABLE IF NOT EXISTS Restaurant_Reservations (
            reservation_id INTEGER PRIMARY KEY AUTOINCREMENT,
            customer_id INTEGER NOT NULL,
            table_number INTEGER NOT NULL,
            reservation_time TEXT NOT NULL,
            status TEXT DEFAULT 'Pending',
            FOREIGN KEY (customer_id) REFERENCES Customers(customer_id)
        )
    ''',
    "Menu": '''
        CREATE TABLE IF NOT EXISTS Menu (
            item_id INTEGER PRIMARY KEY AUTOINCREMENT,
            name TEXT NOT NULL,
            price REAL NOT NULL
        )
    ''',
    "Orders": '''
        CREATE TABLE IF NOT EXISTS Orders (
            order_id INTEGER PRIMARY KEY AUTOINCREMENT,
            reservation_id INTEGER NOT NULL,
            item_id INTEGER NOT NULL,
            quantity INTEGER NOT NULL,
            FOREIGN KEY (reservation_id) REFERENCES Restaurant_Reservations(reservation_id),
            FOREIGN KEY (item_id) REFERENCES Menu(item_id)
        )
    ''',
    "Cabins": '''
        CREATE TABLE IF NOT EXISTS Cabins (
            cabin_id INTEGER PRIMARY KEY AUTOINCREMENT,
            cabin_number TEXT NOT NULL UNIQUE,
            capacity INTEGER NOT NULL,
            price_per_night REAL NOT NULL
        )
    ''',
    "Overnight_Stays": '''
        CREATE TABLE IF NOT EXISTS Overnight_Stays (
            stay_id INTEGER PRIMARY KEY AUTOINCREMENT,
            customer_id INTEGER NOT NULL,
            cabin_id INTEGER NOT NULL,
            check_in TEXT NOT NULL,
            check_out TEXT NOT NULL,
            FOREIGN KEY (customer_id) REFERENCES Customers(customer_id),
            FOREIGN KEY (cabin_id) REFERENCES Cabins(cabin_id)
        )
    '''
}

# Execute table creation and print confirmation
for table_name, table_query in tables.items():
    try:
        cursor.execute(table_query)
        print(f"✅ Table '{table_name}' created successfully.")
    except sqlite3.Error as e:
        print(f"❌ Error creating table '{table_name}': {e}")

# Commit changes and close connection
conn.commit()
conn.close()

print("🎉 Database setup complete!")
