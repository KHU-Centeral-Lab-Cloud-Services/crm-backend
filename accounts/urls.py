from django.urls import path

from accounts.views import LoginView, UserInfoView, SignupView

urlpatterns = [
    path("auth/login", LoginView.as_view(), name="login"),
    path("auth/register", SignupView.as_view(), name="signup"),
    path("user", UserInfoView.as_view(), name="user-info"),

]
