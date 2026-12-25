from rest_framework import serializers

from apps.accounts import services
from apps.accounts.models import User


class RegisterSerializer(serializers.Serializer):
    email = serializers.EmailField(max_length=254)
    password = serializers.CharField(max_length=128, write_only=True, trim_whitespace=False)
    full_name = serializers.CharField(min_length=3, max_length=100)


class TokenSerializer(serializers.Serializer):
    token = serializers.CharField(max_length=128)


class EmailSerializer(serializers.Serializer):
    email = serializers.EmailField(max_length=254)


class LoginSerializer(serializers.Serializer):
    email = serializers.EmailField(max_length=254)
    password = serializers.CharField(max_length=128, write_only=True, trim_whitespace=False)


class PasswordResetConfirmSerializer(serializers.Serializer):
    token = serializers.CharField(max_length=128)
    password = serializers.CharField(max_length=128, write_only=True, trim_whitespace=False)


class OTPCodeSerializer(serializers.Serializer):
    code = serializers.CharField(max_length=32)


class OTPRequiredSerializer(serializers.Serializer):
    otp_required = serializers.BooleanField()


class OTPSetupSerializer(serializers.Serializer):
    otpauth_url = serializers.CharField()
    secret = serializers.CharField()
    qr_svg = serializers.CharField(help_text="QR code as an SVG data URI")


class RecoveryCodesSerializer(serializers.Serializer):
    recovery_codes = serializers.ListField(child=serializers.CharField())


class AccountSerializer(serializers.ModelSerializer):
    class Meta:
        model = User
        fields = ["id", "email", "email_verified", "status"]
        read_only_fields = fields


class MeSerializer(serializers.ModelSerializer):
    """The signed-in user as the SPA sees it (AUTH-03)."""

    otp_enabled = serializers.SerializerMethodField()
    permissions = serializers.SerializerMethodField()

    class Meta:
        model = User
        fields = ["id", "email", "status", "email_verified", "otp_enabled", "permissions"]
        read_only_fields = fields

    def get_otp_enabled(self, user: User) -> bool:
        return services.otp_enabled(user)

    def get_permissions(self, user: User) -> list[str]:
        return sorted(services.effective_permissions(user))
