from django.contrib.auth.forms import PasswordResetForm, SetPasswordForm
from django.contrib.auth.tokens import default_token_generator
from django.utils.encoding import force_str
from django.utils.http import urlsafe_base64_decode
from rest_framework import serializers
from users.models import User


class UserRegisterSerializer(serializers.ModelSerializer):
    password = serializers.CharField(write_only=True, min_length=8)

    class Meta:
        model = User
        fields = "__all__"

    def create(self, validated_data):
        # Используем create_user для корректного хеширования пароля
        user = User.objects.create_user(
            email=validated_data["email"],
            password=validated_data["password"],
            is_active=False,
        )
        return user


class PasswordResetRequestSerializer(serializers.Serializer):
    email = serializers.EmailField()

    def validate(self, attrs):
        reset_form = PasswordResetForm(data={"email": attrs["email"]})
        if not reset_form.is_valid():
            raise serializers.ValidationError({"email": "Ошибка валидации email."})
        attrs["reset_form"] = reset_form
        return attrs

    def save(self, request):
        # Используем встроенную логику Django для генерации uid/token и отправки письма
        reset_form = self.validated_data["reset_form"]
        reset_form.save(
            request=request,
            use_https=request.is_secure(),
            email_template_name="users/password_reset_email.html",
        )


class PasswordResetConfirmSerializer(serializers.Serializer):
    uid = serializers.CharField()
    token = serializers.CharField()
    new_password1 = serializers.CharField(write_only=True, min_length=8)
    new_password2 = serializers.CharField(write_only=True, min_length=8)

    def validate(self, attrs):
        try:
            uid = force_str(urlsafe_base64_decode(attrs["uid"]))
            user = User.objects.get(pk=uid)
        except TypeError, ValueError, OverflowError, User.DoesNotExist:
            raise serializers.ValidationError(
                {"uid": "Неверный идентификатор пользователя."}
            )

        if not default_token_generator.check_token(user, attrs["token"]):
            raise serializers.ValidationError(
                {"token": "Неверный или устаревший токен."}
            )

        set_password_form = SetPasswordForm(user=user, data=attrs)
        if not set_password_form.is_valid():
            raise serializers.ValidationError(set_password_form.errors)
        attrs["set_password_form"] = set_password_form

        return attrs

    def save(self):
        set_password_form = self.validated_data["set_password_form"]
        return set_password_form.save()
