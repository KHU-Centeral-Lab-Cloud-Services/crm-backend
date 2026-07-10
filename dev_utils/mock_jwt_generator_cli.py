import os
import re
from http.server import BaseHTTPRequestHandler, HTTPServer
import json
import jwt
from dotenv import load_dotenv

load_dotenv()
SECRET = os.environ.get("JWT_SECRET_KEY")

user_id = int(input("Enter User ID:"))
payload = {
    "userId": user_id,
}

token = jwt.encode(
    payload,
    SECRET,
    algorithm="HS256",
)

print(token)
