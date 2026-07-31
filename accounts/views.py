from rest_framework import status
from rest_framework.permissions import IsAuthenticated, AllowAny
from rest_framework.response import Response
from rest_framework.views import APIView

from accounts.jwt_creator import create_access_token
from .serializers import LoginSerializer, UserInfoSerializer, SignupSerializer
from .services import register_user


class LoginView(APIView):
    permission_classes = []
    authentication_classes = []

    def post(self, request):
        serializer = LoginSerializer(data=request.data)
        serializer.is_valid(raise_exception=True)

        user = serializer.validated_data["user"]

        token = create_access_token(user)

        return Response(
            {
                "message": "درخواست با موفقیت انجام شد",
                "data": {
                    "token": token
                }
            },
            status=status.HTTP_200_OK,
        )


class UserInfoView(APIView):
    permission_classes = [IsAuthenticated]

    def get(self, request):
        serializer = UserInfoSerializer(request.user)

        return Response({
            "message": "درخواست با موفقیت انجام شد",
            "data": serializer.data,
        })


class SignupView(APIView):
    authentication_classes = []
    permission_classes = [AllowAny]

    def post(self, request):
        serializer = SignupSerializer(data=request.data)
        serializer.is_valid(raise_exception=True)

        user = register_user(serializer.validated_data)

        token = create_access_token(user)

        return Response(
            {
                "message": "درخواست با موفقیت انجام شد",
                "data": {
                    "token": token,
                },
            },
            status=status.HTTP_201_CREATED,
        )
