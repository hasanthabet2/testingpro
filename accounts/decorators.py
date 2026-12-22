from functools import wraps

from django.contrib.auth.decorators import login_required
from django.core.exceptions import PermissionDenied
from django.shortcuts import redirect


def admin_required(view_func):
    @login_required
    @wraps(view_func)
    def wrapped(request, *args, **kwargs):
        if not request.user.is_staff:
            raise PermissionDenied("Administrator access required.")
        return view_func(request, *args, **kwargs)

    return wrapped


def member_required(view_func):
    @login_required
    @wraps(view_func)
    def wrapped(request, *args, **kwargs):
        if request.user.is_staff or not hasattr(request.user, "member_profile"):
            raise PermissionDenied("Member access required.")
        member = request.user.member_profile
        current_url = getattr(request.resolver_match, "url_name", "")
        if member.must_change_password and current_url != "change_password":
            return redirect("accounts:change_password")
        return view_func(request, *args, **kwargs)

    return wrapped
