import os
import tkinter as tk
from tkinter import ttk, messagebox
import sqlite3
import re
from PIL import Image, ImageTk


BASE_DIR = os.path.dirname(os.path.abspath(__file__))
db_path = os.path.join(BASE_DIR, "../database/tourist_boat.db")

# Function to handle database operations
def execute_query(query, params=(), fetch=False):
    """Executes a query and returns results if needed."""
    try:
        conn = sqlite3.connect(db_path)
        cursor = conn.cursor()
        cursor.execute(query, params)
        result = cursor.fetchall() if fetch else None
        conn.commit()
        conn.close()
        return result
    except sqlite3.Error as e:
        messagebox.showerror("Database Error", f"Error: {e}")
        return None

# Function to create window
def create_window(title, size="600x400", bg_image_path=None):
    """Creates a new Tkinter window. Adds background only if bg_image_path is provided."""
    window = tk.Toplevel(root)
    window.title(title)
    window.geometry(size)

    if bg_image_path:  # Only apply background if provided
        bg_image = Image.open(bg_image_path)
        bg_image = bg_image.resize((600, 400), Image.LANCZOS)
        bg_photo = ImageTk.PhotoImage(bg_image)

        bg_label = tk.Label(window, image=bg_photo)
        bg_label.image = bg_photo  # Keep reference
        bg_label.place(relwidth=1, relheight=1)

    return window

    return window

def create_entry_field(parent, label_text):
    """Creates a labeled entry field."""
    tk.Label(parent, text=label_text, font=("Arial", 12, "bold")).pack(pady=5)
    entry = tk.Entry(parent, font=("Arial", 12))
    entry.pack(pady=5)
    return entry

def add_booking():
    add_window = create_window("Add Booking", bg_image_path="images/food_2.jpg")

    frame = tk.Frame(add_window, bg="#FFFFFF", bd=2, relief="ridge", padx=20, pady=20)
    frame.place(relx=0.5, rely=0.5, anchor="center")

    tk.Label(frame, text="Add New Booking", font=("Arial", 16, "bold"), bg="#FFFFFF", fg="black").pack(pady=10)

    # Entry Fields for New Customer
    tk.Label(frame, text="Customer Name", font=("Arial", 12, "bold"), bg="#FFFFFF", fg="black").pack(pady=5)
    customer_name_entry = tk.Entry(frame, font=("Arial", 12), bg="#F8F8F8", fg="black", relief="solid")
    customer_name_entry.pack(pady=5, ipadx=5, ipady=5)

    tk.Label(frame, text="Customer Email", font=("Arial", 12, "bold"), bg="#FFFFFF", fg="black").pack(pady=5)
    customer_email_entry = tk.Entry(frame, font=("Arial", 12), bg="#F8F8F8", fg="black", relief="solid")
    customer_email_entry.pack(pady=5, ipadx=5, ipady=5)

    # Optional Phone Number Field
    tk.Label(frame, text="Phone Number (Optional)", font=("Arial", 12, "bold"), bg="#FFFFFF", fg="black").pack(pady=5)
    phone_entry = tk.Entry(frame, font=("Arial", 12), bg="#F8F8F8", fg="black", relief="solid")
    phone_entry.pack(pady=5, ipadx=5, ipady=5)

    tk.Label(frame, text="Tour ID", font=("Arial", 12, "bold"), bg="#FFFFFF", fg="black").pack(pady=5)
    tour_entry = tk.Entry(frame, font=("Arial", 12), bg="#F8F8F8", fg="black", relief="solid")
    tour_entry.pack(pady=5, ipadx=5, ipady=5)

    # Date Picker for Booking Date
    tk.Label(frame, text="Booking Date", font=("Arial", 12, "bold"), bg="#FFFFFF", fg="black").pack(pady=5)
    booking_date_entry = DateEntry(frame, font=("Arial", 12), width=12, background="darkblue",
                                   foreground="white", date_pattern="yyyy-mm-dd")
    booking_date_entry.pack(pady=5)

    def insert_booking():
        try:
            customer_name = customer_name_entry.get().strip()
            customer_email = customer_email_entry.get().strip()
            phone_number = phone_entry.get().strip()  # 🆕 Optional Phone Number
            tour_id = tour_entry.get().strip()
            booking_date = booking_date_entry.get_date().strftime("%Y-%m-%d")  # 🆕 Get Date from Date Picker

            # Validate Input Fields
            if not customer_name or not customer_email or not tour_id:
                messagebox.showerror("Error", "Name, Email, and Tour ID are required!")
                return

            if not re.match(r"[^@]+@[^@]+\.[^@]+", customer_email):  # Email validation
                messagebox.showerror("Error", "Invalid email format!")
                return

            if not tour_id.isdigit():
                messagebox.showerror("Error", "Tour ID must be a number!")
                return

            tour_id = int(tour_id)

            # Validate Phone Number (If Provided)
            if phone_number and not re.match(r"^\+?\d{7,15}$", phone_number):  # Allows optional + at the start
                messagebox.showerror("Error", "Invalid phone number! Must be digits (7-15 characters).")
                return

            # If no phone number is provided, store 'N/A'
            phone_number = phone_number if phone_number else "N/A"

            # Insert the new customer (AUTOMATICALLY GET customer_id)
            execute_query(
                """INSERT INTO Customers (name, email, phone) VALUES (?, ?, ?)""",
                (customer_name, customer_email, phone_number)
            )

            # Retrieve the new customer_id
            customer_info = execute_query(
                "SELECT customer_id FROM Customers WHERE email = ?",
                (customer_email,), fetch=True
            )

            if not customer_info:
                messagebox.showerror("Error", "Customer creation failed! Please try again.")
                return

            customer_id = customer_info[0][0]  # ✅ Now correctly retrieves customer_id

            # Prevent Customer from Booking Multiple Tours on the Same Date
            existing_booking = execute_query(
                "SELECT * FROM Bookings WHERE customer_id = ? AND booking_date = ?",
                (customer_id, booking_date), fetch=True
            )
            if existing_booking:
                messagebox.showerror("Error", "This customer already has a booking on this date!")
                return

            # Prevent Overlapping Tour Bookings
            tour_details = execute_query(
                "SELECT route_name, departure_time, duration FROM Tours WHERE tour_id = ?",
                (tour_id,), fetch=True
            )
            if not tour_details:
                messagebox.showerror("Error", "Invalid Tour ID!")
                return

            route_name, departure_time, duration = tour_details[0]

            overlapping_booking = execute_query(
                """SELECT B.booking_id FROM Bookings B
                   JOIN Tours T ON B.tour_id = T.tour_id
                   WHERE B.customer_id = ? AND B.booking_date = ? 
                   AND (T.departure_time = ? OR 
                        (TIME(T.departure_time, '+' || T.duration || ' minutes') > TIME(?, 'localtime')) )""",
                (customer_id, booking_date, departure_time, departure_time), fetch=True
            )

            if overlapping_booking:
                messagebox.showerror("Error", "This customer already has a tour at the same time!")
                return

            # Insert the booking if all checks pass
            execute_query(
                """INSERT INTO Bookings (customer_id, tour_id, booking_date, status) 
                   VALUES (?, ?, ?, 'Confirmed')""",
                (customer_id, tour_id, booking_date)
            )

            # Retrieve the new Booking ID
            booking_info = execute_query(
                """SELECT booking_id FROM Bookings 
                   WHERE customer_id = ? AND tour_id = ? AND booking_date = ?""",
                (customer_id, tour_id, booking_date), fetch=True
            )

            if not booking_info:
                messagebox.showerror("Error", "Booking creation failed! Please try again.")
                return

            booking_id = booking_info[0][0]  # ✅ Now correctly retrieves booking_id

            # Show Success Message with Booking ID
            messagebox.showinfo("Booking Confirmed",
                                f"✅ Booking Successfully Created!\n\n"
                                f"📌 Booking ID: {booking_id}\n"
                                f"👤 Customer: {customer_name}\n"
                                f"📧 Email: {customer_email}\n"
                                f"📞 Phone: {phone_number}\n"
                                f"🛥️ Tour: {route_name}\n"
                                f"📅 Date: {booking_date}\n"
                                f"🕒 Departure: {departure_time}")

            add_window.destroy()  # Close window after success

        except Exception as e:
            messagebox.showerror("Error", f"Unexpected Error: {str(e)}")

    # Add "Submit" Button
    tk.Button(frame, text="Submit Booking", command=insert_booking, font=("Arial", 12),
              bg="#34495E", fg="white", activebackground="#BDC3C7", width=20, relief="flat").pack(pady=10)


def book_cabin():import re
import tkinter as tk
from tkinter import messagebox
from tkcalendar import DateEntry  # 🆕 Import Date Picker



def book_cabin():
    book_cabin_window = create_window("Book a Cabin", "600x500")

    tk.Label(book_cabin_window, text="🔢 Enter Booking ID:", font=("Arial", 12, "bold")).pack(pady=5)
    booking_entry = tk.Entry(book_cabin_window, font=("Arial", 12))
    booking_entry.pack(pady=5)

    def fetch_booking():
        booking_id = booking_entry.get().strip()

        if not booking_id.isdigit():
            messagebox.showerror("Error", "Please enter a valid Booking ID!")
            return

        booking_id = int(booking_id)

        # Fetch customer_id using Booking ID
        customer_info = execute_query(
            """SELECT customer_id FROM Bookings WHERE booking_id = ?""",
            (booking_id,), fetch=True
        )

        if not customer_info:
            messagebox.showerror("Error", "Invalid Booking ID!")
            return

        customer_id = customer_info[0][0]

        tk.Label(book_cabin_window, text="🔢 Enter Cabin ID:", font=("Arial", 12, "bold")).pack(pady=5)
        cabin_entry = tk.Entry(book_cabin_window, font=("Arial", 12))
        cabin_entry.pack(pady=5)

        tk.Label(book_cabin_window, text="📅 Select Check-In Date:", font=("Arial", 12, "bold")).pack(pady=5)
        check_in_entry = DateEntry(book_cabin_window, font=("Arial", 12), width=12, background="darkblue",
                                   foreground="white", date_pattern="yyyy-mm-dd")
        check_in_entry.pack(pady=5)

        tk.Label(book_cabin_window, text="📅 Select Check-Out Date:", font=("Arial", 12, "bold")).pack(pady=5)
        check_out_entry = DateEntry(book_cabin_window, font=("Arial", 12), width=12, background="darkblue",
                                    foreground="white", date_pattern="yyyy-mm-dd")
        check_out_entry.pack(pady=5)

        def book_selected_cabin():
            cabin_id = cabin_entry.get().strip()
            check_in = check_in_entry.get_date().strftime("%Y-%m-%d")  # 🆕 Fetch selected date
            check_out = check_out_entry.get_date().strftime("%Y-%m-%d")  # 🆕 Fetch selected date

            if not cabin_id.isdigit():
                messagebox.showerror("Error", "Invalid Cabin ID!")
                return

            # Insert Booking into `Overnight_Stays` (Even if already booked)
            execute_query(
                """INSERT INTO Overnight_Stays (customer_id, cabin_id, check_in, check_out)
                   VALUES (?, ?, ?, ?)""",
                (customer_id, int(cabin_id), check_in, check_out)
            )

            messagebox.showinfo(
                "Cabin Booked",
                f"✅ Cabin Booking Requested!\n"
                f"Please contact the crew to confirm availability."
            )

        tk.Button(book_cabin_window, text="🛏️ Confirm Booking", command=book_selected_cabin,
                  font=("Arial", 12), bg="#34495E", fg="white").pack(pady=10)

    tk.Button(book_cabin_window, text="🔍 Proceed", command=fetch_booking,
              font=("Arial", 12), bg="#34495E", fg="white").pack(pady=10)





# Function to view all bookings
def view_all_bookings():
    booking_window = create_window("All Bookings", "700x400")

    tk.Label(booking_window, text="All Bookings", font=("Arial", 16, "bold")).pack(pady=10)

    result_text = tk.Text(booking_window, height=15, width=80, font=("Arial", 11))
    result_text.pack(pady=10)

    results = execute_query("SELECT * FROM Bookings", fetch=True)

    result_text.delete(1.0, tk.END)
    if results:
        result_text.insert(tk.END, "Booking ID | Customer ID | Tour ID | Booking Date | Status\n")
        result_text.insert(tk.END, "-" * 60 + "\n")
        for row in results:
            result_text.insert(tk.END, f"{row[0]:<10} | {row[1]:<12} | {row[2]:<8} | {row[3]:<12} | {row[4]}\n")
    else:
        result_text.insert(tk.END, "No bookings found.")

# Function to find bookings
def find_bookings():
    find_window = create_window("Find Booking", "700x500")

    tk.Label(find_window, text="Find Booking - Enter Booking ID", font=("Arial", 16, "bold")).pack(pady=10)

    search_entry = tk.Entry(find_window, font=("Arial", 12))
    search_entry.pack(pady=10)

    result_text = tk.Text(find_window, height=20, width=80, font=("Arial", 11))
    result_text.pack(pady=10)

    def fetch_booking():
        search_value = search_entry.get().strip()
        if not search_value.isdigit():
            messagebox.showerror("Error", "Please enter a valid numeric Booking ID.")
            return

        booking_id = int(search_value)

        # Fetch Booking, Customer, and Tour Information
        booking_info = execute_query(
            """SELECT B.booking_id, C.customer_id, C.name, C.email, C.phone, 
                      T.route_name, B.booking_date, B.status
               FROM Bookings B
               JOIN Customers C ON B.customer_id = C.customer_id
               JOIN Tours T ON B.tour_id = T.tour_id
               WHERE B.booking_id = ?""",
            (booking_id,), fetch=True
        )

        if not booking_info:
            result_text.delete(1.0, tk.END)
            result_text.insert(tk.END, "No booking found for this ID.")
            return

        booking = booking_info[0]
        customer_id = booking[1]  # Store the customer_id for later queries

        booking_details = (
            f"📌 Booking ID: {booking[0]}\n"
            f"👤 Customer: {booking[2]}\n"
            f"📧 Email: {booking[3]}\n"
            f"📞 Phone: {booking[4]}\n"
            f"🛥️ Tour: {booking[5]}\n"
            f"📅 Date: {booking[6]}\n"
            f"📌 Status: {booking[7]}\n\n"
        )

        # Fetch Cabin Info
        cabin_info = execute_query(
            """SELECT O.stay_id, O.cabin_id, C.cabin_number, C.capacity, C.price_per_night, O.check_in, O.check_out
               FROM Overnight_Stays O
               JOIN Cabins C ON O.cabin_id = C.cabin_id
               WHERE O.customer_id = ? 
                 AND O.stay_id IN (SELECT stay_id FROM Overnight_Stays WHERE customer_id = ?)""",
            (customer_id, customer_id), fetch=True
        )

        if cabin_info:
            booking_details += "🏠 Cabin Details:\n"
            for cabin in cabin_info:
                booking_details += (
                    f"   🆔 Stay ID: {cabin[0]}\n"
                    f"   🔢 Cabin ID: {cabin[1]}\n"
                    f"   🏠 Cabin Number: {cabin[2]}\n"
                    f"   👥 Capacity: {cabin[3]}\n"
                    f"   💰 Price per Night: £{cabin[4]:.2f}\n"
                    f"   📅 Check-In: {cabin[5]}\n"
                    f"   📅 Check-Out: {cabin[6]}\n\n"
                )
        else:
            booking_details += "🏠 No cabin booked.\n\n"

        # Fetch Restaurant Reservation Info
        restaurant_info = execute_query(
            """SELECT reservation_id, table_number, reservation_time
               FROM Restaurant_Reservations
               WHERE customer_id = ?
                 AND reservation_id IN (SELECT reservation_id FROM Restaurant_Reservations WHERE customer_id = ?)""",
            (customer_id, customer_id), fetch=True
        )

        reservation_ids = [str(res[0]) for res in restaurant_info]  # Extract reservation IDs

        if restaurant_info:
            booking_details += "🍽️ Restaurant Reservation:\n"
            for table in restaurant_info:
                booking_details += (
                    f"   📌 Reservation ID: {table[0]}\n"
                    f"   🍴 Table Number: {table[1]}\n"
                    f"   ⏰ Reservation Time: {table[2]}\n\n"
                )
        else:
            booking_details += "🍽️ No restaurant reservation.\n\n"

        # Fetch Ordered Food
        if reservation_ids:  # Proceed only if reservations exist
            reservation_id_str = ",".join(reservation_ids)  # Convert list to string for SQL IN clause
            food_orders = execute_query(
                f"""SELECT O.order_id, O.item_id, M.name, O.quantity, M.price
                    FROM Orders O
                    JOIN Menu M ON O.item_id = M.item_id
                    WHERE O.reservation_id IN ({reservation_id_str})""",
                (), fetch=True
            )

            if food_orders:
                booking_details += "🍽️ Ordered Food:\n"
                for food in food_orders:
                    booking_details += (
                        f"   🆔 Order ID: {food[0]}\n"
                        f"   🍲 Item ID: {food[1]}\n"
                        f"   🍛 Food: {food[2]}\n"
                        f"   🔢 Quantity: {food[3]}\n"
                        f"   💰 Price per Item: £{food[4]:.2f}\n"
                        f"   💵 Total: £{food[3] * food[4]:.2f}\n\n"
                    )
            else:
                booking_details += "🍽️ No food ordered.\n"

        # Display Results
        result_text.delete(1.0, tk.END)
        result_text.insert(tk.END, booking_details)

    tk.Button(find_window, text="Find Booking", command=fetch_booking, font=("Arial", 12, "bold"), width=20).pack(pady=10)

# Function to search tours
def search_tours():
    search_window = create_window("Search Tours", bg_image_path="images/river.jpg")

    tk.Label(search_window, text="Enter Max Price:", font=("Arial", 12, "bold")).pack(pady=5)
    max_price_entry = tk.Entry(search_window, font=("Arial", 12))
    max_price_entry.pack(pady=5)

    tk.Label(search_window, text="Enter Min Duration (minutes):", font=("Arial", 12, "bold")).pack(pady=5)
    min_duration_entry = tk.Entry(search_window, font=("Arial", 12))
    min_duration_entry.pack(pady=5)

    result_text = tk.Text(search_window, height=10, width=60, font=("Arial", 11))
    result_text.pack(pady=10)

    def fetch_tours():
        try:
            max_price = float(max_price_entry.get())
            min_duration = int(min_duration_entry.get())

            results = execute_query(
                "SELECT * FROM Tours WHERE price <= ? AND duration >= ?",
                (max_price, min_duration), fetch=True
            )

            result_text.delete(1.0, tk.END)
            if results:
                for row in results:
                    result_text.insert(tk.END, f"{row[1]} | {row[2]} | {row[3]} mins | £{row[4]}\n")
            else:
                result_text.insert(tk.END, "No matching tours found.")

        except ValueError:
            messagebox.showerror("Error", "Invalid input. Please enter numbers.")

    tk.Button(search_window, text="Search", command=fetch_tours, font=("Arial", 12, "bold"), width=20).pack(pady=10)

# Function to modify a booking
def modify_booking():
    modify_window = create_window("Modify Booking", "700x600")

    tk.Label(modify_window, text="Modify Booking", font=("Arial", 16, "bold")).pack(pady=10)
    booking_entry = create_entry_field(modify_window, "Enter Booking ID")

    # --- Tour Modification ---
    new_tour_entry = create_entry_field(modify_window, "Enter New Tour ID")

    tk.Label(modify_window, text="Enter New Booking Date", font=("Arial", 12, "bold")).pack()
    new_date_entry = DateEntry(modify_window, font=("Arial", 12), date_pattern="yyyy-mm-dd")
    new_date_entry.pack(pady=5)

    # --- Cabin Modification ---
    new_cabin_entry = create_entry_field(modify_window, "Enter New Cabin ID")

    tk.Label(modify_window, text="New Check-In Date", font=("Arial", 12, "bold")).pack()
    new_checkin_entry = DateEntry(modify_window, font=("Arial", 12), date_pattern="yyyy-mm-dd")
    new_checkin_entry.pack(pady=5)

    tk.Label(modify_window, text="New Check-Out Date", font=("Arial", 12, "bold")).pack()
    new_checkout_entry = DateEntry(modify_window, font=("Arial", 12), date_pattern="yyyy-mm-dd")
    new_checkout_entry.pack(pady=5)

    # --- Meal Modification ---
    menu_items = execute_query("SELECT item_id, name, price FROM Menu", fetch=True)
    menu_dict = {f"{item[1]} (£{item[2]:.2f})": item[0] for item in menu_items}

    tk.Label(modify_window, text="New Food Item", font=("Arial", 12, "bold")).pack()
    menu_var = tk.StringVar(modify_window)
    menu_dropdown = ttk.Combobox(modify_window, textvariable=menu_var, values=list(menu_dict.keys()), state="readonly")
    menu_dropdown.pack(pady=5)

    new_quantity_entry = create_entry_field(modify_window, "New Quantity")

    tk.Label(modify_window, text="New Reservation Time", font=("Arial", 12, "bold")).pack()
    new_reservation_time_entry = DateEntry(modify_window, font=("Arial", 12), date_pattern="yyyy-mm-dd")
    new_reservation_time_entry.pack(pady=5)

    # --- Submit Modifications ---
    def update_booking():
        try:
            booking_id = booking_entry.get().strip()

            # 🔹 Validate Booking ID
            if not booking_id.isdigit():
                messagebox.showerror("Error", "Invalid Booking ID!")
                return
            booking_id = int(booking_id)

            # 🔹 Update Tour & Date
            new_tour = new_tour_entry.get().strip()
            if new_tour.isdigit():
                execute_query("UPDATE Bookings SET tour_id = ?, booking_date = ? WHERE booking_id = ?",
                              (int(new_tour), new_date_entry.get(), booking_id))

            # 🔹 Update Cabin
            new_cabin = new_cabin_entry.get().strip()
            if new_cabin.isdigit():
                execute_query("""UPDATE Overnight_Stays 
                                 SET cabin_id = ?, check_in = ?, check_out = ? 
                                 WHERE customer_id = (SELECT customer_id FROM Bookings WHERE booking_id = ?)""",
                              (int(new_cabin), new_checkin_entry.get(), new_checkout_entry.get(), booking_id))

            # 🔹 Update Meal Order
            selected_food = menu_var.get()
            new_quantity = new_quantity_entry.get().strip()
            if selected_food and new_quantity.isdigit():
                item_id = menu_dict[selected_food]
                execute_query("""UPDATE Orders 
                                 SET item_id = ?, quantity = ? 
                                 WHERE reservation_id = (SELECT reservation_id FROM Restaurant_Reservations WHERE customer_id = 
                                                        (SELECT customer_id FROM Bookings WHERE booking_id = ?))""",
                              (item_id, int(new_quantity), booking_id))
                execute_query("""UPDATE Restaurant_Reservations 
                                 SET reservation_time = ? 
                                 WHERE customer_id = (SELECT customer_id FROM Bookings WHERE booking_id = ?)""",
                              (new_reservation_time_entry.get(), booking_id))

            messagebox.showinfo("Success", "Booking updated successfully!")
        except Exception as e:
            messagebox.showerror("Error", f"Unexpected Error: {str(e)}")

    tk.Button(modify_window, text="Modify Booking", command=update_booking, font=("Arial", 12, "bold")).pack(pady=10)


# Function to cancel a booking
def cancel_booking():
    cancel_window = create_window("Cancel Booking")

    tk.Label(cancel_window, text="Cancel Booking", font=("Arial", 16, "bold")).pack(pady=10)

    tk.Label(cancel_window, text="Enter Booking ID:", font=("Arial", 12, "bold")).pack()
    booking_entry = tk.Entry(cancel_window, font=("Arial", 12))
    booking_entry.pack(pady=5)

    def delete_booking():
        try:
            booking_id = int(booking_entry.get())

            execute_query("DELETE FROM Bookings WHERE booking_id = ?", (booking_id,))
            messagebox.showinfo("Success", "Booking cancelled successfully!")

        except ValueError:
            messagebox.showerror("Error", "Invalid Booking ID.")

    tk.Button(cancel_window, text="Cancel Booking", command=delete_booking, font=("Arial", 12, "bold"), width=20).pack(pady=10)


def view_customers():
    customers_window = create_window("All Customers", "700x400")

    tk.Label(customers_window, text="Registered Customers", font=("Arial", 16, "bold")).pack(pady=10)

    result_text = tk.Text(customers_window, height=15, width=80, font=("Arial", 11))
    result_text.pack(pady=10)

    results = execute_query("SELECT customer_id, name, email, phone FROM Customers", fetch=True)

    result_text.delete(1.0, tk.END)
    if results:
        result_text.insert(tk.END, "ID | Name | Email | Phone\n")
        result_text.insert(tk.END, "-" * 60 + "\n")
        for row in results:
            result_text.insert(tk.END, f"{row[0]} | {row[1]} | {row[2]} | {row[3]}\n")
    else:
        result_text.insert(tk.END, "No customers found.")

def book_table_and_order_food():
    window = create_window("Book Table & Order Food", "700x600")

    tk.Label(window, text="🔢 Enter Booking ID:", font=("Arial", 12, "bold")).pack(pady=5)
    booking_entry = tk.Entry(window, font=("Arial", 12))
    booking_entry.pack(pady=5)

    def fetch_booking():
        booking_id = booking_entry.get().strip()

        if not booking_id.isdigit():
            messagebox.showerror("Error", "Please enter a valid Booking ID!")
            return

        booking_id = int(booking_id)

        customer_info = execute_query(
            """SELECT customer_id FROM Bookings WHERE booking_id = ?""",
            (booking_id,), fetch=True
        )

        if not customer_info:
            messagebox.showerror("Error", "Invalid Booking ID!")
            return

        customer_id = customer_info[0][0]

        # Automatically Assign Table Number
        next_table_info = execute_query(
            """SELECT COALESCE(MAX(table_number), 0) + 1 FROM Restaurant_Reservations""",
            (), fetch=True
        )

        next_table_number = next_table_info[0][0] if next_table_info else 1  # Assign first table if no bookings exist

        tk.Label(window, text=f"🍽️ Assigned Table Number: {next_table_number}", font=("Arial", 12, "bold")).pack(pady=5)

        tk.Label(window, text="⏰ Select Reservation Time:", font=("Arial", 12, "bold")).pack(pady=5)
        reservation_time_entry = DateEntry(window, font=("Arial", 12), width=12, background="darkblue",
                                           foreground="white", date_pattern="yyyy-mm-dd")
        reservation_time_entry.pack(pady=5)

        # Display Menu Items
        menu_items = execute_query("SELECT item_id, name, price FROM Menu", fetch=True)

        if not menu_items:
            messagebox.showerror("Error", "No menu items found!")
            return

        tk.Label(window, text="📌 Select Food Item:", font=("Arial", 12, "bold")).pack(pady=5)

        menu_var = tk.StringVar(window)
        menu_dropdown = ttk.Combobox(window, textvariable=menu_var, font=("Arial", 12), state="readonly")

        food_dict = {f"{item[1]} (£{item[2]:.2f})": item[0] for item in menu_items}  # Map names to IDs
        menu_dropdown["values"] = list(food_dict.keys())
        menu_dropdown.pack(pady=5)

        tk.Label(window, text="🔢 Enter Quantity:", font=("Arial", 12, "bold")).pack(pady=5)
        quantity_entry = tk.Entry(window, font=("Arial", 12))
        quantity_entry.pack(pady=5)

        def confirm_booking():
            reservation_time = reservation_time_entry.get_date().strftime("%Y-%m-%d")  # 🆕 Fetch selected date

            # Insert Table Reservation
            execute_query(
                """INSERT INTO Restaurant_Reservations (customer_id, table_number, reservation_time, status) 
                   VALUES (?, ?, ?, 'Pending')""",
                (customer_id, next_table_number, reservation_time)
            )

            # Fetch the Reservation ID for the New Table Booking
            reservation_info = execute_query(
                """SELECT reservation_id FROM Restaurant_Reservations 
                   WHERE customer_id = ? ORDER BY reservation_id DESC LIMIT 1""",
                (customer_id,), fetch=True
            )

            if not reservation_info:
                messagebox.showerror("Error", "Failed to retrieve reservation details!")
                return

            reservation_id = reservation_info[0][0]

            # Insert Food Order if Selected
            selected_food = menu_var.get()
            quantity = quantity_entry.get().strip()

            if selected_food and quantity.isdigit():
                item_id = food_dict[selected_food]  # Get item ID from selection
                execute_query(
                    """INSERT INTO Orders (reservation_id, item_id, quantity)
                       VALUES (?, ?, ?)""",
                    (reservation_id, item_id, int(quantity))
                )

                messagebox.showinfo(
                    "Booking & Order Confirmed",
                    f"✅ Table Reserved (Table {next_table_number}) for {reservation_time}.\n"
                    f"✅ Food Ordered: {selected_food} (x{quantity})\n"
                    f"Please contact the crew to confirm availability."
                )
            else:
                messagebox.showinfo(
                    "Booking Confirmed",
                    f"✅ Table Reserved (Table {next_table_number}) for {reservation_time}.\n"
                    f"Please contact the crew to confirm availability."
                )

        tk.Button(window, text="📌 Confirm Table & Order", command=confirm_booking,
                  font=("Arial", 12), bg="#34495E", fg="white").pack(pady=10)

    tk.Button(window, text="🔍 Proceed", command=fetch_booking,
              font=("Arial", 12), bg="#34495E", fg="white").pack(pady=10)

def view_staff():
    staff_window = create_window("Meet the Crew", "600x400")

    tk.Label(staff_window, text="Meet Our Staff", font=("Arial", 16, "bold")).pack(pady=10)

    staff_listbox = tk.Listbox(staff_window, height=10, width=50)
    staff_listbox.pack(pady=10)

    staff_members = execute_query("SELECT name, role, phone FROM Staff", fetch=True)

    if not staff_members:
        staff_listbox.insert(tk.END, "No staff members found.")
        return

    for staff in staff_members:
        staff_listbox.insert(tk.END, f"{staff[0]} - {staff[1]} - 📞 {staff[2]}")

    def call_staff():
        selected = staff_listbox.curselection()
        if not selected:
            messagebox.showerror("Error", "Select a staff member to contact.")
            return

        staff_name = staff_members[selected[0]][0]
        phone = staff_members[selected[0]][2]

        messagebox.showinfo("Contacting Staff", f"Calling {staff_name} at {phone}...")

    tk.Button(staff_window, text="Call Staff", command=call_staff, font=("Arial", 12),
              bg="#34495E", fg="white").pack(pady=10)


# Main GUI window
def run_app():
    global root
    root = tk.Tk()
    root.title("🚢 Tourist Boat Booking System")
    root.geometry("800x600")  # Set initial size
    root.state("zoomed")  # Fullscreen

    # Load and set background image
    bg_image = Image.open("images/main.jpg")  # Ensure this file exists
    bg_image = bg_image.resize((root.winfo_screenwidth(), root.winfo_screenheight()), Image.LANCZOS)
    bg_photo = ImageTk.PhotoImage(bg_image)

    bg_label = tk.Label(root, image=bg_photo)
    bg_label.image = bg_photo  # Keep reference
    bg_label.place(relwidth=1, relheight=1)

    # Header
    header = tk.Label(root, text="🚢 Tourist Boat System", font=("Arial", 24, "bold"), bg="#2C3E50", fg="white", pady=15)
    header.pack(fill="x")

    # Create a Frame for buttons
    button_frame = tk.Frame(root, bg="#EAEAEA", bd=2, relief="ridge")
    button_frame.place(relx=0.5, rely=0.5, anchor="center")  # Center it

    buttons = [
        ("➕ Add Booking", add_booking),
        ("➕ Book Cabin", book_cabin),
        ("📌 View All Bookings", view_all_bookings),
        ("🔍 Find Booking", find_bookings),
        ("🔍 Search Tours", search_tours),
        ("🍽️ Book your meal", book_table_and_order_food),  # 🆕 New Feature: Restaurant Ordering System
        ("👤 View Customers", view_customers),  # 🆕 New Feature: View Customer Profiles
        ("🛳️ Meet the Crew", view_staff),  # 🆕 New Feature: See Staff & Contact Them
        ("✏️ Modify Booking", modify_booking),
        ("🚫 Cancel Booking", cancel_booking),
    ]

    for text, command in buttons:
        tk.Button(button_frame, text=text, command=command, font=("Arial", 14, "bold"),
                  bg="#34495E", fg="white", activebackground="#BDC3C7", width=25).pack(pady=8)

    exit_button = tk.Button(root, text="❌ Exit", command=root.quit, font=("Arial", 16, "bold"),
                            bg="#C0392B", fg="white", activebackground="#A93226", width=25)
    exit_button.pack(pady=20)

    root.mainloop()
