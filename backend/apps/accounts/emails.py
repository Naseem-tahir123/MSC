"""Queue transactional emails once the surrounding DB transaction commits."""

from typing import Any

from django.conf import settings
from django.db import transaction

from .tasks import send_email


def frontend_url(path: str) -> str:
    return f"{settings.SITE_URL.rstrip('/')}/{path.lstrip('/')}"


def queue_email(template: str, to: str, context: dict[str, Any]) -> None:
    transaction.on_commit(lambda: send_email.delay(template, to, context))
