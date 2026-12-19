import re

import pytest
from django.core import mail

from apps.accounts.models import User

PASSWORD = "glacier-river-2026"


@pytest.fixture
def make_user(db):
    def _make(email="asma@example.com", password=PASSWORD, **fields):
        fields.setdefault("first_name", "Asma")
        return User.objects.create_user(email=email, password=password, **fields)

    return _make


@pytest.fixture
def run_on_commit(django_capture_on_commit_callbacks):
    """Run on_commit callbacks (queued emails) as if the request transaction committed."""
    return lambda: django_capture_on_commit_callbacks(execute=True)


def token_from_last_email(param="token"):
    match = re.search(rf"[?&]{param}=([A-Za-z0-9_\-]+)", mail.outbox[-1].body)
    assert match, mail.outbox[-1].body
    return match.group(1)
