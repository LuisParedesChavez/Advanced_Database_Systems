# Advance Database Systems — Semester 2 Assessment

A Java-based application developed as part of the **Advanced Database Systems** module in Semester 2 / second year.  
Implements database connectivity, queries, and basic CRUD operations.

---

## Overview
This project demonstrates:
- Database connection handling
- Executing SQL queries from Java
- Structured Java code with clear separation of concerns
- GUI/console interaction (depending on the version)

---

## Requirements
- **Java JDK 17+**
- **IntelliJ IDEA** (recommended)
- **SQLite JDBC Driver** (`sqlite-jdbc-<version>.jar`)
- SQLite database file (if provided)

---

## Setup & Run

### 1) Open in IntelliJ
1. Clone or download the project.
2. Open the folder in IntelliJ IDEA.
3. Ensure Project SDK is set to your installed JDK.
4. Add the SQLite JDBC jar to the project libraries.

### 2) Configure Database
- Place the database file in the expected directory (check the code for the path in the connection string).
- Update the connection string in the code if needed.

### 3) Run the Application
- Locate the main class (e.g., `Main.java`).
- Right-click → **Run**.

---

## Database Notes
- The `.db` file contains the schema and data used for the assessment.
- You can use [DB Browser for SQLite](https://sqlitebrowser.org/) to explore or modify the data.

---

## Assessment Context
This was my **first semester assessment** for Advanced Database Systems, aimed at demonstrating fundamental database integration skills in Java.

---

## License
This code was created for academic purposes and is not licensed for commercial use.
