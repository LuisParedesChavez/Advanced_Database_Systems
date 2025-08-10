import sqlite3

# Database path
db_path = "tourist_boat.db"

# Connect to the database
conn = sqlite3.connect(db_path)
cursor = conn.cursor()

print(f" Connected to database at: {db_path}\n")


# Function to validate integer inputs
def get_valid_int(prompt):
    while True:
        try:
            value = int(input(prompt))
            if value < 0:
                print(" Please enter a positive number.")
            else:
                return value
        except ValueError:
            print(" Invalid input. Please enter a valid number.")


# Function to validate date inputs
def get_valid_date(prompt):
    while True:
        date = input(prompt)
        if len(date) == 10 and date[4] == "-" and date[7] == "-":
            return date
        print(" Invalid date format. Use YYYY-MM-DD.")


# Function to search available tours by price or duration
def search_tours():
    print("\n Search Available Tours")
    max_price = float(input("Enter max price: "))
    min_duration = get_valid_int("Enter minimum duration (minutes): ")

    query = "SELECT * FROM Tours WHERE price <= ? AND duration >= ?"
    cursor.execute(query, (max_price, min_duration))
    results = cursor.fetchall()

    if results:
        print("\n Available Tours:")
        for row in results:
            print(f" - {row[1]} | Time: {row[2]} | Duration: {row[3]} mins | Price: £{row[4]}")
    else:
        print("\n No tours available with the given criteria.")


# Function to retrieve customer bookings
def view_customer_bookings():
    print("\n View Customer Bookings")
    customer_id = get_valid_int("Enter Customer ID: ")

    query = """
        SELECT B.booking_id, C.name, T.route_name, B.booking_date, B.status 
        FROM Bookings B
        JOIN Customers C ON B.customer_id = C.customer_id
        JOIN Tours T ON B.tour_id = T.tour_id
        WHERE B.customer_id = ?
    """
    cursor.execute(query, (customer_id,))
    results = cursor.fetchall()

    if results:
        print("\n Bookings for Customer:")
        for row in results:
            print(f" - Booking ID: {row[0]} | Name: {row[1]} | Tour: {row[2]} | Date: {row[3]} | Status: {row[4]}")
    else:
        print("\n No bookings found for this customer.")


# Function to check available restaurant tables
def view_restaurant_reservations():
    print("\n View Restaurant Reservations")
    query = "SELECT * FROM Restaurant_Reservations"
    cursor.execute(query)
    results = cursor.fetchall()

    if results:
        print("\n Restaurant Reservations:")
        for row in results:
            print(f" - Reservation ID: {row[0]} | Customer ID: {row[1]} | Table: {row[2]} | Time: {row[3]} | Status: {row[4]}")
    else:
        print("\n No restaurant reservations found.")


# Function to check available cabins for overnight stays
def view_available_cabins():
    print("\n🛏️ View Available Cabins")
    query = """
        SELECT C.cabin_id, C.cabin_number, C.capacity, C.price_per_night
        FROM Cabins C
        LEFT JOIN Overnight_Stays O ON C.cabin_id = O.cabin_id
        WHERE O.cabin_id IS NULL
    """
    cursor.execute(query)
    results = cursor.fetchall()

    if results:
        print("\n Available Cabins:")
        for row in results:
            print(f" - Cabin: {row[1]} | Capacity: {row[2]} | Price per Night: £{row[3]}")
    else:
        print("\n No available cabins at the moment.")


# Function to modify a booking (Change Tour & Date)
def modify_booking():
    print("\n Modify Booking")

    # Get Booking ID
    booking_id = get_valid_int("Enter Booking ID to modify: ")

    # Check if booking exists
    cursor.execute("SELECT * FROM Bookings WHERE booking_id = ?", (booking_id,))
    booking = cursor.fetchone()

    if not booking:
        print("\n Booking not found!")
        return

    print(f"\nCurrent Booking: Customer ID {booking[1]}, Tour ID {booking[2]}, Date: {booking[3]}, Status: {booking[4]}")

    # Get new tour details
    cursor.execute("SELECT * FROM Tours")
    tours = cursor.fetchall()

    print("\n Available Tours:")
    for tour in tours:
        print(f" - Tour ID {tour[0]}: {tour[1]} | Time: {tour[2]} | Duration: {tour[3]} mins | Price: £{tour[4]}")

    new_tour_id = get_valid_int("\nEnter new Tour ID: ")
    new_date = get_valid_date("Enter new booking date (YYYY-MM-DD): ")

    # Check if the new tour exists
    cursor.execute("SELECT * FROM Tours WHERE tour_id = ?", (new_tour_id,))
    new_tour = cursor.fetchone()

    if not new_tour:
        print("\n Invalid Tour ID!")
        return

    # Update booking
    cursor.execute("""
        UPDATE Bookings
        SET tour_id = ?, booking_date = ?, status = 'Modified'
        WHERE booking_id = ?
    """, (new_tour_id, new_date, booking_id))

    conn.commit()
    print("\n Booking updated successfully!")


# Function to cancel a booking
def cancel_booking():
    print("\n Cancel Booking")
    booking_id = get_valid_int("Enter Booking ID to cancel: ")

    # Check if booking exists
    cursor.execute("SELECT * FROM Bookings WHERE booking_id = ?", (booking_id,))
    booking = cursor.fetchone()

    if not booking:
        print("\n Booking not found!")
        return

    confirm = input("Are you sure you want to cancel this booking? (yes/no): ").lower()
    if confirm == "yes":
        cursor.execute("DELETE FROM Bookings WHERE booking_id = ?", (booking_id,))
        conn.commit()
        print("\n Booking cancelled successfully!")
    else:
        print("\n Cancellation aborted.")


# Menu to execute queries
while True:
    print("\n Choose an option:")
    print("1 Search for available tours")
    print("2 View customer bookings")
    print("3️ View restaurant reservations")
    print("4️ View available cabins")
    print("5 Modify a booking")
    print("6️ Cancel a booking")
    print("7️ Exit")

    choice = input("\nEnter your choice: ")

    if choice == "1":
        search_tours()
    elif choice == "2":
        view_customer_bookings()
    elif choice == "3":
        view_restaurant_reservations()
    elif choice == "4":
        view_available_cabins()
    elif choice == "5":
        modify_booking()
    elif choice == "6":
        cancel_booking()
    elif choice == "7":
        print("\n Exiting program. Goodbye!")
        break
    else:
        print("\n Invalid choice. Please select a valid option.")

# Close the database connection
conn.close()
