from django.core.exceptions import ValidationError as DjangoValidationError
from drf_spectacular.utils import extend_schema
from rest_framework import status
from rest_framework.exceptions import ValidationError
from rest_framework.permissions import AllowAny
from rest_framework.request import Request
from rest_framework.response import Response
from rest_framework.views import APIView

from apps.accounts import services
from apps.accounts.tokens import ExpiredToken, InvalidToken
from apps.common.exceptions import Conflict, UnprocessableEntity
from apps.common.throttles import RegisterThrottle

from .serializers import AccountSerializer, EmailSerializer, RegisterSerializer, TokenSerializer

ACCOUNT_EXISTS = "An account with this email already exists. Log in or reset your password."
RESEND_PATH = "/api/v1/auth/verify-email/resend"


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
