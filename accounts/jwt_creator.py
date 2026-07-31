from django.conf import settings
import jwt

def create_access_token(user):
    payload = {
        "userId": user.pk,
    }

    return jwt.encode(
        payload,
        settings.JWT_SECRET_KEY,
        algorithm="HS256",
    )

