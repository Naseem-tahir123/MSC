from django.contrib.auth import login, logout
from django.core.exceptions import ValidationError as DjangoValidationError
from django.db import transaction
from django.middleware.csrf import get_token
from django.utils.decorators import method_decorator
from django.views.decorators.csrf import ensure_csrf_cookie
from drf_spectacular.utils import extend_schema
from rest_framework import serializers, status
from rest_framework.exceptions import AuthenticationFailed, ValidationError
from rest_framework.permissions import AllowAny, IsAuthenticated
from rest_framework.request import Request
from rest_framework.response import Response
from rest_framework.views import APIView

from apps.accounts import services
from apps.accounts.tokens import ExpiredToken, InvalidToken
from apps.common.exceptions import Conflict, UnprocessableEntity
from apps.common.throttles import LoginAccountThrottle, LoginIPThrottle, RegisterThrottle

from .serializers import (
    AccountSerializer,
    EmailSerializer,
    LoginSerializer,
    MeSerializer,
    PasswordResetConfirmSerializer,
    RegisterSerializer,
    TokenSerializer,
)

ACCOUNT_EXISTS = "An account with this email already exists. Log in or reset your password."
RESEND_PATH = "/api/v1/auth/verify-email/resend"
BAD_CREDENTIALS = "Email or password incorrect."


class RegisterView(APIView):
    """Create an account and send the verification email (FR-MEM-02, AUTH-04)."""

    permission_classes = [AllowAny]
    throttle_classes = [RegisterThrottle]

    @extend_schema(request=RegisterSerializer, responses={201: AccountSerializer})
    def post(self, request: Request) -> Response:
        serializer = RegisterSerializer(data=request.data)
        serializer.is_valid(raise_exception=True)
        data = serializer.validated_data
        first_name, last_name = services.split_full_name(data["full_name"])
        try:
            user = services.create_user(
                data["email"], data["password"], first_name=first_name, last_name=last_name
            )
        except services.EmailAlreadyRegistered as exc:
            raise Conflict(ACCOUNT_EXISTS, code="account_exists") from exc
        except DjangoValidationError as exc:
            raise ValidationError(exc.message_dict) from exc
        services.send_verification_email(user)
        return Response(AccountSerializer(user).data, status=status.HTTP_201_CREATED)


class VerifyEmailView(APIView):
    """Consume the emailed verification token (AC-1, AC-2)."""

    permission_classes = [AllowAny]

    @extend_schema(request=TokenSerializer, responses={200: AccountSerializer})
    def post(self, request: Request) -> Response:
        serializer = TokenSerializer(data=request.data)
        serializer.is_valid(raise_exception=True)
        try:
            user = services.verify_email(serializer.validated_data["token"])
        except ExpiredToken as exc:
            raise UnprocessableEntity(
                "This verification link has expired. Request a new one.",
                code="token_expired",
                extra={"resend": RESEND_PATH},
            ) from exc
        except InvalidToken as exc:
            raise UnprocessableEntity(
                "This verification link is invalid or has already been used.",
                code="token_invalid",
                extra={"resend": RESEND_PATH},
            ) from exc
        return Response(AccountSerializer(user).data)


class ResendVerificationView(APIView):
    """Send a new verification link. Always 202 so it does not reveal accounts."""

    permission_classes = [AllowAny]

    @extend_schema(request=EmailSerializer, responses={202: None})
    def post(self, request: Request) -> Response:
        serializer = EmailSerializer(data=request.data)
        serializer.is_valid(raise_exception=True)
        services.resend_verification_email(serializer.validated_data["email"])
        return Response(status=status.HTTP_202_ACCEPTED)


class CsrfTokenSerializer(serializers.Serializer):
    csrf_token = serializers.CharField()


@method_decorator(ensure_csrf_cookie, name="dispatch")
class CsrfView(APIView):
    """Set the CSRF cookie for the SPA; the token is also returned for convenience."""

    permission_classes = [AllowAny]

    @extend_schema(responses={200: CsrfTokenSerializer})
    def get(self, request: Request) -> Response:
        return Response({"csrf_token": get_token(request)})


class LoginView(APIView):
    """Email + password login with lockout (AUTH-01, AC-3, AC-5).

    Mounted with ``transaction.non_atomic_requests`` so failed-attempt counters survive
    the error response.
    """

    permission_classes = [AllowAny]
    throttle_classes = [LoginIPThrottle, LoginAccountThrottle]

    @extend_schema(request=LoginSerializer, responses={200: MeSerializer})
    def post(self, request: Request) -> Response:
        serializer = LoginSerializer(data=request.data)
        serializer.is_valid(raise_exception=True)
        data = serializer.validated_data
        try:
            user = services.authenticate_with_lockout(request, data["email"], data["password"])
        except services.InvalidCredentials as exc:
            raise AuthenticationFailed(BAD_CREDENTIALS, code="invalid_credentials") from exc
        with transaction.atomic():
            login(request, user)  # rotates the session key
        return Response(MeSerializer(user).data)


class LogoutView(APIView):
    """Destroy the session (AUTH-01)."""

    permission_classes = [IsAuthenticated]

    @extend_schema(request=None, responses={204: None})
    def post(self, request: Request) -> Response:
        logout(request)
        return Response(status=status.HTTP_204_NO_CONTENT)


class PasswordResetView(APIView):
    """Email a reset link. Always 202 so it does not reveal accounts."""

    permission_classes = [AllowAny]

    @extend_schema(request=EmailSerializer, responses={202: None})
    def post(self, request: Request) -> Response:
        serializer = EmailSerializer(data=request.data)
        serializer.is_valid(raise_exception=True)
        services.request_password_reset(serializer.validated_data["email"])
        return Response(status=status.HTTP_202_ACCEPTED)


class PasswordResetConfirmView(APIView):
    """Set a new password from the emailed token (AUTH-02)."""

    permission_classes = [AllowAny]

    @extend_schema(request=PasswordResetConfirmSerializer, responses={204: None})
    def post(self, request: Request) -> Response:
        serializer = PasswordResetConfirmSerializer(data=request.data)
        serializer.is_valid(raise_exception=True)
        data = serializer.validated_data
        try:
            services.reset_password(data["token"], data["password"])
        except ExpiredToken as exc:
            raise UnprocessableEntity(
                "This reset link has expired. Request a new one.", code="token_expired"
            ) from exc
        except InvalidToken as exc:
            raise UnprocessableEntity(
                "This reset link is invalid or has already been used.", code="token_invalid"
            ) from exc
        except DjangoValidationError as exc:
            raise ValidationError(exc.message_dict) from exc
        return Response(status=status.HTTP_204_NO_CONTENT)


class MeView(APIView):
    """The current user, status and effective permission codes (AUTH-03)."""

    permission_classes = [IsAuthenticated]

    @extend_schema(responses={200: MeSerializer})
    def get(self, request: Request) -> Response:
        return Response(MeSerializer(request.user).data)
