import secrets

from django.core.mail import send_mail
from django.shortcuts import get_object_or_404
from django.urls import reverse
from rest_framework import generics, status
from rest_framework.permissions import AllowAny, IsAuthenticated
from rest_framework.response import Response
from rest_framework.views import APIView
from rest_framework_simplejwt.exceptions import TokenError
from rest_framework_simplejwt.tokens import RefreshToken

from django.conf import settings
from users.models import User
from users.serializers import (
    UserRegisterSerializer,
    PasswordResetRequestSerializer,
    PasswordResetConfirmSerializer,
)


class UserCreateAPIView(generics.CreateAPIView):
    queryset = User.objects.all()
    serializer_class = UserRegisterSerializer
    permission_classes = [AllowAny]

    def perform_create(self, serializer):
        user = serializer.save()
        token = secrets.token_hex(16)
        user.token = token
        user.save()

        relative_url = reverse("users:email-confirm", kwargs={"token": token})
        url = self.request.build_absolute_uri(relative_url)

        send_mail(
            subject="Подтверждение почты",
            message=f"Здравствуйте. Вы зарегистрировались на сайте Habit Tracker (Трекер привычек). "
            f"Для подтверждения регистрации, перейдите по ссылке {url}",
            from_email=settings.DEFAULT_FROM_EMAIL,
            recipient_list=[user.email],
        )


class EmailVerificationAPIView(APIView):
    permission_classes = [AllowAny]

    def get(self, request, token):
        user = get_object_or_404(User, token=token)
        user.is_active = True
        user.token = None  # Очищаем токен после использования
        user.save()
        return Response(
            {"detail": "Почта успешно подтверждена. Теперь вы можете войти."},
            status=status.HTTP_200_OK,
        )


class CustomLogoutAPIView(APIView):
    permission_classes = [IsAuthenticated]

    def post(self, request):
        try:
            refresh_token = request.data["refresh"]
            token = RefreshToken(refresh_token)
            token.blacklist()
            return Response(
                {"detail": "Вы успешно вышли из системы."},
                status=status.HTTP_205_RESET_CONTENT,
            )
        except TokenError:
            return Response(
                {"detail": "Неверный или отсутствующий refresh-токен."},
                status=status.HTTP_400_BAD_REQUEST,
            )


class CustomPasswordResetAPIView(APIView):
    permission_classes = [AllowAny]

    def post(self, request):
        serializer = PasswordResetRequestSerializer(data=request.data)
        serializer.is_valid(raise_exception=True)
        serializer.save(request=request)
        return Response(
            {"detail": "Инструкции по сбросу пароля отправлены на ваш email."},
            status=status.HTTP_200_OK,
        )


class CustomPasswordResetConfirmAPIView(APIView):
    permission_classes = [AllowAny]

    def post(self, request):
        serializer = PasswordResetConfirmSerializer(data=request.data)
        serializer.is_valid(raise_exception=True)
        serializer.save()
        return Response(
            {"detail": "Пароль успешно изменен."},
            status=status.HTTP_200_OK,
        )
