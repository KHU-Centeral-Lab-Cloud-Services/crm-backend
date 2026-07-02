import json
from http.server import HTTPServer, BaseHTTPRequestHandler

data_store = [
    {
        "id": 1,
        "content": {
            "form_id": "user_registration_001",
            "fields": [
                {
                    "id": "field_unique_id_1",
                    "name": "user_email",
                    "label": "Email Address",
                    "type": "email",
                    "placeholder": "example@domain.com",
                    "default_value": "",
                    "required": True,
                    "validation": {"min_length": 5, "max_length": 100, "regex": None}
                },
                {
                    "id": "field_unique_id_2",
                    "name": "age",
                    "label": "Your Age",
                    "type": "number",
                    "placeholder": "Enter age",
                    "default_value": 18,
                    "required": True,
                    "validation": {"min_value": 13, "max_value": 99, "regex": None}
                },
                {
                    "id": "field_unique_id_3",
                    "name": "bio",
                    "label": "Short Bio",
                    "type": "textarea",
                    "placeholder": "Tell us about yourself...",
                    "default_value": "Hello!",
                    "required": False,
                    "validation": {"min_length": 10, "max_length": 500, "regex": None}
                },
                {
                    "id": "field_unique_id_4",
                    "name": "gender",
                    "label": "Gender",
                    "type": "radio",
                    "options": [
                        {"label": "Male", "value": "m"},
                        {"label": "Female", "value": "f"},
                        {"label": "Other", "value": "o"}
                    ],
                    "required": True,
                    "validation": None
                }
            ]
        }
    },
    {
        "id": 2,
        "content": {
            "form_id": "inventory_check_002",
            "fields": [
                {
                    "id": "fld_991",
                    "name": "product_code",
                    "label": "Product SKU Code",
                    "type": "text",
                    "placeholder": "e.g., ABC-12345",
                    "default_value": "",
                    "required": True,
                    "validation": {
                        "min_length": 8, 
                        "max_length": 12, 
                        "regex": "^[A-Z]{3}-\\d{5}$"
                    }
                },
                {
                    "id": "fld_992",
                    "name": "stock_quantity",
                    "label": "Initial Stock",
                    "type": "number",
                    "placeholder": "0",
                    "default_value": 0,
                    "required": True,
                    "validation": {"min_value": 0, "max_value": 10000, "regex": None}
                }
            ]
        }
    }
]

class SimpleRESTHandler(BaseHTTPRequestHandler):
    
    def send_json_response(self, status_code, data):
        """Helper to centralize response logic and CORS headers."""
        self.send_response(status_code)
        self.send_header("Content-Type", "application/json")
        # CORS configuration for Frontend integration
        self.send_header("Access-Control-Allow-Origin", "*")
        self.send_header("Access-Control-Allow-Methods", "GET, POST, OPTIONS")
        self.send_header("Access-Control-Allow-Headers", "Content-Type")
        self.end_headers()
        self.wfile.write(json.dumps(data).encode("utf-8"))

    def do_OPTIONS(self):
        """Handle CORS preflight requests."""
        self.send_json_response(200, {"status": "ok"})

    def do_GET(self):
        """Routing for GET requests."""
        if self.path == "/form/1":
            self.send_json_response(200, data_store[0])
            
        elif self.path == "/form/2":
            self.send_json_response(200, data_store[1])
            
        elif self.path.startswith("/form/custom/"):
            try:
                target_id = int(self.path.split("/")[-1])
                item = next((item for item in data_store if item["id"] == target_id), None)
                if item:
                    self.send_json_response(200, item)
                else:
                    self.send_json_response(404, {"error": "Form not found"})
            except (ValueError, IndexError):
                self.send_json_response(400, {"error": "Invalid ID format"})
        else:
            self.send_json_response(404, {"error": "Endpoint not found"})

    def do_POST(self):
        """Routing for POST requests."""
        if self.path == "/form/new":
            try:
                content_length = int(self.headers.get('Content-Length', 0))
                post_data = self.rfile.read(content_length)
                new_data = json.loads(post_data.decode("utf-8"))
                
                # Generate next ID based on current store
                new_id = data_store[-1]["id"] + 1 if data_store else 1
                
                new_entry = {
                    "id": new_id,
                    "name": new_data.get("name", "Untitled"),
                    "content": new_data.get("content", {})
                }
                
                data_store.append(new_entry)
                self.send_json_response(201, new_entry)
                
            except json.JSONDecodeError:
                self.send_json_response(400, {"error": "Invalid JSON payload"})
            except Exception as e:
                self.send_json_response(500, {"error": str(e)})
        else:
            self.send_json_response(404, {"error": "Endpoint not found"})

def run(port=8000):
    server_address = ('', port)
    httpd = HTTPServer(server_address, SimpleRESTHandler)
    print(f"🚀 Mock Server running on http://localhost:{port}")
    print("Endpoints:")
    print("  GET  /form/1          -> Full Sample 1")
    print("  GET  /form/2          -> Full Sample 2")
    print("  POST /form/new        -> Create new form")
    print("  GET  /form/custom/<id> -> Retrieve created form")
    print("-" * 40)
    try:
        httpd.serve_forever()
    except KeyboardInterrupt:
        print("\nStopping server...")
        httpd.server_close()

if __name__ == "__main__":
    run()
