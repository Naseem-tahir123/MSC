import logging
import smtplib
from typing import Any

from celery import shared_task
from django.conf import settings
from django.core.mail import EmailMultiAlternatives
from django.template.loader import render_to_string

logger = logging.getLogger(__name__)

TEMPLATE_DIR = "accounts/email"


@shared_task(
    name="accounts.send_email",
    autoretry_for=(smtplib.SMTPException, OSError),
    max_retries=5,
    retry_backoff=True,
    retry_backoff_max=600,
    retry_jitter=True,
)
def send_email(template: str, to: str, context: dict[str, Any]) -> None:
    """Render ``<template>_subject.txt``, ``.txt`` and ``.html`` and send one email (NFR-05)."""
    subject = render_to_string(f"{TEMPLATE_DIR}/{template}_subject.txt", context).strip()
    text = render_to_string(f"{TEMPLATE_DIR}/{template}.txt", context)
    html = render_to_string(f"{TEMPLATE_DIR}/{template}.html", context)
    message = EmailMultiAlternatives(subject, text, settings.DEFAULT_FROM_EMAIL, [to])
    message.attach_alternative(html, "text/html")
    message.send()
    logger.info("Sent %s email", template)
