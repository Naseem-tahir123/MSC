import pytest
from django.db import IntegrityError, transaction

from apps.accounts.models import User, UserStatus


@pytest.mark.django_db
def test_email_unique_case_insensitive():
    User.objects.create_user(email="Asma.Khan@Example.com", password="x" * 12)
    with pytest.raises(IntegrityError), transaction.atomic():
        User.objects.create_user(email="asma.khan@example.com", password="x" * 12)


@pytest.mark.django_db
def test_email_lookup_ignores_case():
    user = User.objects.create_user(email="Asma.Khan@example.com", password="x" * 12)
    assert User.objects.get(email="ASMA.KHAN@EXAMPLE.COM") == user
    assert User.objects.filter(email__icontains="khan").get() == user


@pytest.mark.django_db
def test_new_user_defaults():
    user = User.objects.create_user(email="new@example.com", password="x" * 12)
    assert user.status == UserStatus.APPLICANT
    assert user.email_verified is False
    assert user.failed_login_count == 0
    assert user.locked_until is None


@pytest.mark.django_db
def test_status_check_constraint_rejects_unknown_value():
    user = User.objects.create_user(email="s@example.com", password="x" * 12)
    with pytest.raises(IntegrityError), transaction.atomic():
        User.objects.filter(pk=user.pk).update(status="banned")
