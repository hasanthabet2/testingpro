from django import forms

from memberships.models import MembershipPlan


class StyledForm(forms.Form):
    def __init__(self, *args, **kwargs):
        super().__init__(*args, **kwargs)
        for field in self.fields.values():
            css_class = (
                "form-select"
                if isinstance(field.widget, forms.Select)
                else "form-control"
            )
            field.widget.attrs.setdefault("class", css_class)


class RegisterMemberForm(StyledForm):
    full_name = forms.CharField(max_length=100)
    email = forms.EmailField(max_length=100)
    phone_number = forms.CharField(min_length=10, max_length=10)
    age = forms.IntegerField(min_value=16, max_value=80)
    plan = forms.ModelChoiceField(queryset=MembershipPlan.objects.all())


class EditMemberForm(StyledForm):
    full_name = forms.CharField(max_length=100)
    email = forms.EmailField(max_length=100)
    phone_number = forms.CharField(min_length=10, max_length=10)
    age = forms.IntegerField(min_value=16, max_value=80)


class MemberSearchForm(StyledForm):
    query = forms.CharField(required=False, max_length=100)


class MemberFilterForm(StyledForm):
    plan = forms.ModelChoiceField(
        queryset=MembershipPlan.objects.all(), required=False, empty_label="All plans"
    )
    status = forms.ChoiceField(
        choices=[("", "All statuses"), ("active", "Active"), ("expired", "Expired")],
        required=False,
    )
