from django.conf import settings
from django.contrib import messages
from django.core.exceptions import ValidationError
from django.core.paginator import Paginator
from django.shortcuts import get_object_or_404, redirect, render

from accounts.decorators import admin_required, member_required
from members.models import Member

from . import services
from .forms import RenewMembershipForm


def _history_response(request, member):
    page_size = getattr(settings, "PAGE_SIZE_HISTORY", 10)
    history = services.membership_history(member)
    page_obj = Paginator(history, page_size).get_page(request.GET.get("page"))
    return render(
        request,
        "memberships/history.html",
        {"member": member, "page_obj": page_obj},
    )


@admin_required
def admin_renew_membership_view(request, member_id):
    member = get_object_or_404(Member, member_id=member_id)
    current_membership = member.current_membership
    form = RenewMembershipForm(request.POST or None)
    if request.method == "POST" and form.is_valid():
        try:
            services.renew_membership(current_membership, form.cleaned_data["plan"])
            messages.success(request, f"Membership for {member.member_id} renewed.")
            return redirect("members:admin_member_detail", member_id=member.member_id)
        except ValidationError as exc:
            form.add_error(None, " ".join(exc.messages))
    return render(
        request,
        "memberships/renew_membership.html",
        {"form": form, "member": member, "membership": current_membership},
    )


@admin_required
def admin_member_history_view(request, member_id):
    member = get_object_or_404(Member, member_id=member_id)
    return _history_response(request, member)


@member_required
def member_history_view(request):
    return _history_response(request, request.user.member_profile)
