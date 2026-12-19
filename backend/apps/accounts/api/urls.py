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
    path("auth/logout", views.LogoutView.as_view(), name="auth-logout"),
]
