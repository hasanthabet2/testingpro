from django import forms

from .models import MembershipPlan


class RenewMembershipForm(forms.Form):
    plan = forms.ModelChoiceField(queryset=MembershipPlan.objects.all())

    def __init__(self, *args, **kwargs):
        super().__init__(*args, **kwargs)
        self.fields["plan"].widget.attrs["class"] = "form-select"
