from django.urls import path
from rest_framework_simplejwt.views import TokenObtainPairView, TokenRefreshView

from users.apps import UsersConfig
from users.views import (
    UserCreateAPIView,
    EmailVerificationAPIView,
    CustomLogoutAPIView,
    CustomPasswordResetAPIView,
    CustomPasswordResetConfirmAPIView,
)

app_name = UsersConfig.name

urlpatterns = [
    path("register/", UserCreateAPIView.as_view(), name="register"),
    path(
        "email-confirm/<str:token>/",
        EmailVerificationAPIView.as_view(),
        name="email-confirm",
    ),
    path("login/", TokenObtainPairView.as_view(), name="login"),
    path("token/refresh/", TokenRefreshView.as_view(), name="token_refresh"),
    path("logout/", CustomLogoutAPIView.as_view(), name="logout"),
    path(
        "password-reset/", CustomPasswordResetAPIView.as_view(), name="password_reset"
    ),
    path(
        "password-reset-confirm/",
        CustomPasswordResetConfirmAPIView.as_view(),
        name="password_reset_confirm",
    ),
]
