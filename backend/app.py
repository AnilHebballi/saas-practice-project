
from http.server import BaseHTTPRequestHandler, HTTPServer
import json
import os
import mysql.connector


def get_connection():
    return mysql.connector.connect(
        host=os.getenv("DB_HOST", "database"),
        port=int(os.getenv("DB_PORT", "3306")),
        database=os.getenv("DB_NAME", "saasdb"),
        user=os.getenv("DB_USER", "saasuser"),
        password=os.getenv("DB_PASSWORD")
    )


def initialize_database():
    connection = get_connection()
    cursor = connection.cursor()

    cursor.execute("""
        CREATE TABLE IF NOT EXISTS customers (
            id INT AUTO_INCREMENT PRIMARY KEY,
            name VARCHAR(100) NOT NULL,
            email VARCHAR(150) NOT NULL
        )
    """)

    connection.commit()
    cursor.close()
    connection.close()


class SaaSHandler(BaseHTTPRequestHandler):

    def send_json(self, status, data):
        self.send_response(status)
        self.send_header("Content-Type", "application/json")
        self.end_headers()
        self.wfile.write(json.dumps(data).encode())

    def do_GET(self):

        if self.path == "/api/version":
            self.send_json(200, {
                "application": "My SaaS Platform",
                "version": os.getenv("APP_VERSION", "unknown")
            })

        elif self.path == "/api/health":
            self.send_json(200, {
                "status": "healthy",
                "application": "My SaaS Platform"
            })

        elif self.path == "/api/customers":
            connection = get_connection()
            cursor = connection.cursor(dictionary=True)

            cursor.execute("SELECT * FROM customers")
            customers = cursor.fetchall()

            cursor.close()
            connection.close()

            self.send_json(200, customers)

        else:
            self.send_json(404, {"error": "Not found"})

    def do_POST(self):

        if self.path == "/api/customers":
            length = int(self.headers.get("Content-Length", 0))
            data = json.loads(self.rfile.read(length))

            name = data.get("name")
            email = data.get("email")

            if not name or not email:
                self.send_json(400, {
                    "error": "Name and email are required"
                })
                return

            connection = get_connection()
            cursor = connection.cursor()

            cursor.execute(
                "INSERT INTO customers (name, email) VALUES (%s, %s)",
                (name, email)
            )

            connection.commit()
            customer_id = cursor.lastrowid

            cursor.close()
            connection.close()

            self.send_json(201, {
                "message": "Customer created",
                "id": customer_id,
                "name": name,
                "email": email
            })

        else:
            self.send_json(404, {"error": "Not found"})


initialize_database()

server = HTTPServer(("0.0.0.0", 8000), SaaSHandler)

print("SaaS backend running on port 8000")

server.serve_forever()
