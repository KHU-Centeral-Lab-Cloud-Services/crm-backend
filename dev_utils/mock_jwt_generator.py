import os
import re
from http.server import BaseHTTPRequestHandler, HTTPServer
import json
import jwt
from dotenv import load_dotenv

load_dotenv()
SECRET = os.environ.get("JWT_SECRET_KEY")

# TODO: this whole JWT generation is not good. there is no expiration, there is no refresh token,
#  there is no secure-httponly cookie preservation. this needs to change mostly on the Accounting API but some
#  changes also impact here too
class Handler(BaseHTTPRequestHandler):
    def do_GET(self):
        match = re.fullmatch(r"/token/(\d+)", self.path)

        if match:
            user_id = int(match.group(1))

            payload = {
                "userId": user_id,
            }

            token = jwt.encode(
                payload,
                SECRET,
                algorithm="HS256",
            )

            response = {
                "access_token": token,
            }

            body = json.dumps(response).encode()

            self.send_response(200)
            self.send_header("Content-Type", "application/json")
            self.send_header("Content-Length", str(len(body)))
            self.end_headers()
            self.wfile.write(body)
            return

        self.send_response(404)
        self.end_headers()


if __name__ == "__main__":
    print("Mock Accounting API running at http://localhost:8001")
    HTTPServer(("localhost", 8001), Handler).serve_forever()