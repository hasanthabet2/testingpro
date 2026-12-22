from django.conf import settings
from django.contrib import messages
from django.core.exceptions import ValidationError
from django.core.paginator import Paginator
from django.shortcuts import get_object_or_404, redirect, render

from accounts.decorators import admin_required, member_required
from accounts.services import reset_member_password
from memberships.services import calculate_remaining_days, determine_status

from . import services
from .forms import EditMemberForm, MemberFilterForm, MemberSearchForm, RegisterMemberForm
from .models import Member


def home_view(request):
    return render(request, "home.html")


def about_view(request):
    return render(request, "about.html")


def _add_membership_display(member):
    membership = member.current_membership
    member.display_membership = membership
    if membership:
        member.membership_status = determine_status(membership.expiration_date)
        member.remaining_days = calculate_remaining_days(membership.expiration_date)
    else:
        member.membership_status = "expired"
        member.remaining_days = 0
    return member


def _add_validation_errors(form, exception):
    error_dict = getattr(exception, "message_dict", {"__all__": exception.messages})
    for field_name, error_messages in error_dict.items():
        target_field = field_name if field_name in form.fields else None
        for error in error_messages:
            form.add_error(target_field, error)


def _member_list_context(request):
    search_form = MemberSearchForm(request.GET or None)
    filter_form = MemberFilterForm(request.GET or None)
    queryset = Member.objects.all()

    if search_form.is_valid() and search_form.cleaned_data.get("query"):
        try:
            queryset = services.search_members(search_form.cleaned_data["query"], queryset)
        except ValidationError as exc:
            messages.error(request, " ".join(exc.messages))

    if filter_form.is_valid():
        plan = filter_form.cleaned_data.get("plan")
        status = filter_form.cleaned_data.get("status") or None
        queryset = services.filter_members(
            queryset,
            plan_duration=plan.duration_months if plan else None,
            membership_status=status,
        )

    page_params = request.GET.copy()
    page_params.pop("page", None)
    page_size = getattr(settings, "PAGE_SIZE_MEMBERS", 10)
    page_obj = Paginator(queryset, page_size).get_page(request.GET.get("page"))
    for member in page_obj.object_list:
        _add_membership_display(member)
    return {
        "page_obj": page_obj,
        "page_query": page_params.urlencode(),
        "search_form": search_form,
        "filter_form": filter_form,
    }


@admin_required
def admin_dashboard_view(request):
    context = _member_list_context(request)
    context["stats"] = services.dashboard_statistics()
    context["expiring_soon"] = [
        _add_membership_display(member) for member in services.expiring_soon_members()
    ]
    return render(request, "dashboard/admin_dashboard.html", context)


@admin_required
def admin_register_member_view(request):
    form = RegisterMemberForm(request.POST or None)
    if request.method == "POST" and form.is_valid():
        try:
            member, temporary_password = services.register_member(
                full_name=form.cleaned_data["full_name"],
                email=form.cleaned_data["email"],
                phone_number=form.cleaned_data["phone_number"],
                age=form.cleaned_data["age"],
                plan=form.cleaned_data["plan"],
            )
            return render(
                request,
                "members/register_member.html",
                {
                    "member": member,
                    "temporary_password": temporary_password,
                    "registration_complete": True,
                },
            )
        except ValidationError as exc:
            _add_validation_errors(form, exc)
    return render(request, "members/register_member.html", {"form": form})


@admin_required
def admin_member_detail_view(request, member_id):
    member = get_object_or_404(Member.objects.select_related("user"), member_id=member_id)
    _add_membership_display(member)
    history = member.memberships.select_related("plan").all()[:5]
    return render(
        request,
        "members/member_detail.html",
        {"member": member, "history": history},
    )


@admin_required
def admin_edit_member_view(request, member_id):
    member = get_object_or_404(Member, member_id=member_id)
    initial = {
        "full_name": member.full_name,
        "email": member.email,
        "phone_number": member.phone_number,
        "age": member.age,
    }
    form = EditMemberForm(request.POST or None, initial=initial)
    if request.method == "POST" and form.is_valid():
        try:
            services.update_member(member, **form.cleaned_data)
            messages.success(request, "Member information updated.")
            return redirect("members:admin_member_detail", member_id=member.member_id)
        except ValidationError as exc:
            _add_validation_errors(form, exc)
    return render(request, "members/edit_member.html", {"form": form, "member": member})


@admin_required
def admin_reset_password_view(request, member_id):
    member = get_object_or_404(Member.objects.select_related("user"), member_id=member_id)
    temporary_password = None
    if request.method == "POST":
        temporary_password = reset_member_password(member)
    return render(
        request,
        "members/reset_password.html",
        {"member": member, "temporary_password": temporary_password},
    )


@admin_required
def admin_member_list_view(request):
    return render(request, "members/member_list.html", _member_list_context(request))


@member_required
def member_dashboard_view(request):
    member = request.user.member_profile
    membership = member.current_membership
    context = {
        "member": member,
        "membership": membership,
        "history": member.memberships.select_related("plan").all(),
    }
    if membership:
        context["status"] = determine_status(membership.expiration_date)
        context["remaining_days"] = calculate_remaining_days(membership.expiration_date)
    return render(request, "dashboard/member_dashboard.html", context)
