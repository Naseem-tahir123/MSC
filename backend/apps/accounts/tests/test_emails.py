import smtplib
from unittest import mock

import pytest
from django.core import mail
from django.core.mail import EmailMultiAlternatives

from apps.accounts.emails import frontend_url, queue_email
from apps.accounts.tasks import send_email


@pytest.mark.parametrize(
    ("template", "context", "subject_word"),
    [
        ("verify_email", {"name": "Asma", "link": "http://x/verify-email?token=abc"}, "Verify"),
        ("password_reset", {"name": "Asma", "link": "http://x/reset-password?token=abc"}, "Reset"),
        ("account_locked", {"attempts": 10, "minutes": 15, "reset_link": "http://x/f"}, "locked"),
    ],
)
def test_templates_render_text_and_html(template, context, subject_word):
    send_email(template, "asma@example.com", context)
    (message,) = mail.outbox
    assert subject_word in message.subject
    assert "\n" not in message.subject
    assert message.to == ["asma@example.com"]
    link = context.get("link") or context["reset_link"]
    assert link in message.body
    html, mimetype = message.alternatives[0]
    assert mimetype == "text/html"
    assert link in html


def test_send_email_retries():
    calls = {"n": 0}
    real_send = EmailMultiAlternatives.send

    def flaky_send(self, *args, **kwargs):
        calls["n"] += 1
        if calls["n"] < 3:
            raise smtplib.SMTPServerDisconnected("down")
        return real_send(self, *args, **kwargs)

    with mock.patch.object(EmailMultiAlternatives, "send", flaky_send):
        send_email.delay("verify_email", "a@example.com", {"link": "http://x"})
    assert calls["n"] == 3
    assert len(mail.outbox) == 1


def test_send_email_gives_up_after_5_retries():
    with mock.patch.object(
        EmailMultiAlternatives, "send", side_effect=smtplib.SMTPException()
    ) as send:
        result = send_email.delay("verify_email", "a@example.com", {"link": "http://x"})
    assert result.failed()
    assert send.call_count == 6  # first attempt + 5 retries


@pytest.mark.django_db
def test_queue_email_sends_after_commit(django_capture_on_commit_callbacks):
    with django_capture_on_commit_callbacks(execute=True):
        queue_email("verify_email", "a@example.com", {"link": "http://x"})
        assert mail.outbox == []
    assert len(mail.outbox) == 1


def test_frontend_url(settings):
    settings.SITE_URL = "https://msc.example/"
    assert frontend_url("/verify-email?token=t") == "https://msc.example/verify-email?token=t"
