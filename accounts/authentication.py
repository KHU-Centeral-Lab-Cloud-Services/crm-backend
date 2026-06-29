import jwt

from django.conf import settings
from django.contrib.auth import get_user_model

from rest_framework.authentication import BaseAuthentication
from rest_framework.exceptions import AuthenticationFailed


User = get_user_model()


class SharedJWTAuthentication(BaseAuthentication):

    def authenticate(self, request):

        header = request.headers.get("Authorization")

        if not header:
            return None

        try:
            scheme, token = header.split()

        except ValueError:
            raise AuthenticationFailed(
                "Invalid Authorization header"
            )

        if scheme.lower() != "bearer":
            return None

        try:

            payload = jwt.decode(
                token,
                settings.JWT_SECRET_KEY,
                algorithms=["HS256"]
            )

        except jwt.InvalidTokenError:
            raise AuthenticationFailed(
                "Invalid token"
            )

        user_id = payload.get("userId")

        if not user_id:
            raise AuthenticationFailed(
                "Missing userId claim"
            )

        try:
            user = User.objects.get(pk=user_id)

        except User.DoesNotExist:
            raise AuthenticationFailed(
                "User not found"
            )

        return user, token