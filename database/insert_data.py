import sqlite3
import os

# Define database path
db_path = "tourist_boat.db"

# Connect to the SQLite database
conn = sqlite3.connect(db_path)
cursor = conn.cursor()

print(f"✅ Connected to database at: {db_path}")

# Clear existing records to prevent duplicates
tables_to_clear = ["Customers", "Staff", "Tours", "Bookings", "Restaurant_Reservations", "Menu", "Orders", "Cabins", "Overnight_Stays"]

for table in tables_to_clear:
    cursor.execute(f"DELETE FROM {table};")
print("🗑️ Old data cleared from tables.")

# Reset AUTOINCREMENT counters
cursor.execute("DELETE FROM sqlite_sequence;")
print("🔄 AUTOINCREMENT reset.")

# Sample data insertion
sample_data = {
    "Customers": [
        "INSERT INTO Customers (name, email, phone) VALUES ('Alice Johnson', 'alice@example.com', '123-456-7890');",
        "INSERT INTO Customers (name, email, phone) VALUES ('Bob Smith', 'bob@example.com', '987-654-3210');",
        "INSERT INTO Customers (name, email, phone) VALUES ('Charlie Brown', 'charlie@example.com', '111-222-3333');",
        "INSERT INTO Customers (name, email, phone) VALUES ('Diana Prince', 'diana@example.com', '444-555-6666');",
        "INSERT INTO Customers (name, email, phone) VALUES ('Edward Norton', 'edward@example.com', '777-888-9999');",
        "INSERT INTO Customers (name, email, phone) VALUES ('Fiona Apple', 'fiona@example.com', '222-333-4444');",
        "INSERT INTO Customers (name, email, phone) VALUES ('George Clooney', 'george@example.com', '555-666-7777');"
    ],
    "Staff": [
        "INSERT INTO Staff (name, role, phone) VALUES ('Captain Morgan', 'Captain', '555-1234');",
        "INSERT INTO Staff (name, role, phone) VALUES ('Emily Davis', 'Chef', '555-5678');",
        "INSERT INTO Staff (name, role, phone) VALUES ('John Carter', 'Tour Guide', '555-1010');",
        "INSERT INTO Staff (name, role, phone) VALUES ('Lisa Monroe', 'Manager', '555-2020');",
        "INSERT INTO Staff (name, role, phone) VALUES ('Michael Scott', 'Customer Support', '555-3030');",
        "INSERT INTO Staff (name, role, phone) VALUES ('Nancy Drew', 'Security', '555-4040');",
        "INSERT INTO Staff (name, role, phone) VALUES ('Oscar Wilde', 'Deckhand', '555-5050');"
    ],
    "Tours": [
        "INSERT INTO Tours (route_name, departure_time, duration, price) VALUES ('London Landmarks Tour', '10:00 AM', 90, 25.99);",
        "INSERT INTO Tours (route_name, departure_time, duration, price) VALUES ('Evening City Lights', '7:00 PM', 120, 35.50);"
    ],
    "Bookings": [
        "INSERT INTO Bookings (customer_id, tour_id, booking_date) VALUES (1, 1, '2025-02-10');",
        "INSERT INTO Bookings (customer_id, tour_id, booking_date) VALUES (2, 2, '2025-02-11');",
        "INSERT INTO Bookings (customer_id, tour_id, booking_date) VALUES (3, 1, '2025-02-12');",
        "INSERT INTO Bookings (customer_id, tour_id, booking_date) VALUES (4, 2, '2025-02-13');",
        "INSERT INTO Bookings (customer_id, tour_id, booking_date) VALUES (5, 1, '2025-02-14');",
        "INSERT INTO Bookings (customer_id, tour_id, booking_date) VALUES (6, 2, '2025-02-15');",
        "INSERT INTO Bookings (customer_id, tour_id, booking_date) VALUES (7, 1, '2025-02-16');"
    ],
    "Restaurant_Reservations": [
        "INSERT INTO Restaurant_Reservations (customer_id, table_number, reservation_time) VALUES (1, 5, '19:30');",
        "INSERT INTO Restaurant_Reservations (customer_id, table_number, reservation_time) VALUES (2, 2, '20:00');",
        "INSERT INTO Restaurant_Reservations (customer_id, table_number, reservation_time) VALUES (3, 7, '18:45');",
        "INSERT INTO Restaurant_Reservations (customer_id, table_number, reservation_time) VALUES (4, 1, '19:00');",
        "INSERT INTO Restaurant_Reservations (customer_id, table_number, reservation_time) VALUES (5, 4, '21:00');",
        "INSERT INTO Restaurant_Reservations (customer_id, table_number, reservation_time) VALUES (6, 6, '18:15');",
        "INSERT INTO Restaurant_Reservations (customer_id, table_number, reservation_time) VALUES (7, 3, '19:45');"
    ],
    "Menu": [
        "INSERT INTO Menu (name, price) VALUES ('Grilled Salmon', 18.99);",
        "INSERT INTO Menu (name, price) VALUES ('Steak Dinner', 22.50);",
        "INSERT INTO Menu (name, price) VALUES ('Vegetarian Pasta', 15.75);",
        "INSERT INTO Menu (name, price) VALUES ('Seafood Platter', 27.99);",
        "INSERT INTO Menu (name, price) VALUES ('Dessert Sampler', 12.50);",
        "INSERT INTO Menu (name, price) VALUES ('Chicken Curry', 17.99);",
        "INSERT INTO Menu (name, price) VALUES ('Vegan Tacos', 14.50);"
    ],
    "Orders": [
        "INSERT INTO Orders (reservation_id, item_id, quantity) VALUES (1, 1, 2);",
        "INSERT INTO Orders (reservation_id, item_id, quantity) VALUES (2, 2, 1);",
        "INSERT INTO Orders (reservation_id, item_id, quantity) VALUES (3, 3, 2);",
        "INSERT INTO Orders (reservation_id, item_id, quantity) VALUES (4, 4, 1);",
        "INSERT INTO Orders (reservation_id, item_id, quantity) VALUES (5, 5, 3);",
        "INSERT INTO Orders (reservation_id, item_id, quantity) VALUES (6, 6, 2);",
        "INSERT INTO Orders (reservation_id, item_id, quantity) VALUES (7, 7, 1);"
    ],
    "Cabins": [
        "INSERT INTO Cabins (cabin_number, capacity, price_per_night) VALUES ('A101', 2, 99.99);",
        "INSERT INTO Cabins (cabin_number, capacity, price_per_night) VALUES ('B202', 4, 149.99);",
        "INSERT INTO Cabins (cabin_number, capacity, price_per_night) VALUES ('C303', 3, 129.99);"
    ],
    "Overnight_Stays": [
        "INSERT INTO Overnight_Stays (customer_id, cabin_id, check_in, check_out) VALUES (1, 1, '2025-02-12', '2025-02-13');",
        "INSERT INTO Overnight_Stays (customer_id, cabin_id, check_in, check_out) VALUES (2, 2, '2025-02-14', '2025-02-16');",
        "INSERT INTO Overnight_Stays (customer_id, cabin_id, check_in, check_out) VALUES (3, 3, '2025-02-18', '2025-02-19');"
    ]
}

# Execute all insert statements
for table, statements in sample_data.items():
    for statement in statements:
        try:
            cursor.execute(statement)
            print(f"✅ Inserted data into '{table}'")
        except sqlite3.Error as e:
            print(f"❌ Error inserting into '{table}': {e}")

# Commit changes and close connection
conn.commit()
conn.close()

print("🎉 Sample data inserted successfully!")
