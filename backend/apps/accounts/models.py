import uuid

from django.contrib.auth.models import AbstractUser, UserManager
from django.db import models
from django.db.backends.base.base import BaseDatabaseWrapper

from apps.common.models import TimeStampedModel


class CIEmailField(models.EmailField):
    """EmailField stored as PostgreSQL ``citext``: uniqueness and lookups ignore case."""

    def db_type(self, connection: BaseDatabaseWrapper) -> str:
        return "citext"


class EmailUserManager(UserManager):
    def _create_user(self, username, email, password, **extra_fields):
        email = self.normalize_email(email)
        user = self.model(email=email, **extra_fields)
        user.set_password(password)
        user.save(using=self._db)
        return user

    def create_user(self, email=None, password=None, **extra_fields):
        extra_fields.setdefault("is_staff", False)
        extra_fields.setdefault("is_superuser", False)
        return self._create_user(None, email, password, **extra_fields)

    def create_superuser(self, email=None, password=None, **extra_fields):
        extra_fields.setdefault("is_staff", True)
        extra_fields.setdefault("is_superuser", True)
        return self._create_user(None, email, password, **extra_fields)


class UserStatus(models.TextChoices):
    """Lifecycle status (SRS §11.1). Transitions are owned by the membership module."""

    APPLICANT = "applicant", "Applicant"
    ACTIVE = "active", "Active"
    SUSPENDED = "suspended", "Suspended"
    ALUMNI = "alumni", "Alumni"
    LEFT = "left", "Left"


class User(AbstractUser):
    """Login identity only; organizational data lives in members.MemberProfile (SRS §11.2)."""

    id = models.UUIDField(primary_key=True, default=uuid.uuid4, editable=False)
    username = None  # type: ignore[assignment]
    email = CIEmailField(unique=True)
    phone = models.CharField(max_length=20, unique=True, null=True, blank=True)
    email_verified = models.BooleanField(default=False)
    status = models.CharField(
        max_length=16, choices=UserStatus.choices, default=UserStatus.APPLICANT
    )
    failed_login_count = models.PositiveIntegerField(default=0)
    locked_until = models.DateTimeField(null=True, blank=True)

    USERNAME_FIELD = "email"  # type: ignore[misc]
    REQUIRED_FIELDS: list[str] = []  # type: ignore[misc]

    objects = EmailUserManager()  # type: ignore[assignment,misc]

    class Meta(AbstractUser.Meta):
        constraints = [
            models.CheckConstraint(
                condition=models.Q(status__in=UserStatus.values),
                name="accounts_user_status_valid",
            ),
        ]

    def __str__(self) -> str:
        return self.email


class TokenPurpose(models.TextChoices):
    VERIFY_EMAIL = "verify_email", "Verify email"
    PASSWORD_RESET = "password_reset", "Password reset"


class EmailToken(TimeStampedModel):
    """One-time emailed token. Only the SHA-256 of the token is stored, never the token."""

    id = models.UUIDField(primary_key=True, default=uuid.uuid4, editable=False)
    user = models.ForeignKey(User, on_delete=models.CASCADE, related_name="email_tokens")
    purpose = models.CharField(max_length=32, choices=TokenPurpose.choices)
    token_hash = models.CharField(max_length=64, unique=True)
    expires_at = models.DateTimeField()
    used_at = models.DateTimeField(null=True, blank=True)

    class Meta:
        constraints = [
            models.CheckConstraint(
                condition=models.Q(purpose__in=TokenPurpose.values),
                name="accounts_emailtoken_purpose_valid",
            ),
        ]
        indexes = [models.Index(fields=["user", "purpose"])]

    def __str__(self) -> str:
        return f"{self.purpose} token for {self.user_id}"
