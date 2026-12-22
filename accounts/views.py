from django.contrib import messages
from django.contrib.auth import login as auth_login, logout as auth_logout
from django.contrib.auth.decorators import login_required
from django.core.exceptions import ValidationError
from django.shortcuts import redirect, render

from . import services
from .decorators import member_required
from .forms import ChangePasswordForm, LoginForm


def login_view(request):
    form = LoginForm(request.POST or None)
    if request.method == "POST" and form.is_valid():
        try:
            user = services.authenticate_login(
                form.cleaned_data["email"], form.cleaned_data["password"]
            )
            auth_login(request, user)
            if not user.is_staff:
                if not hasattr(user, "member_profile"):
                    auth_logout(request)
                    messages.error(request, "This account has no member profile.")
                    return redirect("accounts:login")
                if user.member_profile.must_change_password:
                    return redirect("accounts:change_password")
            return redirect("accounts:redirect_after_login")
        except ValidationError as exc:
            messages.error(request, " ".join(exc.messages))
    return render(request, "registration/login.html", {"form": form})


@login_required
def logout_view(request):
    auth_logout(request)
    return redirect("home")


@login_required
def redirect_after_login(request):
    if request.user.is_staff:
        return redirect("members:admin_dashboard")
    if not hasattr(request.user, "member_profile"):
        auth_logout(request)
        return redirect("accounts:login")
    if request.user.member_profile.must_change_password:
        return redirect("accounts:change_password")
    return redirect("members:member_dashboard")


@member_required
def change_password_view(request):
    member = request.user.member_profile
    form = ChangePasswordForm(request.POST or None)
    if request.method == "POST" and form.is_valid():
        try:
            services.change_member_password(
                member,
                form.cleaned_data["current_password"],
                form.cleaned_data["new_password"],
            )
            auth_login(request, member.user)
            messages.success(request, "Your password has been changed.")
            return redirect("members:member_dashboard")
        except ValidationError as exc:
            messages.error(request, " ".join(exc.messages))
    return render(
        request,
        "registration/change_password.html",
        {"form": form, "first_login": member.must_change_password},
    )
