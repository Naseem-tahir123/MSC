import pytest

from apps.accounts.models import User

PASSWORD = "glacier-river-2026"


@pytest.fixture
def make_user(db):
    def _make(email="asma@example.com", password=PASSWORD, **fields):
        fields.setdefault("first_name", "Asma")
        return User.objects.create_user(email=email, password=password, **fields)

    return _make
