from django.db import transaction
from django.urls import path

from . import views

urlpatterns = [
    path("auth/register", views.RegisterView.as_view(), name="auth-register"),
    path("auth/verify-email", views.VerifyEmailView.as_view(), name="auth-verify-email"),
    path(
        "auth/verify-email/resend",
        views.ResendVerificationView.as_view(),
        name="auth-verify-email-resend",
    ),
    path("auth/csrf", views.CsrfView.as_view(), name="auth-csrf"),
    path(
        "auth/login",
        transaction.non_atomic_requests(views.LoginView.as_view()),
        name="auth-login",
    ),
    path(
        "auth/login/otp",
        transaction.non_atomic_requests(views.LoginOTPView.as_view()),
        name="auth-login-otp",
    ),
    path("auth/logout", views.LogoutView.as_view(), name="auth-logout"),
    path("auth/password-reset", views.PasswordResetView.as_view(), name="auth-password-reset"),
    path(
        "auth/password-reset/confirm",
        views.PasswordResetConfirmView.as_view(),
        name="auth-password-reset-confirm",
    ),
    path("me", views.MeView.as_view(), name="me"),
    path("me/2fa/setup", views.TwoFactorSetupView.as_view(), name="me-2fa-setup"),
    path(
        "me/2fa/confirm",
        transaction.non_atomic_requests(views.TwoFactorConfirmView.as_view()),
        name="me-2fa-confirm",
    ),
    path(
        "me/2fa/disable",
        transaction.non_atomic_requests(views.TwoFactorDisableView.as_view()),
        name="me-2fa-disable",
    ),
]
