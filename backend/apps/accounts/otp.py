"""TOTP two-factor authentication with recovery codes (AUTH-05), built on django-otp."""

import base64
from binascii import unhexlify
from io import BytesIO

import qrcode
import qrcode.image.svg
from django.db import transaction
from django_otp.plugins.otp_static.models import StaticDevice, StaticToken
from django_otp.plugins.otp_totp.models import TOTPDevice

from .models import User

RECOVERY_CODE_COUNT = 10
DEVICE_NAME = "default"


class OTPError(Exception):
    """Base for 2FA state errors."""


class AlreadyEnabled(OTPError):
    pass


class NotEnabled(OTPError):
    pass


class NoPendingSetup(OTPError):
    pass


def is_enabled(user: User) -> bool:
    return TOTPDevice.objects.filter(user=user, confirmed=True).exists()


def start_setup(user: User) -> dict[str, str]:
    """Create an unconfirmed TOTP device (replacing any earlier unconfirmed one)."""
    if is_enabled(user):
        raise AlreadyEnabled
    TOTPDevice.objects.filter(user=user, confirmed=False).delete()
    device = TOTPDevice.objects.create(user=user, name=DEVICE_NAME, confirmed=False)
    url = device.config_url
    return {
        "otpauth_url": url,
        "secret": base64.b32encode(unhexlify(device.key)).decode().rstrip("="),
        "qr_svg": _qr_data_uri(url),
    }


def confirm_setup(user: User, code: str) -> list[str] | None:
    """Confirm the pending device with a code. Returns fresh recovery codes, or None if the
    code is wrong."""
    device = TOTPDevice.objects.filter(user=user, confirmed=False).first()
    if device is None:
        raise AlreadyEnabled if is_enabled(user) else NoPendingSetup
    if not device.verify_token(_digits(code)):
        return None
    with transaction.atomic():
        device.confirmed = True
        device.save(update_fields=["confirmed"])
        return _replace_recovery_codes(user)


def disable(user: User, code: str) -> bool:
    """Remove 2FA after checking a current code or a recovery code. False if the code is wrong."""
    if not is_enabled(user):
        raise NotEnabled
    if not verify(user, code):
        return False
    with transaction.atomic():
        TOTPDevice.objects.filter(user=user).delete()
        StaticDevice.objects.filter(user=user).delete()
    return True


def verify(user: User, code: str) -> bool:
    """Accept a TOTP code from the confirmed device, or consume one recovery code.

    django-otp throttles each device after failures and rejects a reused TOTP code.
    """
    totp = TOTPDevice.objects.filter(user=user, confirmed=True).first()
    if totp is not None and _digits(code) and totp.verify_token(_digits(code)):
        return True
    static = StaticDevice.objects.filter(user=user, confirmed=True).first()
    recovery = _recovery(code)
    return bool(static is not None and recovery and static.verify_token(recovery))


def _replace_recovery_codes(user: User) -> list[str]:
    StaticDevice.objects.filter(user=user).delete()
    device = StaticDevice.objects.create(user=user, name="recovery", confirmed=True)
    codes = [StaticToken.random_token() for _ in range(RECOVERY_CODE_COUNT)]
    StaticToken.objects.bulk_create(StaticToken(device=device, token=c) for c in codes)
    return codes


def _digits(code: str) -> str:
    cleaned = "".join(code.split())
    return cleaned if cleaned.isdigit() and len(cleaned) == 6 else ""


def _recovery(code: str) -> str:
    return "".join(code.split()).replace("-", "").lower()


def _qr_data_uri(text: str) -> str:
    image = qrcode.make(text, image_factory=qrcode.image.svg.SvgPathImage, box_size=10)
    buffer = BytesIO()
    image.save(buffer)
    return "data:image/svg+xml;base64," + base64.b64encode(buffer.getvalue()).decode()
