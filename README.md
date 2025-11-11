# Vehicle Service Management System

This is a final project for a **Database Management Systems (DBMS)** course. It is a full-stack web application that allows a vehicle service garage to manage **customers**, **vehicles**, **mechanics**, and **service requests**.

---

## 🚗 Features

- **Service Requests:** Create, update (with cost, status, and payment), and view all service jobs.
- **Customers:** Add, search, and delete customers.
- **Vehicles:** Add new vehicles linked to specific customers.
- **Mechanics:** Manage a list of mechanics and their specializations.
- **Database:** Uses **PostgreSQL** as the backend SQL database.

---

## 🧰 Tech Stack

- **Frontend:** HTML, Tailwind CSS, JavaScript (using `fetch` for API calls)
- **Backend:** Python (using Flask)
- **Database:** PostgreSQL (managed with `psycopg2-binary`)

---

## ⚙️ How to Run This Project

### 1️⃣ Database Setup

1. Ensure you have **PostgreSQL** installed and running (e.g., via pgAdmin 4).
2. Create a new database named **`vehicle_service_db`**.
3. (Not included in the repo) You will need a **`database.sql`** script to create the tables:
   - `customers`
   - `vehicles`
   - `mechanics`
   - `service_requests`

---

### 2️⃣ Backend Setup

1. Make sure you have **Python** installed.
2. Install the required libraries:

   ```bash
   pip install Flask flask-cors psycopg2-binary
   ```

3. **IMPORTANT:** Open the **`app.py`** file and update the **DATABASE CONFIGURATION** section (lines 9–12) with your PostgreSQL **username** and **password**.
4. Run the server from your terminal:

   ```bash
   python app.py
   ```

---

### 3️⃣ Frontend Setup

1. With the backend server running, simply open the **`index.html`** file in any modern web browser.
2. The application will connect to the server at:

   ```bash
   http://127.0.0.1:5000
   ```

   and be ready to use.

---

## 📘 Notes

- Make sure your PostgreSQL service is **running** before starting the backend.
- Keep both frontend and backend in the same project directory if using relative paths for API calls.
- You can modify frontend scripts to match your API endpoints if needed.

---

## 👨‍💻 Contributors

This project is part of a DBMS course and built for educational purposes.
