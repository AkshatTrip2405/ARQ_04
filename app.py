import psycopg2
from flask import Flask, jsonify, request
from flask_cors import CORS

# --- DATABASE CONFIGURATION ---
# !!! IMPORTANT: Update these values to match your pgAdmin setup !!!
DB_NAME = "vehicle_service_db"  # The database you created in pgAdmin
DB_USER = "postgres"            # Your PostgreSQL username (often 'postgres')
DB_PASS = "your_password"       # Your PostgreSQL password
DB_HOST = "localhost"           # 'localhost' if running on your PC
DB_PORT = "5432"                # Default port for PostgreSQL

# Function to connect to the database
def get_db_connection():
    conn = psycopg2.connect(
        dbname=DB_NAME,
        user=DB_USER,
        password=DB_PASS,
        host=DB_HOST,
        port=DB_PORT
    )
    return conn

# Initialize Flask app
app = Flask(__name__)
# Enable CORS to allow your HTML file to make requests to this server
CORS(app)

# Helper function to convert query results to a list of dictionaries
def query_to_dict(cursor):
    columns = [col[0] for col in cursor.description]
    return [dict(zip(columns, row)) for row in cursor.fetchall()]

# --- API ROUTES ---

# === CUSTOMERS ===
@app.route('/api/customers', methods=['GET', 'POST'])
def handle_customers():
    conn = get_db_connection()
    cursor = conn.cursor()
    
    if request.method == 'POST':
        data = request.json
        cursor.execute(
            "INSERT INTO customers (name, phone) VALUES (%s, %s) RETURNING customer_id",
            (data['name'], data['phone'])
        )
        new_id = cursor.fetchone()[0]
        conn.commit()
        cursor.close()
        conn.close()
        return jsonify({"message": "Customer added", "customer_id": new_id}), 201
    
    # GET request
    search_term = request.args.get('search', '') # Get search term, default to empty string

    if search_term:
        # We have a search term. Use ILIKE for case-insensitive partial matching.
        sql_query = "SELECT * FROM customers WHERE name ILIKE %s ORDER BY name"
        search_pattern = f"%{search_term}%"
        cursor.execute(sql_query, (search_pattern,))
    else:
        # No search term, fetch all.
        sql_query = "SELECT * FROM customers ORDER BY name"
        cursor.execute(sql_query)
    
    customers = query_to_dict(cursor)
    cursor.close()
    conn.close()
    return jsonify(customers)

@app.route('/api/customers/<int:customer_id>', methods=['DELETE'])
def handle_customer(customer_id):
    conn = get_db_connection()
    cursor = conn.cursor()
    cursor.execute("DELETE FROM customers WHERE customer_id = %s", (customer_id,))
    conn.commit()
    cursor.close()
    conn.close()
    return jsonify({"message": "Customer deleted"})

# === VEHICLES ===
@app.route('/api/vehicles', methods=['GET', 'POST'])
def handle_vehicles():
    conn = get_db_connection()
    cursor = conn.cursor()
    
    if request.method == 'POST':
        data = request.json
        cursor.execute(
            "INSERT INTO vehicles (customer_id, make, model, year) VALUES (%s, %s, %s, %s) RETURNING vehicle_id",
            (data['customer_id'], data['make'], data['model'], data['year'])
        )
        new_id = cursor.fetchone()[0]
        conn.commit()
        cursor.close()
        conn.close()
        return jsonify({"message": "Vehicle added", "vehicle_id": new_id}), 201
    
    # GET request: Join with customers to get owner name
    cursor.execute(
        "SELECT v.*, c.name AS customer_name FROM vehicles v "
        "JOIN customers c ON v.customer_id = c.customer_id "
        "ORDER BY v.make, v.model"
    )
    vehicles = query_to_dict(cursor)
    cursor.close()
    conn.close()
    return jsonify(vehicles)

@app.route('/api/vehicles/<int:vehicle_id>', methods=['DELETE'])
def handle_vehicle(vehicle_id):
    conn = get_db_connection()
    cursor = conn.cursor()
    cursor.execute("DELETE FROM vehicles WHERE vehicle_id = %s", (vehicle_id,))
    conn.commit()
    cursor.close()
    conn.close()
    return jsonify({"message": "Vehicle deleted"})

# === MECHANICS ===
@app.route('/api/mechanics', methods=['GET', 'POST'])
def handle_mechanics():
    conn = get_db_connection()
    cursor = conn.cursor()
    
    if request.method == 'POST':
        data = request.json
        cursor.execute(
            "INSERT INTO mechanics (name, specialization) VALUES (%s, %s) RETURNING mechanic_id",
            (data['name'], data['specialization'])
        )
        new_id = cursor.fetchone()[0]
        conn.commit()
        cursor.close()
        conn.close()
        return jsonify({"message": "Mechanic added", "mechanic_id": new_id}), 201
    
    # GET request
    cursor.execute("SELECT * FROM mechanics ORDER BY name")
    mechanics = query_to_dict(cursor)
    cursor.close()
    conn.close()
    return jsonify(mechanics)

@app.route('/api/mechanics/<int:mechanic_id>', methods=['DELETE'])
def handle_mechanic(mechanic_id):
    conn = get_db_connection()
    cursor = conn.cursor()
    cursor.execute("DELETE FROM mechanics WHERE mechanic_id = %s", (mechanic_id,))
    conn.commit()
    cursor.close()
    conn.close()
    return jsonify({"message": "Mechanic deleted"})

# === SERVICE REQUESTS ===
@app.route('/api/servicerequests', methods=['GET', 'POST'])
def handle_service_requests():
    conn = get_db_connection()
    cursor = conn.cursor()
    
    if request.method == 'POST':
        data = request.json
        # Handle optional mechanic_id
        mechanic_id = data.get('mechanic_id')
        if not mechanic_id: # Handle empty string from form
            mechanic_id = None 

        cursor.execute(
            """
            INSERT INTO service_requests (customer_id, vehicle_id, mechanic_id, description, scheduled_date, status) 
            VALUES (%s, %s, %s, %s, %s, %s) RETURNING request_id
            """,
            (data['customer_id'], data['vehicle_id'], mechanic_id, data['description'], data['scheduled_date'], 'Pending')
        )
        new_id = cursor.fetchone()[0]
        conn.commit()
        cursor.close()
        conn.close()
        return jsonify({"message": "Service request added", "request_id": new_id}), 201
    
    # GET request: Join all tables to get names
    query = """
    SELECT 
        sr.*,
        c.name AS customer_name,
        v.make, v.model, v.year,
        m.name AS mechanic_name
    FROM service_requests sr
    JOIN customers c ON sr.customer_id = c.customer_id
    JOIN vehicles v ON sr.vehicle_id = v.vehicle_id
    LEFT JOIN mechanics m ON sr.mechanic_id = m.mechanic_id
    ORDER BY sr.scheduled_date
    """
    cursor.execute(query)
    requests = query_to_dict(cursor)
    cursor.close()
    conn.close()
    return jsonify(requests)

@app.route('/api/servicerequests/<int:request_id>', methods=['PUT', 'DELETE'])
def handle_service_request(request_id):
    conn = get_db_connection()
    cursor = conn.cursor()

    if request.method == 'DELETE':
        # You might want to disable this or make it "archive" instead
        cursor.execute("DELETE FROM service_requests WHERE request_id = %s", (request_id,))
        conn.commit()
        message = "Request deleted"

    elif request.method == 'PUT':
        data = request.json
        mechanic_id = data.get('mechanic_id')
        if not mechanic_id:
            mechanic_id = None

        cursor.execute(
            """
            UPDATE service_requests
            SET 
                customer_id = %s, 
                vehicle_id = %s, 
                mechanic_id = %s, 
                description = %s, 
                scheduled_date = %s, 
                status = %s, 
                cost = %s, 
                is_paid = %s
            WHERE request_id = %s
            """,
            (
                data['customer_id'], data['vehicle_id'], mechanic_id, 
                data['description'], data['scheduled_date'], data['status'],
                data['cost'], data['is_paid'], request_id
            )
        )
        conn.commit()
        message = "Request updated"

    cursor.close()
    conn.close()
    return jsonify({"message": message})


# Run the app
if __name__ == '__main__':
    # Use 127.0.0.1 (localhost) and port 5000
    app.run(host='127.0.0.1', port=5000, debug=True)